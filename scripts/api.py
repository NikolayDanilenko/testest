
import requests
import json
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime

logger = logging.getLogger(__name__)


class MOEXClient:

    def __init__(self, base_url: str, engine: str, market: str, board: str):
        self.base_url = base_url.rstrip('/')
        self.engine = engine
        self.market = market
        self.board = board
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (compatible; MOEX Data Collector)'
        })

    def fetch_history_data(self, ticker: str, params: Dict[str, Any]) -> Optional[List[Dict[str, Any]]]:

        url = (f"{self.base_url}/engines/{self.engine}/markets/{self.market}/"
               f"securities/{ticker}/candles.json")


        candles_params = {
            "from": params.get("from"),
            "till": params.get("till"),
            "interval": 24,  # Дневные свечи
            "iss.meta": "off"
        }

        try:
            logger.info(f"Запрос данных для {ticker} с {params.get('from')} по {params.get('till')}")
            response = self.session.get(url, params=candles_params, timeout=30)
            response.raise_for_status()

            raw_data = response.json()

            if 'candles' not in raw_data or not raw_data['candles'].get('data'):
                logger.warning(f"Нет данных для {ticker}")
                return []

            columns = raw_data['candles']['columns']
            history_data = []

            for row in raw_data['candles']['data']:
                data_dict = dict(zip(columns, row))
                trade_date = data_dict.get('begin')
                if trade_date:
                    trade_date = trade_date[:10]  # Берем только дату YYYY-MM-DD

                history_data.append({
                    'ticker': ticker,
                    'trade_date': trade_date,
                    'open': data_dict.get('open'),
                    'high': data_dict.get('high'),
                    'low': data_dict.get('low'),
                    'close': data_dict.get('close'),
                    'volume': data_dict.get('volume')
                })

            logger.info(f"Получено {len(history_data)} записей для {ticker}")


            if history_data:
                logger.info(
                    f"Первая дата: {history_data[0]['trade_date']}, последняя: {history_data[-1]['trade_date']}")

            return history_data

        except Exception as e:
            logger.error(f"Ошибка получения данных для {ticker}: {e}")
            return None

    def fetch_and_parse(self, ticker: str, params: Dict[str, Any]) -> Optional[Dict[str, Any]]:
       
        url = (f"{self.base_url}/engines/{self.engine}/markets/{self.market}/"
               f"boards/{self.board}/securities/{ticker}.json")

        try:
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            raw_data = response.json()

            if 'marketdata' not in raw_data or not raw_data['marketdata'].get('data'):
                return None

            row = raw_data['marketdata']['data'][0]
            columns = raw_data['marketdata']['columns']
            data_dict = dict(zip(columns, row))

            return {
                'ticker': ticker,
                'timestamp': datetime.now().isoformat(),
                'last_price': data_dict.get('LAST'),
                'change': data_dict.get('CHANGE'),
                'change_percent': data_dict.get('CHANGEPERCENT'),
                'open': data_dict.get('OPEN'),
                'high': data_dict.get('HIGH'),
                'low': data_dict.get('LOW'),
                'volume': data_dict.get('VOLTODAY'),
                'value': data_dict.get('VALTODAY'),
                'trade_time': data_dict.get('TIME')
            }

        except Exception as e:
            logger.error(f"Ошибка: {e}")
            return None