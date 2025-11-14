"""
Orquestrador principal para processar instâncias VRP
"""
import logging
import sys
import time
import csv
from pathlib import Path
from typing import Dict, Any, List, Tuple
from datetime import datetime
import requests
from tqdm import tqdm

import config
from parser import parse_dat_file
from mapper import map_dat_to_api


class VRPOrchestrator:
    """Orquestrador para processar múltiplas instâncias VRP"""

    def __init__(self):
        self.setup_logging()
        self.logger = logging.getLogger(__name__)
        self.results_summary = []
        self.processed_instances = set()

        # Carregar instâncias já processadas
        self._load_processed_instances()

    def setup_logging(self):
        """Configura logging para arquivo e console"""
        # Criar diretório de logs se não existir
        config.LOGS_DIR.mkdir(parents=True, exist_ok=True)

        # Configurar logging
        logging.basicConfig(
            level=getattr(logging, config.LOG_LEVEL),
            format=config.LOG_FORMAT,
            handlers=[
                logging.FileHandler(config.LOG_FILE, encoding='utf-8'),
                logging.StreamHandler(sys.stdout)
            ]
        )

    def _load_processed_instances(self):
        """Carrega lista de instâncias já processadas"""
        results_dir = config.RESULTS_DIR
        if results_dir.exists():
            for result_file in results_dir.glob("result_*.json"):
                # Extrair nome da instância do arquivo result_NOME.json
                instance_name = result_file.stem.replace("result_", "")
                self.processed_instances.add(instance_name)

        if self.processed_instances:
            self.logger.info(f"Found {len(self.processed_instances)} already processed instances")

    def get_instances_to_process(self) -> List[Path]:
        """
        Lista todos os arquivos .dat que ainda não foram processados

        Returns:
            Lista de paths para arquivos .dat
        """
        instances_dir = config.INSTANCES_DIR
        if not instances_dir.exists():
            self.logger.error(f"Instances directory not found: {instances_dir}")
            return []

        all_instances = sorted(instances_dir.glob("*.dat"))

        # Filtrar instâncias já processadas
        to_process = [
            inst for inst in all_instances
            if inst.stem not in self.processed_instances
        ]

        self.logger.info(f"Found {len(all_instances)} total instances, "
                        f"{len(to_process)} to process")

        return to_process

    def process_instance(self, dat_file: Path) -> Tuple[str, Dict[str, Any]]:
        """
        Processa uma única instância

        Args:
            dat_file: Caminho para arquivo .dat

        Returns:
            Tupla (status, result_data)
        """
        instance_name = dat_file.stem
        start_time = time.time()

        try:
            # 1. Parse do arquivo .dat
            self.logger.info(f"Processing {instance_name}...")
            parsed_data = parse_dat_file(dat_file)

            # 2. Mapear para JSON da API
            api_json = map_dat_to_api(parsed_data, instance_name)

            # 3. Enviar para API com retry logic
            response_data = self._send_to_api(api_json)

            # 4. Calcular tempo de processamento
            processing_time = time.time() - start_time

            # 5. Salvar resultado com metadados
            result_file = config.RESULTS_DIR / f"result_{instance_name}.json"
            metadata = {
                "instance_name": instance_name,
                "instance_id": str(parsed_data['Id']),
                "processing_time_seconds": round(processing_time, 2),
                "timestamp": datetime.now().isoformat(),
                "status": "SUCCESS"
            }
            self._save_result(result_file, response_data, metadata)

            # 6. Extrair informações do resultado

            result_info = {
                "instance": instance_name,
                "status": "SUCCESS",
                "cost_combined": self._extract_cost(response_data, "combined"),
                "cost_sep1": self._extract_cost(response_data, "sep1"),
                "cost_sep2": self._extract_cost(response_data, "sep2"),
                "processing_time_seconds": round(processing_time, 2),
                "timestamp": datetime.now().isoformat(),
                "error_message": ""
            }

            self.logger.info(f"Successfully processed {instance_name} "
                           f"in {processing_time:.2f}s")

            return "SUCCESS", result_info

        except Exception as e:
            processing_time = time.time() - start_time
            error_msg = str(e)

            self.logger.error(f"Failed to process {instance_name}: {error_msg}")

            result_info = {
                "instance": instance_name,
                "status": "FAILED",
                "cost_combined": None,
                "cost_sep1": None,
                "cost_sep2": None,
                "processing_time_seconds": round(processing_time, 2),
                "timestamp": datetime.now().isoformat(),
                "error_message": error_msg
            }

            return "FAILED", result_info

    def _send_to_api(self, api_json: Dict[str, Any]) -> Dict[str, Any]:
        """
        Envia requisição para API com retry logic

        Args:
            api_json: Payload JSON para enviar

        Returns:
            Response JSON da API
        """
        headers = {"Content-Type": "application/json"}

        for attempt in range(1, config.MAX_RETRIES + 1):
            try:
                self.logger.debug(f"Sending request to API (attempt {attempt})")

                response = requests.post(
                    config.API_SOLVE_ENDPOINT,
                    json=api_json,
                    headers=headers,
                    timeout=config.API_TIMEOUT
                )

                response.raise_for_status()
                return response.json()

            except requests.exceptions.Timeout:
                self.logger.warning(f"Request timeout (attempt {attempt})")
                if attempt < config.MAX_RETRIES:
                    time.sleep(config.RETRY_DELAY)
                else:
                    raise Exception("API request timed out after maximum retries")

            except requests.exceptions.RequestException as e:
                self.logger.warning(f"Request failed (attempt {attempt}): {str(e)}")
                if attempt < config.MAX_RETRIES:
                    time.sleep(config.RETRY_DELAY)
                else:
                    raise Exception(f"API request failed after maximum retries: {str(e)}")

    def _save_result(self, file_path: Path, api_response: Dict[str, Any],
                     metadata: Dict[str, Any] = None):
        """
        Salva resultado em arquivo JSON com metadados

        Args:
            file_path: Caminho do arquivo
            api_response: Resposta da API
            metadata: Metadados adicionais (tempo, timestamp, etc)
        """
        import json

        # Estrutura do JSON salvo
        result = {
            "metadata": metadata or {},
            "api_response": api_response
        }

        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)

        self.logger.debug(f"Saved result to {file_path}")

    def _extract_cost(self, response_data: Dict[str, Any], solution_type: str) -> float:
        """
        Extrai custo de uma solução da resposta da API

        Args:
            response_data: Response JSON da API
            solution_type: Tipo de solução (combined, sep1, sep2)

        Returns:
            Custo total ou None se não encontrado
        """
        try:
            # Estrutura principal: response_data.solutions.{type}.cost
            # A API retorna: { "solutions": { "combined": { "cost": 273.77, ... } } }
            if "solutions" in response_data:
                solutions = response_data.get("solutions", {})
                if solution_type in solutions:
                    solution = solutions.get(solution_type, {})
                    if isinstance(solution, dict):
                        # Priorizar 'cost' (usado pela API atual)
                        cost = solution.get("cost") or solution.get("totalCost")
                        if cost is not None:
                            self.logger.debug(f"Cost {solution_type}: {cost}")
                            return cost

            # Estrutura alternativa: response_data.{type}.cost (sem solutions wrapper)
            if solution_type in response_data:
                solution = response_data.get(solution_type, {})
                if isinstance(solution, dict):
                    cost = solution.get("cost") or solution.get("totalCost")
                    if cost is not None:
                        self.logger.debug(f"Cost {solution_type}: {cost}")
                        return cost

            # Não encontrado
            self.logger.warning(f"Cost not found for {solution_type}. Response keys: {list(response_data.keys())}")
            return None

        except Exception as e:
            self.logger.error(f"Error extracting cost for {solution_type}: {str(e)}")
            return None

    def generate_report(self):
        """Gera relatório CSV com resultados do processamento"""
        if not self.results_summary:
            self.logger.warning("No results to report")
            return

        report_file = config.REPORT_FILE

        with open(report_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=config.REPORT_HEADERS)
            writer.writeheader()
            writer.writerows(self.results_summary)

        self.logger.info(f"Report saved to {report_file}")

        # Estatísticas
        total = len(self.results_summary)
        success = sum(1 for r in self.results_summary if r['status'] == 'SUCCESS')
        failed = total - success

        self.logger.info("=" * 60)
        self.logger.info("PROCESSING SUMMARY")
        self.logger.info("=" * 60)
        self.logger.info(f"Total instances processed: {total}")
        self.logger.info(f"Successful: {success}")
        self.logger.info(f"Failed: {failed}")
        self.logger.info(f"Success rate: {(success/total*100):.1f}%")
        self.logger.info("=" * 60)

    def run(self):
        """Executa o processamento de todas as instâncias"""
        self.logger.info("Starting VRP Orchestrator")
        self.logger.info(f"API Endpoint: {config.API_SOLVE_ENDPOINT}")
        self.logger.info(f"Timeout: {config.API_TIMEOUT}s")
        self.logger.info(f"Max Retries: {config.MAX_RETRIES}")

        # Obter instâncias para processar
        instances = self.get_instances_to_process()

        if not instances:
            self.logger.warning("No instances to process!")
            return

        # Processar cada instância com progress bar
        self.logger.info(f"Processing {len(instances)} instances...")

        with tqdm(instances, desc="Processing instances", unit="instance") as pbar:
            for dat_file in pbar:
                pbar.set_description(f"Processing {dat_file.stem}")

                status, result_info = self.process_instance(dat_file)
                self.results_summary.append(result_info)

                # Atualizar descrição da progress bar
                success_count = sum(1 for r in self.results_summary if r['status'] == 'SUCCESS')
                pbar.set_postfix({
                    'success': success_count,
                    'failed': len(self.results_summary) - success_count
                })

        # Gerar relatório final
        self.generate_report()

        self.logger.info("Processing completed!")


def main():
    """Função principal"""
    try:
        orchestrator = VRPOrchestrator()
        orchestrator.run()
    except KeyboardInterrupt:
        print("\n\nProcessing interrupted by user")
        sys.exit(1)
    except Exception as e:
        logging.error(f"Fatal error: {str(e)}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
