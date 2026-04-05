from clickhouse_driver import Client
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, date

logger = logging.getLogger(__name__)


class ClickHouseClient:

    def __init__(self, host: str = 'clickhouse-server', port: int = 9000,
                 user: str = 'default', password: str = 'clickhouse123',
                 database: str = 'default'):
        try:
            self.client = Client(
                host=host,
                port=port,
                user=user,
                password=password,
                database=database
            )
            logger.info(f"Подключение к ClickHouse: {host}:{port}")
        except Exception as e:
            logger.error(f"Ошибка подключения к ClickHouse: {e}")
            raise

    def insert_data(self, data: List[Dict[str, Any]]) -> int:

        if not data:
            logger.info("Нет данных для вставки")
            return 0

        rows = []
        for row in data:
            trade_date = row['trade_date']
            if isinstance(trade_date, str):
                trade_date = datetime.strptime(trade_date, '%Y-%m-%d').date()

            rows.append((
                row['ticker'],
                trade_date,
                float(row['open']) if row['open'] else None,
                float(row['high']) if row['high'] else None,
                float(row['low']) if row['low'] else None,
                float(row['close']) if row['close'] else None,
                int(row['volume']) if row['volume'] else 0,
                datetime.now()
            ))

        query = """
        INSERT INTO moex_stocks_history 
        (ticker, trade_date, open, high, low, close, volume, update_time)
        VALUES
        """

        try:
            self.client.execute(query, rows)
            logger.info(f"Вставлено {len(rows)} записей в ClickHouse")
            return len(rows)
        except Exception as e:
            logger.error(f"Ошибка вставки данных: {e}")
            raise

    def get_last_date(self, ticker: str) -> Optional[str]:
        query = f"""
        SELECT max(trade_date) 
        FROM moex_stocks_history 
        WHERE ticker = '{ticker}'
        """
        try:
            result = self.client.execute(query)
            last_date = result[0][0] if result[0][0] else None
            logger.info(f"Последняя дата для {ticker}: {last_date}")
            return last_date
        except Exception as e:
            logger.error(f"Ошибка получения последней даты: {e}")
            return None

    def test_connection(self) -> bool:
        try:
            result = self.client.execute("SELECT version()")
            logger.info(f"ClickHouse версия: {result[0][0]}")
            return True
        except Exception as e:
            logger.error(f"Ошибка подключения: {e}")
            return False