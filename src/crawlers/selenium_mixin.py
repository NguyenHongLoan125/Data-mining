# import time
# import logging
# from typing import Optional
# from selenium import webdriver
# from selenium.webdriver.chrome.service import Service
# from selenium.webdriver.chrome.options import Options
# from selenium.webdriver.common.by import By
# from selenium.webdriver.support.ui import WebDriverWait
# from selenium.webdriver.support import expected_conditions as EC
# from webdriver_manager.chrome import ChromeDriverManager

# logger = logging.getLogger(__name__)


# class SeleniumMixin:
#     """Mixin class for Selenium functionality - reusable across crawlers"""
    
#     def _init_driver(self, headless: bool = False) -> webdriver.Chrome:
#         """Initialize ChromeDriver with optimized configuration"""
#         options = Options()
#         options.add_argument("--window-size=1920,1080")
#         options.add_argument("--disable-blink-features=AutomationControlled")
#         options.add_argument("--no-sandbox")
#         options.add_argument("--disable-dev-shm-usage")
        
#         if headless:
#             options.add_argument("--headless")
        
#         user_agent = self.get_random_user_agent()
#         options.add_argument(f"user-agent={user_agent}")
#         logger.info(f"Using User-Agent: {user_agent[:50]}...")
        
#         try:
#             service = Service(ChromeDriverManager().install())
#             driver = webdriver.Chrome(service=service, options=options)
#             driver.set_page_load_timeout(30)
#             logger.info("ChromeDriver initialized successfully")
#             return driver
#         except Exception as e:
#             logger.error(f"Failed to initialize ChromeDriver: {e}")
#             raise
    
#     def _wait_for_element(
#         self, 
#         driver: webdriver.Chrome, 
#         by: By, 
#         selector: str, 
#         timeout: int = 15
#     ) -> Optional[webdriver.remote.webelement.WebElement]:
#         """Wait for element to be present"""
#         try:
#             element = WebDriverWait(driver, timeout).until(
#                 EC.presence_of_element_located((by, selector))
#             )
#             return element
#         except Exception as e:
#             logger.warning(f"Element not found: {selector} - {e}")
#             return None
    
#     def _scroll_to_bottom(self, driver: webdriver.Chrome, delay: int = 2):
#         """Scroll to bottom of page"""
#         driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
#         time.sleep(delay)
    
#     def _open_new_tab(self, driver: webdriver.Chrome, url: str) -> bool:
#         """Open URL in new tab and switch to it"""
#         try:
#             main_window = driver.current_window_handle
#             driver.execute_script("window.open('');")
#             driver.switch_to.window(driver.window_handles[-1])
#             driver.get(url)
#             return True
#         except Exception as e:
#             logger.error(f"Error opening new tab: {e}")
#             return False
    
#     def _close_current_tab(self, driver: webdriver.Chrome, main_window: str):
#         """Close current tab and switch back to main window"""
#         try:
#             driver.close()
#             driver.switch_to.window(main_window)
#         except Exception as e:
#             logger.warning(f"Error closing tab: {e}")
    
#     def _check_cloudflare(self, driver: webdriver.Chrome) -> bool:
#         """Check if page is blocked by Cloudflare"""
#         page_title = driver.title.lower()
#         return "cloudflare" in page_title or "verify" in page_title
    
#     def close_driver(self):
#         """Close driver safely"""
#         if hasattr(self, 'driver') and self.driver:
#             try:
#                 self.driver.quit()
#                 logger.info("ChromeDriver closed")
#             except Exception as e:
#                 logger.warning(f"Error closing driver: {e}")

import time
import logging
from typing import Optional

try:
    import undetected_chromedriver as uc
    UNDETECTED_AVAILABLE = True
except ImportError:
    UNDETECTED_AVAILABLE = False
    import selenium.webdriver as webdriver
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.chrome.options import Options
    from webdriver_manager.chrome import ChromeDriverManager

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

logger = logging.getLogger(__name__)


