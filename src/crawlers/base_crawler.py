# import time
# import random
# import logging
# from abc import ABC, abstractmethod
# from typing import Dict, Generator

# # Logger dùng chung cho crawler
# logger = logging.getLogger(__name__)

# # Danh sách User-Agent (có thể mở rộng)
# USER_AGENTS = [
#     "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
#     "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",

#     "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
#     "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",

#     "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
#     "(KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
# ]


# class BaseCrawler(ABC):
#     """
#     Base class cho tất cả crawler.

#     Cung cấp:
#     - Rate limiting (delay)
#     - Random User-Agent
#     - Retry logic
#     - Logging
#     """

#     def __init__(
#         self,
#         delay_min: int = 2,            #chờ ít nhất 2s
#         delay_max: int = 5,            #chờ nhiều nhất 5s
#         max_retries: int = 3,          #số lần thử lại nếu lỗi
#     ):
#         self.delay_min = delay_min
#         self.delay_max = delay_max
#         self.max_retries = max_retries

#     # ===== ABSTRACT METHODS =====
#     @abstractmethod
#     def crawl(self, **kwargs) -> Generator[Dict, None, None]:
#         """Crawl và yield từng item"""
#         pass

#     @abstractmethod
#     def parse_item(self, raw_data) -> Dict:
#         """Parse HTML/JSON thành dict chuẩn"""
#         pass

#     # ===== COMMON UTILITIES =====
#     def random_delay(self):
#         """
#         Delay ngẫu nhiên giữa các request để tránh bị block.
#         """
#         delay = random.uniform(self.delay_min, self.delay_max)
#         logger.debug(f"Sleeping for {delay:.2f} seconds")
#         time.sleep(delay)

#     def get_headers(self) -> Dict[str, str]:
#         """
#         "Headers với random User-Agent.
#         """
#         headers = {
#             "User-Agent": random.choice(USER_AGENTS),
#             "Accept": "text/html,application/json;q=0.9,*/*;q=0.8",
#             "Accept-Language": "en-US,en;q=0.9",
#             "Connection": "keep-alive",
#         }
#         return headers

#     def handle_error(self, error: Exception, url: str) -> bool:
#         """
#         Xử lý lỗi khi crawl.

#         Return:
#         - True  → retry
#         - False → bỏ qua
#         """
#         logger.error(f"Error while crawling {url}: {error}")
#         return True
# src/crawlers/base_crawler.py
import time
import random
import logging
from abc import ABC, abstractmethod
from typing import Dict, Generator, List

logger = logging.getLogger(__name__)

# Centralized User-Agent list
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) "
    "Gecko/20100101 Firefox/121.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15",
]


class BaseCrawler(ABC):
    """
    Base class for all crawlers.
    
    Provides:
    - Rate limiting (delay)
    - Random User-Agent
    - Retry logic
    - Logging
    """

    def __init__(
        self,
        delay_min: int = 2,
        delay_max: int = 5,
        max_retries: int = 3,
    ):
        self.delay_min = delay_min
        self.delay_max = delay_max
        self.max_retries = max_retries

    @abstractmethod
    def crawl(self, **kwargs) -> Generator[Dict, None, None]:
        """Crawl and yield each item"""
        pass

    @abstractmethod
    def parse_item(self, raw_data) -> Dict:
        """Parse HTML/JSON to standard dict"""
        pass

    def random_delay(self):
        """Random delay between requests to avoid blocking"""
        delay = random.uniform(self.delay_min, self.delay_max)
        logger.debug(f"Sleeping for {delay:.2f} seconds")
        time.sleep(delay)

    def get_random_user_agent(self) -> str:
        """Get random User-Agent from list"""
        return random.choice(USER_AGENTS)

    def get_headers(self) -> Dict[str, str]:
        """Headers with random User-Agent"""
        return {
            "User-Agent": self.get_random_user_agent(),
            "Accept": "text/html,application/json;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
            "Connection": "keep-alive",
        }

    def handle_error(self, error: Exception, url: str) -> bool:
        """
        Handle error when crawling.
        
        Return:
        - True  → retry
        - False → skip
        """
        logger.error(f"Error while crawling {url}: {error}")
        return True