# src/crawlers/job_crawler.py

from datetime import datetime
from typing import Dict
from src.crawlers.base_crawler import BaseCrawler


class JobCrawler(BaseCrawler):
    """
    Base class cho crawler job (ITViec, TopDev, LinkedIn)
    """

    def __init__(self, source: str, **kwargs):
        super().__init__(**kwargs)
        self.source = source

    def create_job_posting(self, data: Dict) -> Dict:
        """
        Chuẩn hoá dữ liệu job trước khi đưa vào schema
        """
        data["source"] = self.source
        data["crawled_at"] = datetime.utcnow()
        return data
