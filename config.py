from typing import List
from datetime import datetime

DATA_PATH = "/opt/airflow/data/moex"



MOEX_API_BASE_URL = "https://iss.moex.com/iss"
ENGINE = "stock"
MARKET = "shares"
BOARD = "tqbr"


HISTORY_PARAMS = {
    "from": "2026-01-01",
    "till": datetime.now().strftime("%Y-%m-%d"),
}


DEFAULT_REQUEST_PARAMS = {
    "iss.meta": "off",
    "iss.only": "marketdata",
    "marketdata.columns": "SECID,LAST,CHANGE,CHANGEPERCENT,OPEN,HIGH,LOW,VALTODAY,VOLTODAY,TIME"
}

REQUEST_TIMEOUT = 30
MAX_RETRIES = 3


STOCKS_LIST: List[str] = [
    "SBER",
    "GAZP",
    "LKOH",
    "ROSN",
]



POSTGRES_HOST = "postgres"
POSTGRES_PORT = 5432
POSTGRES_USER = "airflow"
POSTGRES_PASSWORD = "airflow"
POSTGRES_DATABASE = "airflow"




CLICKHOUSE_HOST = "clickhouse-server"
CLICKHOUSE_PORT = 9000
CLICKHOUSE_USER = "default"
CLICKHOUSE_PASSWORD = "clickhouse123"
CLICKHOUSE_DATABASE = "default"

# ==================== ДОПОЛНИТЕЛЬНЫЕ НАСТРОЙКИ ====================

FILE_NAME_PATTERN = "{ticker}_history.json"
DATE_FORMAT = "%Y%m%d_%H%M%S"

def get_stocks_list() -> List[str]:
    return STOCKS_LIST

def get_data_path() -> str:
    return DATA_PATH

def get_history_params():
    return HISTORY_PARAMS