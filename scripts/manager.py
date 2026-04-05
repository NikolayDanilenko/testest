
import json
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

logger = logging.getLogger(__name__)


class HistoryLoader:


    def __init__(self, api_client, data_path: str, file_pattern: str):
        self.api_client = api_client
        self.data_path = Path(data_path)
        self.file_pattern = file_pattern
        self.data_path.mkdir(parents=True, exist_ok=True)
        logger.info(f"Директория для данных: {self.data_path}")

    def _save_to_json(self, data: List[Dict[str, Any]], ticker: str) -> bool:
        if not data:
            logger.warning(f"Нет данных для сохранения по {ticker}")
            return False

        try:

            from stocks.config import HISTORY_PARAMS
            start_date = HISTORY_PARAMS.get("from", "2025-01-01")
            end_date = HISTORY_PARAMS.get("till", datetime.now().strftime("%Y-%m-%d"))

            filename = f"{ticker}_history_{start_date}_{end_date}.json"
            filepath = self.data_path / filename

            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump({
                    'ticker': ticker,
                    'period': f"{start_date} to {end_date}",
                    'download_date': datetime.now().isoformat(),
                    'total_records': len(data),
                    'data': data
                }, f, ensure_ascii=False, indent=2)
            logger.info(f"Сохранены данные для {ticker} ({len(data)} записей)")
            return True
        except Exception as e:
            logger.error(f"Ошибка сохранения для {ticker}: {e}")
            return False

    def load_all(self, stocks_list: List[str], params: Dict[str, Any]) -> Dict[str, bool]:
        logger.info(f"Загрузка исторических данных для {len(stocks_list)} акций")

        results = {}

        with ThreadPoolExecutor(max_workers=5) as executor:
            future_to_ticker = {
                executor.submit(self.api_client.fetch_history_data, ticker, params): ticker
                for ticker in stocks_list
            }

            for future in as_completed(future_to_ticker):
                ticker = future_to_ticker[future]
                try:
                    data = future.result()
                    success = self._save_to_json(data, ticker) if data else False
                    results[ticker] = success

                    if success:
                        logger.info(f"✓ {ticker}: загружено {len(data)} записей")
                    else:
                        logger.warning(f"✗ {ticker}: не удалось загрузить")

                except Exception as e:
                    logger.error(f"✗ {ticker}: ошибка - {e}")
                    results[ticker] = False

        success_count = sum(1 for v in results.values() if v)
        logger.info(f"Загрузка завершена. Успешно: {success_count}/{len(results)}")

        return results


def load_history_task(**context):

    from stocks.config import (
        get_stocks_list, get_data_path, MOEX_API_BASE_URL,
        ENGINE, MARKET, BOARD, get_history_params,
        FILE_NAME_PATTERN
    )
    from stocks.scripts.api import MOEXClient

    stocks_list = get_stocks_list()
    if not stocks_list:
        raise ValueError("Список акций пуст")

    logger.info(f"Загрузка исторических данных (с 2025-01-01) для: {', '.join(stocks_list)}")

    api_client = MOEXClient(MOEX_API_BASE_URL, ENGINE, MARKET, BOARD)

    loader = HistoryLoader(
        api_client=api_client,
        data_path=get_data_path(),
        file_pattern=FILE_NAME_PATTERN
    )

    results = loader.load_all(stocks_list, get_history_params())

    success_count = sum(1 for v in results.values() if v)
    if success_count == 0:
        raise ValueError("Не удалось загрузить данные ни по одной акции")

    logger.info(f"Загрузка завершена. Успешно: {success_count}/{len(stocks_list)}")
    return results


def cleanup_old_files_task(**context):

    from stocks.config import get_data_path

    data_path = Path(get_data_path())
    retention_days = 30

    if not data_path.exists():
        logger.warning(f"Директория {data_path} не существует")
        return

    cutoff_time = datetime.now().timestamp() - (retention_days * 24 * 3600)

    deleted_count = 0
    for file in data_path.glob("*.json"):
        if file.stat().st_mtime < cutoff_time:
            file.unlink()
            deleted_count += 1

    for file in data_path.glob("summary_*.txt"):
        if file.stat().st_mtime < cutoff_time:
            file.unlink()
            deleted_count += 1

    if deleted_count:
        logger.info(f"Удалено {deleted_count} старых файлов")
    else:
        logger.info("Старых файлов для удаления не найдено")