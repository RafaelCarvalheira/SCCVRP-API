"""
Script para verificar se a API está acessível e funcionando
"""
import sys
import requests
import config

def check_api():
    """Verifica saúde da API"""
    print("=" * 60)
    print("VRP API Health Check")
    print("=" * 60)
    print(f"API URL: {config.API_BASE_URL}")
    print(f"Solve Endpoint: {config.API_SOLVE_ENDPOINT}")
    print(f"Timeout: {config.API_TIMEOUT}s")
    print("=" * 60)

    try:
        # Tentar acessar a API base
        print("\n[1/2] Checking API base URL...")
        response = requests.get(config.API_BASE_URL, timeout=5)
        print(f"  Status: {response.status_code}")
        print(f"  OK: API is reachable")

    except requests.exceptions.ConnectionError:
        print(f"  ERROR: Cannot connect to {config.API_BASE_URL}")
        print(f"  Make sure the Spring Boot API is running!")
        sys.exit(1)
    except Exception as e:
        print(f"  ERROR: {str(e)}")
        sys.exit(1)

    try:
        # Verificar endpoint solve (pode retornar erro 400/405, mas confirma que existe)
        print(f"\n[2/2] Checking solve endpoint...")
        response = requests.post(
            config.API_SOLVE_ENDPOINT,
            json={},
            timeout=5
        )
        # Qualquer resposta (mesmo erro) indica que o endpoint existe
        print(f"  Status: {response.status_code}")
        print(f"  OK: Solve endpoint is accessible")

    except requests.exceptions.ConnectionError:
        print(f"  ERROR: Cannot connect to {config.API_SOLVE_ENDPOINT}")
        sys.exit(1)
    except Exception as e:
        print(f"  WARNING: {str(e)}")
        print(f"  (This may be normal - endpoint exists but requires valid payload)")

    print("\n" + "=" * 60)
    print("API HEALTH CHECK PASSED")
    print("=" * 60)
    print("\nYou can now run the orchestrator:")
    print("  python orchestrator.py")
    print("")


if __name__ == "__main__":
    check_api()
