
import os
import json
import logging
from typing import List, Dict, Any
from apify_client import ApifyClient
from dotenv import load_dotenv
import pandas as pd
from datetime import datetime, timedelta
from dateutil import parser

# Load env
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class LinkedInScraper:
    def __init__(self):
        self.api_token = os.getenv("APIFY_API_TOKEN")
        if not self.api_token:
            logger.warning("APIFY_API_TOKEN not found. Scraper will fail if run.")
            self.client = None
        else:
            self.client = ApifyClient(self.api_token)
            
    def scrape_posts(self, profile_urls: List[str], months: int = 6) -> List[Dict[str, Any]]:
        """
        Triggers the 'linkedin-post-scraper' actor on Apify.
        Filters posts older than 'months'.
        """
        if not self.client:
            logger.error("Apify Client not initialized.")
            return []

        # Actor ID: 'apimaestro/linkedin-profile-posts'
        actor_id = "apimaestro/linkedin-profile-posts" 
        
        # We might need to fetch more posts to ensure we cover the time range, 
        # but for now let's set a reasonable limit.
        run_input = {
            "profileUrls": profile_urls,
            "maxPosts": 20, # Fetch top 20 and filter by date
            "minDelay": 2,
            "maxDelay": 10,
        }
        
        logger.info(f"Starting Apify scrape for {len(profile_urls)} profiles...")
        
        try:
            # Run the actor and wait for it to finish
            run = self.client.actor(actor_id).call(run_input=run_input)
            
            # Fetch results from the run's dataset
            dataset_id = run["defaultDatasetId"]
            logger.info(f"Scrape finished. Fetching data from {dataset_id}...")
            
            items = []
            cutoff_date = datetime.now() - timedelta(days=30*months)
            
            for item in self.client.dataset(dataset_id).iterate_items():
                # Filter by date
                post_date_str = item.get("date")
                if post_date_str:
                    try:
                        post_date = parser.parse(post_date_str).replace(tzinfo=None) # naive comparison
                        if post_date >= cutoff_date:
                            items.append(item)
                    except Exception as e:
                        logger.warning(f"Could not parse date {post_date_str}: {e}")
                        # If no date, maybe keep it or drop it? Let's drop safely.
                        continue
                else:
                    # If date is missing, we can't verify age.
                    continue

            return items
            
        except Exception as e:
            logger.error(f"Apify scrape failed: {e}")
            return []

    def normalize_data(self, raw_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Converts Apify raw JSON into our standard format.
        """
        normalized = []
        for post in raw_data:
            try:
                item = {
                    "source": "linkedin",
                    "leader": post.get("authorName", "Unknown"),
                    "url": post.get("url"),
                    "published_at": post.get("date"),
                    "text": post.get("text") or post.get("description", ""),
                    "likes": post.get("likesCount", 0),
                    "comments": post.get("commentsCount", 0),
                    "scraped_at": datetime.now().isoformat()
                }
                normalized.append(item)
            except Exception as e:
                logger.warning(f"Failed to normalize item: {e}")
                continue
                
        return normalized

def scrape_leader(leader_data: Dict[str, Any], months: int = 6) -> List[Dict[str, Any]]:
    """
    Main entry point for external callers.
    """
    scraper = LinkedInScraper()
    
    url = leader_data.get('linkedin_url')
    if not url:
        logger.warning(f"No LinkedIn URL for {leader_data.get('name')}")
        return []
        
    raw_data = scraper.scrape_posts([url], months=months)
    clean_data = scraper.normalize_data(raw_data)
    
    return clean_data
