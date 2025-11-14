"""
Configurações do orquestrador VRP
"""
import os
from pathlib import Path

# Diretórios
BASE_DIR = Path(__file__).parent
INSTANCES_DIR = BASE_DIR / "instances"
RESULTS_DIR = BASE_DIR / "results"
LOGS_DIR = RESULTS_DIR / "logs"

# API Configuration
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8080")
API_SOLVE_ENDPOINT = f"{API_BASE_URL}/api/solve"
API_TIMEOUT = 300  # 5 minutos em segundos

# Retry Configuration
MAX_RETRIES = 3
RETRY_DELAY = 2  # segundos entre tentativas

# Logging
LOG_FILE = LOGS_DIR / "execution.log"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_LEVEL = "INFO"

# Processing
FLEET_SIZE = "FINITE"
SERVICE_TIME = 0
TIME_WINDOW = [0, 72000]

# Algorithm defaults
ALGORITHM_CONFIG = {
    "maxIterations": 2000,
    "threads": 1,
    "randomSeed": 42
}

# Output defaults
OUTPUT_CONFIG = {
    "returnCombined": True,
    "returnSep1": True,
    "returnSep2": True
}

# CSV Report
REPORT_FILE = RESULTS_DIR / "processing_report.csv"
REPORT_HEADERS = ["instance", "status", "cost_combined", "cost_sep1", "cost_sep2",
                  "processing_time_seconds", "timestamp", "error_message"]

# Criação de diretórios necessários
INSTANCES_DIR.mkdir(exist_ok=True)
RESULTS_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)
