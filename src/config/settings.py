# src/config/settings.py
"""
Selenium and crawler configuration settings
"""

import os
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class SeleniumSettings:
    """Selenium configuration settings"""
    
    # Chrome options
    HEADLESS = os.getenv("HEADLESS", "False").lower() == "true"
    WINDOW_SIZE = os.getenv("WINDOW_SIZE", "1920,1080")
    
    # Timeouts
    PAGE_LOAD_TIMEOUT = int(os.getenv("PAGE_LOAD_TIMEOUT", 30))
    ELEMENT_TIMEOUT = int(os.getenv("ELEMENT_TIMEOUT", 10))
    IMPLICIT_WAIT = int(os.getenv("IMPLICIT_WAIT", 5))
    
    # Anti-detection
    DISABLE_BLINK_FEATURES = "AutomationControlled"
    
    # User agents
    USER_AGENTS = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/121.0",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15",
    ]


class CrawlerSettings:
    """Crawler configuration settings"""
    
    # Rate limiting
    DELAY_MIN = int(os.getenv("CRAWLER_DELAY_MIN", 3))
    DELAY_MAX = int(os.getenv("CRAWLER_DELAY_MAX", 6))
    MAX_RETRIES = int(os.getenv("CRAWLER_MAX_RETRIES", 3))
    
    # Data directories
    DATA_DIR = os.getenv("DATA_DIR", "./data")
    RAW_JOBS_DIR = os.path.join(DATA_DIR, "raw")
    PROCESSED_JOBS_DIR = os.path.join(DATA_DIR, "processed")
    
    # Auto-create directories
    @staticmethod
    def create_directories():
        """Create necessary directories"""
        os.makedirs(CrawlerSettings.RAW_JOBS_DIR, exist_ok=True)
        os.makedirs(CrawlerSettings.PROCESSED_JOBS_DIR, exist_ok=True)


# Create directories on import
CrawlerSettings.create_directories()

# Singleton instances
selenium_settings = SeleniumSettings()
crawler_settings = CrawlerSettings()