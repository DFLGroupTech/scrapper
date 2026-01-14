
import os
import json
import logging
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv
from src.youtube_client import YouTubeClient
from src.llm_analyzer import LLMAnalyzer

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def load_leaders(path: str) -> list:
    try:
        with open(path, 'r') as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Failed to load leaders file: {e}")
        return []

def main():
    logger.info("Starting Content Extraction Prototype...")
    
    # Initialize Clients
    try:
        yt_client = YouTubeClient()
        llm_client = LLMAnalyzer()
    except ValueError as e:
        logger.error(f"Initialization Failed: {e}")
        return

    leaders = load_leaders('config/leaders.json')
    all_insights = []

    for leader in leaders:
        name = leader['name']
        keywords = leader.get('keywords', [])
        query = f"{name} {' '.join(keywords)}"
        
        logger.info(f"Processing Leader: {name}")
        
        # 1. Search Videos
        videos = yt_client.search_videos(query, max_results=3) # Limit to 3 for prototype speed
        
        for video in videos:
            logger.info(f"  > Analyzing Video: {video['title']}")
            
            # 2. Get Transcript
            transcript = yt_client.get_transcript(video['video_id'])
            
            if not transcript:
                logger.warning(f"    Skipping (No text found)")
                continue
                
            # 3. Analyze with LLM
            logger.info(f"    Sending {len(transcript)} chars to LLM...")
            quotes = llm_client.analyze_transcript(transcript, name)
            
            if quotes:
                logger.info(f"    Found {len(quotes)} quotes!")
                for quote in quotes:
                    # Flatten data for CSV
                    quote_data = {
                        "leader": name,
                        "video_title": video['title'],
                        "video_url": video['url'],
                        "published_at": video['published_at'],
                        "quote": quote.get('quote'),
                        "topic": quote.get('topic'),
                        "sentiment": quote.get('sentiment'),
                        "context": quote.get('context'),
                        "extracted_at": datetime.utcnow().isoformat()
                    }
                    all_insights.append(quote_data)
            else:
                logger.info("    No relevant quotes found.")

    # 4. Save Results
    if all_insights:
        df = pd.DataFrame(all_insights)
        output_path = f"data/processed/insights_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        df.to_csv(output_path, index=False)
        logger.info(f"✅ Extraction Complete! Saved {len(df)} insights to {output_path}")
    else:
        logger.warning("No insights found for any leader.")

if __name__ == "__main__":
    main()
