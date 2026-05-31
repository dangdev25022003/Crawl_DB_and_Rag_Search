import subprocess
import logging
import os
from typing import Optional

logger = logging.getLogger(__name__)


class CrawlerTrigger:
    """Trigger Shopee crawler to fetch new data"""
    
    def __init__(self, crawler_path: str = "Shopee_Crawler/main.py"):
        """
        Initialize crawler trigger
        
        Args:
            crawler_path: Path to the crawler main script
        """
        self.crawler_path = crawler_path
    
    def trigger_crawl(self, query: str, max_products: int = 50) -> bool:
        """
        Trigger crawler for a specific query
        
        Args:
            query: Search query to crawl
            max_products: Maximum number of products to crawl
            
        Returns:
            True if crawl was successful, False otherwise
        """
        try:
            logger.info(f"Triggering crawler for query: {query}")
            
            # Update environment to set the query
            env = os.environ.copy()
            env['SHOPEE_KEYWORDS'] = query
            env['SHOPEE_MAX_PRODUCTS'] = str(max_products)
            
            # Run the crawler
            result = subprocess.run(
                ['python', self.crawler_path],
                cwd=os.getcwd(),
                env=env,
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )
            
            if result.returncode == 0:
                logger.info("Crawler completed successfully")
                logger.info(f"Crawler output: {result.stdout}")
                return True
            else:
                logger.error(f"Crawler failed with return code {result.returncode}")
                logger.error(f"Crawler error: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            logger.error("Crawler timed out after 5 minutes")
            return False
        except Exception as e:
            logger.error(f"Error triggering crawler: {e}")
            return False
    
    def trigger_auto_find_crawl(self, query: str) -> bool:
        """
        Trigger crawler with auto-find shops enabled
        
        Args:
            query: Search query to crawl
            
        Returns:
            True if crawl was successful, False otherwise
        """
        try:
            logger.info(f"Triggering auto-find crawler for query: {query}")
            
            # Update environment to enable auto-find
            env = os.environ.copy()
            env['SHOPEE_AUTO_FIND_SHOPS'] = '1'
            env['SHOPEE_KEYWORDS'] = query
            env['SHOPEE_MAX_SHOP_PAGES'] = '2'  # Limit to 2 pages for speed
            
            # Run the crawler
            result = subprocess.run(
                ['python', self.crawler_path],
                cwd=os.getcwd(),
                env=env,
                capture_output=True,
                text=True,
                timeout=600  # 10 minute timeout for auto-find
            )
            
            if result.returncode == 0:
                logger.info("Auto-find crawler completed successfully")
                return True
            else:
                logger.error(f"Auto-find crawler failed with return code {result.returncode}")
                logger.error(f"Crawler error: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            logger.error("Auto-find crawler timed out after 10 minutes")
            return False
        except Exception as e:
            logger.error(f"Error triggering auto-find crawler: {e}")
            return False
