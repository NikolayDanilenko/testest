
import logging
from typing import List, Dict, Any
from datetime import datetime, timedelta

from stocks.scripts.api import MOEXClient
from stocks.scripts.clickhouse_client import ClickHouseClient
from stocks.config import (
    STOCKS_LIST, MOEX_API_BASE_URL, ENGINE, MARKET, BOARD,
    CLICKHOUSE_HOST, CLICKHOUSE_PORT, CLICKHOUSE_USER,
    CLICKHOUSE_PASSWORD, CLICKHOUSE_DATABASE
)

logger = logging.getLogger(__name__)


class ClickHouseLoader:


    def __init__(self):
        self.api_client = MOEXClient(MOEX_API_BASE_URL, ENGINE, MARKET, BOARD)
        self.ch_client = ClickHouseClient(
            host=CLICKHOUSE_HOST,
            port=CLICKHOUSE_PORT,
            user=CLICKHOUSE_USER,
            password=CLICKHOUSE_PASSWORD,
            database=CLICKHOUSE_DATABASE
        )

    def load_all_stocks(self, from_date: str = "2026-01-01") -> Dict[str, Any]:

        logger.info("=" * 60)
        logger.info("Начинаем загрузку данных MOEX в ClickHouse")

        # Проверяем подключение
        if not self.ch_client.test_connection():
            raise Exception("Нет подключения к ClickHouse")

        total_inserted = 0
        results = {}

        for ticker in STOCKS_LIST:
            logger.info(f"\n--- Обрабатываем тикер: {ticker} ---")


            last_date = self.ch_client.get_last_date(ticker)


            if last_date and str(last_date) != "1970-01-01":
                start_date = (last_date + timedelta(days=1)).strftime("%Y-%m-%d")
                logger.info(f"Последняя загрузка: {last_date}, загружаем с {start_date}")
            else:
                start_date = from_date
                logger.info(f"Первая загрузка для {ticker}, начинаем с {start_date}")

            end_date = datetime.now().strftime("%Y-%m-%d")

            if start_date > end_date:
                logger.info(f"Нет новых данных для {ticker}")
                results[ticker] = {'status': 'no_new_data', 'inserted': 0}
                continue


            params = {"from": start_date, "till": end_date}
            data = self.api_client.fetch_history_data(ticker, params)

            if data:
                inserted = self.ch_client.insert_data(data)
                total_inserted += inserted
                results[ticker] = {
                    'status': 'success',
                    'inserted': inserted,
                    'records': len(data),
                    'first_date': data[0]['trade_date'] if data else None,
                    'last_date': data[-1]['trade_date'] if data else None
                }
                logger.info(f"✓ {ticker}: загружено {inserted} записей")
            else:
                results[ticker] = {'status': 'failed', 'inserted': 0}
                logger.warning(f"✗ {ticker}: данные не получены")

        logger.info("\n" + "=" * 60)
        logger.info("ЗАГРУЗКА ЗАВЕРШЕНА")
        logger.info(f"Всего вставлено: {total_inserted} записей")
        logger.info("=" * 60)

        return {
            'total_inserted': total_inserted,
            'results': results
        }


def load_to_clickhouse_task(**context):

    loader = ClickHouseLoader()
    result = loader.load_all_stocks(from_date="2026-01-01")

    if result['total_inserted'] == 0:
        logger.warning("Нет новых данных для загрузки")

    return result