"""
Script de teste para processar uma única instância
Útil para debug e validação do parser/mapper
"""
import sys
import json
import logging
from pathlib import Path

import config
from parser import parse_dat_file
from mapper import map_dat_to_api

# Configurar logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def test_single_instance(dat_file_path: str):
    """
    Testa parse e mapeamento de uma única instância

    Args:
        dat_file_path: Caminho para arquivo .dat
    """
    dat_path = Path(dat_file_path)

    if not dat_path.exists():
        logger.error(f"File not found: {dat_path}")
        return

    logger.info("=" * 60)
    logger.info(f"Testing instance: {dat_path.name}")
    logger.info("=" * 60)

    try:
        # 1. Parse
        logger.info("\n[1/3] Parsing .dat file...")
        parsed_data = parse_dat_file(dat_path)

        logger.info("Parsed data:")
        logger.info(f"  - Id: {parsed_data.get('Id')}")
        logger.info(f"  - Commodities (c): {parsed_data.get('c')}")
        logger.info(f"  - Clients (n): {parsed_data.get('n')}")
        logger.info(f"  - Capacity (Q): {parsed_data.get('Q')}")
        logger.info(f"  - Client set (N): {parsed_data.get('N')}")
        logger.info(f"  - Depot set (D): {parsed_data.get('D')}")
        logger.info(f"  - Vehicles per depot (m): {parsed_data.get('m')}")
        logger.info(f"  - Cost entries: {len(parsed_data.get('cost', []))} entries")

        # 2. Map
        logger.info("\n[2/3] Mapping to API JSON...")
        instance_name = dat_path.stem
        api_json = map_dat_to_api(parsed_data, instance_name)

        logger.info("API JSON structure:")
        logger.info(f"  - ID: {api_json.get('id')}")
        logger.info(f"  - Capacity: {api_json.get('capacityQ')}")
        logger.info(f"  - Vehicles: {api_json.get('vehicles')}")
        logger.info(f"  - Depots: {len(api_json.get('depots', []))} depots")
        logger.info(f"  - Services: {len(api_json.get('services', []))} services")
        logger.info(f"  - Cost entries: {len(api_json.get('costs', {}).get('entries', []))} entries")

        # 3. Save JSON for inspection
        logger.info("\n[3/3] Saving JSON for inspection...")
        output_file = Path(f"test_output_{instance_name}.json")

        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(api_json, f, indent=2, ensure_ascii=False)

        logger.info(f"JSON saved to: {output_file}")

        # Print first service as example
        if api_json.get('services'):
            logger.info("\nExample service (first):")
            logger.info(json.dumps(api_json['services'][0], indent=2))

        # Print cost statistics
        if api_json.get('costs', {}).get('entries'):
            costs = [e['cost'] for e in api_json['costs']['entries']]
            logger.info(f"\nCost statistics:")
            logger.info(f"  - Min: {min(costs):.2f}")
            logger.info(f"  - Max: {max(costs):.2f}")
            logger.info(f"  - Avg: {sum(costs)/len(costs):.2f}")

        logger.info("\n" + "=" * 60)
        logger.info("TEST COMPLETED SUCCESSFULLY")
        logger.info("=" * 60)

    except Exception as e:
        logger.error(f"\nTEST FAILED: {str(e)}", exc_info=True)
        sys.exit(1)


def main():
    """Função principal"""
    if len(sys.argv) < 2:
        print("Usage: python test_single_instance.py <path_to_dat_file>")
        print("\nExample:")
        print("  python test_single_instance.py instances/instance_001.dat")
        sys.exit(1)

    dat_file = sys.argv[1]
    test_single_instance(dat_file)


if __name__ == "__main__":
    main()
