"""
Script para analisar resultados processados
Extrai estatísticas de tempo de processamento e custos
"""
import json
from pathlib import Path
import config


def analyze_results():
    """Analisa todos os resultados e exibe estatísticas"""
    results_dir = config.RESULTS_DIR
    result_files = sorted(results_dir.glob("result_*.json"))

    if not result_files:
        print("Nenhum resultado encontrado!")
        return

    print("=" * 80)
    print("ANÁLISE DE RESULTADOS")
    print("=" * 80)

    total_processing_time = 0
    processing_times = []
    costs_combined = []
    instances = []

    for result_file in result_files:
        with open(result_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        metadata = data.get("metadata", {})
        api_response = data.get("api_response", {})

        instance_name = metadata.get("instance_name", result_file.stem)
        processing_time = metadata.get("processing_time_seconds", 0)
        status = metadata.get("status", "UNKNOWN")
        timestamp = metadata.get("timestamp", "N/A")

        # Extrair custo combinado (estrutura: api_response.solutions.combined.cost)
        cost_combined = None
        try:
            # Estrutura principal: api_response.solutions.combined.cost
            if "solutions" in api_response:
                solutions = api_response.get("solutions", {})
                if "combined" in solutions:
                    combined = solutions.get("combined", {})
                    if isinstance(combined, dict):
                        # Priorizar 'cost' (usado pela API atual)
                        cost_combined = combined.get("cost") or combined.get("totalCost")

            # Estrutura alternativa: api_response.combined.cost
            if cost_combined is None and "combined" in api_response:
                combined = api_response.get("combined", {})
                if isinstance(combined, dict):
                    cost_combined = combined.get("cost") or combined.get("totalCost")
        except Exception as e:
            print(f"Erro ao extrair custo de {instance_name}: {e}")
            cost_combined = None

        instances.append({
            "name": instance_name,
            "time": processing_time,
            "cost": cost_combined,
            "status": status,
            "timestamp": timestamp
        })

        if processing_time:
            total_processing_time += processing_time
            processing_times.append(processing_time)

        if cost_combined is not None:
            costs_combined.append(cost_combined)

    # Exibir tabela
    print(f"\nTotal de instâncias: {len(instances)}")
    print("\n" + "-" * 80)
    print(f"{'Instância':<20} {'Status':<10} {'Tempo (s)':<12} {'Custo':<15}")
    print("-" * 80)

    for inst in instances:
        time_str = f"{inst['time']:.2f}" if inst['time'] else "N/A"
        cost_str = f"{inst['cost']:.2f}" if inst['cost'] is not None else "N/A"
        print(f"{inst['name']:<20} {inst['status']:<10} {time_str:<12} {cost_str:<15}")

    # Estatísticas de tempo
    if processing_times:
        print("\n" + "=" * 80)
        print("ESTATÍSTICAS DE TEMPO DE PROCESSAMENTO")
        print("=" * 80)
        print(f"Total:                {total_processing_time:.2f}s")
        print(f"Média:                {sum(processing_times)/len(processing_times):.2f}s")
        print(f"Mínimo:               {min(processing_times):.2f}s")
        print(f"Máximo:               {max(processing_times):.2f}s")

    # Estatísticas de custo
    if costs_combined:
        print("\n" + "=" * 80)
        print("ESTATÍSTICAS DE CUSTO (COMBINADO)")
        print("=" * 80)
        print(f"Média:                {sum(costs_combined)/len(costs_combined):.2f}")
        print(f"Mínimo:               {min(costs_combined):.2f}")
        print(f"Máximo:               {max(costs_combined):.2f}")

    # Instância mais rápida e mais lenta
    if processing_times:
        fastest = min(instances, key=lambda x: x['time'] if x['time'] else float('inf'))
        slowest = max(instances, key=lambda x: x['time'] if x['time'] else 0)

        print("\n" + "=" * 80)
        print("EXTREMOS")
        print("=" * 80)
        print(f"Mais rápida:          {fastest['name']} ({fastest['time']:.2f}s)")
        print(f"Mais lenta:           {slowest['name']} ({slowest['time']:.2f}s)")

    print("\n" + "=" * 80)


if __name__ == "__main__":
    analyze_results()
