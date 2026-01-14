
import logging
import sys
import os

# Setup paths
sys.path.append('linkedin-integration/src')
sys.path.append('youtube-prototype/src')

import linkedin_worker
import scraper as youtube_scraper
from dateutil import parser
from datetime import datetime, timedelta

from dotenv import load_dotenv

# Load env from backend/.env explicitly
load_dotenv('backend/.env')

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("debug")

def test_ankit():
    leader = {
        "name": "Raj Shamani",
        "linkedin_url": "https://www.linkedin.com/in/rajshamani/",
        "keywords": ["finance", "business", "podcast", "startups"]
    }
    
    print(f"--- Testing LinkedIn Scrape for {leader['name']} ---")
    try:
        # Increased to 24 months to find older posts
        posts = linkedin_worker.scrape_leader(leader, months=24)
        print(f"✅ LinkedIn: Found {len(posts)} posts in last 24 months.")
        if posts:
            print(f"Sample Post: {posts[0].get('text')[:50]}... ({posts[0].get('published_at')})")
    except Exception as e:
        print(f"❌ LinkedIn Failed: {e}")

    print(f"\n--- Testing YouTube Scrape for {leader['name']} ---")
    try:
        videos = youtube_scraper.scrape_leader_videos(leader['name'], leader['keywords'], months=24)

        print(f"✅ YouTube: Found {len(videos)} insights (videos processed).")
        if videos:
            print(f"Sample Video: {videos[0].get('video_title')}")
    except Exception as e:
        print(f"❌ YouTube Failed: {e}")

if __name__ == "__main__":
    test_ankit()