class SeleniumMixin:
    """Mixin class for Selenium functionality with Cloudflare bypass"""
    
    def _init_driver(self, headless: bool = False):
        """Initialize ChromeDriver with anti-detection"""
        
        if UNDETECTED_AVAILABLE:
            logger.info("🔓 Using undetected-chromedriver (Cloudflare bypass)")
            return self._init_undetected_driver(headless)
        else:
            logger.warning("⚠ undetected-chromedriver not available, using regular ChromeDriver")
            logger.warning("   Install with: pip install undetected-chromedriver")
            return self._init_regular_driver(headless)
    
    def _init_undetected_driver(self, headless: bool = False):
        """Initialize undetected ChromeDriver - bypasses Cloudflare"""
        try:
            options = uc.ChromeOptions()
            
            # Essential options
            options.add_argument("--window-size=1920,1080")
            options.add_argument("--start-maximized")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            
            # Disable automation flags
            options.add_argument("--disable-blink-features=AutomationControlled")
            
            if headless:
                options.add_argument("--headless=new")  # Use new headless mode
            
            # Additional stealth options
            options.add_argument("--disable-popup-blocking")
            options.add_argument("--disable-notifications")
            
            # Create driver with undetected-chromedriver
            driver = uc.Chrome(
                options=options,
                driver_executable_path=None,  # Auto-download
                version_main=None,  # Auto-detect Chrome version
                use_subprocess=True
            )
            
            # Set timeouts
            driver.set_page_load_timeout(60)
            driver.implicitly_wait(10)
            
            logger.info("✓ Undetected ChromeDriver initialized successfully")
            return driver
            
        except Exception as e:
            logger.error(f"Failed to initialize undetected ChromeDriver: {e}")
            raise
    
    def _init_regular_driver(self, headless: bool = False):
        """Fallback to regular ChromeDriver"""
        options = Options()
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        
        if headless:
            options.add_argument("--headless")
        
        user_agent = self.get_random_user_agent()
        options.add_argument(f"user-agent={user_agent}")
        logger.info(f"Using User-Agent: {user_agent[:50]}...")
        
        try:
            from webdriver_manager.chrome import ChromeDriverManager
            service = Service(ChromeDriverManager().install())
            driver = webdriver.Chrome(service=service, options=options)
            driver.set_page_load_timeout(30)
            logger.info("ChromeDriver initialized successfully")
            return driver
        except Exception as e:
            logger.error(f"Failed to initialize ChromeDriver: {e}")
            raise
    
    def _wait_for_element(
        self, 
        driver, 
        by: By, 
        selector: str, 
        timeout: int = 15
    ) -> Optional:
        """Wait for element to be present"""
        try:
            element = WebDriverWait(driver, timeout).until(
                EC.presence_of_element_located((by, selector))
            )
            return element
        except Exception as e:
            logger.debug(f"Element not found: {selector} - {e}")
            return None
    
    def _scroll_to_bottom(self, driver, delay: int = 2):
        """Scroll to bottom of page naturally"""
        # Scroll in chunks for more natural behavior
        total_height = driver.execute_script("return document.body.scrollHeight")
        viewport_height = driver.execute_script("return window.innerHeight")
        
        current_position = 0
        while current_position < total_height:
            # Scroll by viewport height
            current_position += viewport_height
            driver.execute_script(f"window.scrollTo(0, {current_position});")
            time.sleep(0.3)  # Small delay between scrolls
        
        time.sleep(delay)
    
    def _open_new_tab(self, driver, url: str) -> bool:
        """Open URL in new tab and switch to it"""
        try:
            main_window = driver.current_window_handle
            driver.execute_script("window.open('');")
            driver.switch_to.window(driver.window_handles[-1])
            driver.get(url)
            return True
        except Exception as e:
            logger.error(f"Error opening new tab: {e}")
            return False
    
    def _close_current_tab(self, driver, main_window: str):
        """Close current tab and switch back to main window"""
        try:
            driver.close()
            driver.switch_to.window(main_window)
        except Exception as e:
            logger.warning(f"Error closing tab: {e}")
    
    def _check_cloudflare(self, driver) -> bool:
        """Check if page is blocked by Cloudflare"""
        try:
            page_title = driver.title.lower()
            is_blocked = (
                "cloudflare" in page_title or 
                "verify" in page_title or 
                "just a moment" in page_title or
                "checking your browser" in page_title
            )
            
            if is_blocked:
                logger.debug(f"Cloudflare detected - Title: {driver.title}")
            
            return is_blocked
        except:
            return False
    
    def _wait_for_page_ready(self, driver, timeout: int = 30) -> bool:
        """Wait for page to be fully loaded and ready"""
        try:
            # Wait for document ready state
            WebDriverWait(driver, timeout).until(
                lambda d: d.execute_script("return document.readyState") == "complete"
            )
            
            # Additional wait for dynamic content
            time.sleep(2)
            
            return True
        except Exception as e:
            logger.warning(f"Page ready check failed: {e}")
            return False
    
    def close_driver(self):
        """Close driver safely"""
        if hasattr(self, 'driver') and self.driver:
            try:
                self.driver.quit()
                logger.info("ChromeDriver closed")
            except Exception as e:
                logger.warning(f"Error closing driver: {e}")