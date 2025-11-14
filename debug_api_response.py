"""
Script para debugar a resposta da API e ver a estrutura real
"""
import json
import sys
from pathlib import Path
import requests

import config
from parser import parse_dat_file
from mapper import map_dat_to_api


def debug_api_response(dat_file_path: str):
    """
    Testa uma instância e mostra a estrutura da resposta da API

    Args:
        dat_file_path: Caminho para arquivo .dat
    """
    dat_path = Path(dat_file_path)

    if not dat_path.exists():
        print(f"Arquivo não encontrado: {dat_path}")
        return

    print("=" * 80)
    print(f"DEBUG API RESPONSE - {dat_path.name}")
    print("=" * 80)

    try:
        # 1. Parse e map
        print("\n[1/3] Parsing e mapeamento...")
        parsed_data = parse_dat_file(dat_path)
        api_json = map_dat_to_api(parsed_data, dat_path.stem)
        print("✓ Parse e map concluídos")

        # 2. Enviar para API
        print(f"\n[2/3] Enviando para API: {config.API_SOLVE_ENDPOINT}")
        headers = {"Content-Type": "application/json"}

        response = requests.post(
            config.API_SOLVE_ENDPOINT,
            json=api_json,
            headers=headers,
            timeout=config.API_TIMEOUT
        )

        print(f"✓ Status code: {response.status_code}")

        if response.status_code != 200:
            print(f"\n❌ ERRO: Status code {response.status_code}")
            print(f"Response: {response.text}")
            return

        # 3. Analisar resposta
        print("\n[3/3] Analisando resposta...")
        response_data = response.json()

        # Salvar resposta completa
        debug_file = Path(f"debug_response_{dat_path.stem}.json")
        with open(debug_file, 'w', encoding='utf-8') as f:
            json.dump(response_data, f, indent=2, ensure_ascii=False)
        print(f"✓ Resposta completa salva em: {debug_file}")

        # Mostrar estrutura
        print("\n" + "=" * 80)
        print("ESTRUTURA DA RESPOSTA")
        print("=" * 80)
        print(f"\nChaves principais: {list(response_data.keys())}")

        # Verificar solutions
        if "solutions" in response_data:
            solutions = response_data["solutions"]
            print(f"\nChaves em 'solutions': {list(solutions.keys())}")

            for sol_type in ["combined", "sep1", "sep2"]:
                if sol_type in solutions:
                    solution = solutions[sol_type]
                    print(f"\n--- {sol_type.upper()} ---")
                    print(f"Tipo: {type(solution)}")
                    if isinstance(solution, dict):
                        print(f"Chaves: {list(solution.keys())}")

                        # Tentar extrair totalCost
                        if "totalCost" in solution:
                            print(f"✓ totalCost: {solution['totalCost']}")
                        else:
                            print("❌ 'totalCost' NÃO ENCONTRADO")
                            print(f"Campos disponíveis: {list(solution.keys())}")
                    else:
                        print(f"Conteúdo: {solution}")
                else:
                    print(f"\n❌ '{sol_type}' NÃO ENCONTRADO em solutions")
        else:
            print("\n❌ 'solutions' NÃO ENCONTRADO na resposta")

        # Mostrar primeiros níveis da estrutura
        print("\n" + "=" * 80)
        print("PREVIEW DA RESPOSTA (primeiros 50 linhas)")
        print("=" * 80)
        response_str = json.dumps(response_data, indent=2, ensure_ascii=False)
        lines = response_str.split('\n')[:50]
        print('\n'.join(lines))
        if len(response_str.split('\n')) > 50:
            print("... (truncado)")

    except requests.exceptions.ConnectionError:
        print(f"\n❌ ERRO: Não foi possível conectar à API em {config.API_SOLVE_ENDPOINT}")
        print("Certifique-se de que a API Spring Boot está rodando!")
    except Exception as e:
        print(f"\n❌ ERRO: {str(e)}")
        import traceback
        traceback.print_exc()


def main():
    """Função principal"""
    if len(sys.argv) < 2:
        print("Uso: python debug_api_response.py <path_to_dat_file>")
        print("\nExemplo:")
        print("  python debug_api_response.py instances/vrps_1L.dat")
        sys.exit(1)

    dat_file = sys.argv[1]
    debug_api_response(dat_file)


if __name__ == "__main__":
    main()
