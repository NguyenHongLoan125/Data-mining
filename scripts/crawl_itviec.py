import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

import logging
from datetime import datetime
from src.crawlers.itviec_crawler import ITViecCrawler
from src.storage.db_storage import DBStorage
from src.schemas.job import JobPosting

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class CrawlerStats:
    """Track crawler statistics"""
    def __init__(self):
        self.total_saved = 0
        self.total_updated = 0
        self.total_failed = 0
        self.start_time = datetime.now()
    
    def increment_saved(self):
        self.total_saved += 1
    
    def increment_updated(self):
        self.total_updated += 1
    
    def increment_failed(self):
        self.total_failed += 1
    
    def print_summary(self):
        """Print crawling summary"""
        duration = (datetime.now() - self.start_time).total_seconds()
        
        print(f"\n{'='*60}")
        print("CRAWLING SUMMARY")
        print(f"{'='*60}")
        print(f"Total jobs saved:    {self.total_saved}")
        print(f"Total jobs updated:  {self.total_updated}")
        print(f"Total jobs failed:   {self.total_failed}")
        print(f"Duration:            {duration:.2f} seconds")
        print(f"{'='*60}\n")


def crawl_itviec(pages: int = 1, max_jobs: int = 5, headless: bool = False):
    """Main crawling function"""
    crawler = None
    stats = CrawlerStats()
    
    try:
        logger.info("Initializing ITViec crawler...")
        crawler = ITViecCrawler(delay_min=3, delay_max=6, headless=headless)
        
        logger.info(f"Starting crawl - Pages: {pages}, Max jobs per page: {max_jobs}")
        
        with DBStorage() as storage:
            for job_posting in crawler.crawl(pages=pages, max_jobs=max_jobs):
                try:
                    # Verify job_posting type
                    if not isinstance(job_posting, JobPosting):
                        logger.warning(f"Invalid job posting type: {type(job_posting)}")
                        stats.increment_failed()
                        continue
                    
                    # Check if job exists
                    existing = storage.get_job(job_posting.job_id)
                    
                    # Save to database
                    job_db = storage.save_job(job_posting)
                    
                    if job_db:
                        if existing:
                            stats.increment_updated()
                            logger.info(f"✓ [{stats.total_updated}] Updated: {job_posting.title[:60]}...")
                        else:
                            stats.increment_saved()
                            logger.info(f"✓ [{stats.total_saved}] Saved: {job_posting.title[:60]}...")
                        
                        logger.info(f"   Company: {job_posting.company_name}")
                        logger.info(f"   Location: {job_posting.location or 'N/A'}")
                    else:
                        stats.increment_failed()
                        logger.warning(f"✗ Failed to save: {job_posting.title[:50]}")
                        
                except Exception as e:
                    logger.error(f"Error processing job: {e}")
                    stats.increment_failed()
                    continue
        
        stats.print_summary()
        
    except KeyboardInterrupt:
        logger.info("\n⚠ Crawler stopped by user")
        stats.print_summary()
    except Exception as e:
        logger.error(f"Error in main crawler: {e}")
        import traceback
        traceback.print_exc()
        stats.print_summary()
    finally:
        if crawler:
            logger.info("Closing crawler...")
            crawler.close()


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='ITViec Job Crawler')
    parser.add_argument('--pages', type=int, default=1, help='Number of pages to crawl')
    parser.add_argument('--max-jobs', type=int, default=5, help='Max jobs per page')
    parser.add_argument('--headless', action='store_true', help='Run in headless mode')
    
    args = parser.parse_args()
    
    crawl_itviec(
        pages=args.pages,
        max_jobs=args.max_jobs,
        headless=args.headless
    )