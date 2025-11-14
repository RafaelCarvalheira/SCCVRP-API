"""
Script para limpar resultados anteriores
Útil quando você quer reprocessar todas as instâncias
"""
import sys
from pathlib import Path
import config


def clear_results():
    """Remove todos os resultados anteriores"""
    print("=" * 60)
    print("Clear Previous Results")
    print("=" * 60)

    # Confirmar com usuário
    print("\nThis will delete:")
    print(f"  - All result_*.json files in {config.RESULTS_DIR}")
    print(f"  - Processing report CSV")
    print(f"  - Execution logs")
    print("\nInstances (.dat files) will NOT be deleted.")

    response = input("\nAre you sure? (yes/no): ").strip().lower()

    if response not in ['yes', 'y', 'sim', 's']:
        print("Cancelled.")
        return

    deleted_count = 0

    # Remover arquivos JSON de resultado
    print("\nDeleting result files...")
    for result_file in config.RESULTS_DIR.glob("result_*.json"):
        try:
            result_file.unlink()
            deleted_count += 1
            print(f"  Deleted: {result_file.name}")
        except Exception as e:
            print(f"  ERROR deleting {result_file.name}: {e}")

    # Remover relatório CSV
    if config.REPORT_FILE.exists():
        try:
            config.REPORT_FILE.unlink()
            print(f"  Deleted: {config.REPORT_FILE.name}")
            deleted_count += 1
        except Exception as e:
            print(f"  ERROR deleting {config.REPORT_FILE.name}: {e}")

    # Remover logs
    if config.LOG_FILE.exists():
        try:
            config.LOG_FILE.unlink()
            print(f"  Deleted: {config.LOG_FILE.name}")
            deleted_count += 1
        except Exception as e:
            print(f"  ERROR deleting {config.LOG_FILE.name}: {e}")

    # Remover arquivos de teste
    for test_file in Path(".").glob("test_output_*.json"):
        try:
            test_file.unlink()
            print(f"  Deleted: {test_file.name}")
            deleted_count += 1
        except Exception as e:
            print(f"  ERROR deleting {test_file.name}: {e}")

    print("\n" + "=" * 60)
    print(f"Deleted {deleted_count} files")
    print("=" * 60)
    print("\nYou can now run the orchestrator to reprocess all instances:")
    print("  python orchestrator.py")
    print("")


if __name__ == "__main__":
    try:
        clear_results()
    except KeyboardInterrupt:
        print("\n\nCancelled by user")
        sys.exit(1)
