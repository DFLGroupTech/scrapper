
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from dateutil import parser
from youtube_client import YouTubeClient 
from llm_analyzer import LLMAnalyzer

logger = logging.getLogger(__name__)

def scrape_leader_videos(leader_name: str, keywords: List[str] = None, months: int = 6) -> List[Dict[str, Any]]:
    """
    Search for videos, get transcripts, and extract insights via LLM.
    Filters videos older than 'months'.
    """
    if keywords is None:
        keywords = []
        
    try:
        yt_client = YouTubeClient()
        llm_client = LLMAnalyzer()
    except Exception as e:
        logger.error(f"Client init failed: {e}")
        return []
        
    query = f"{leader_name} {' '.join(keywords)}"
    logger.info(f"Searching YouTube for: {query}")
    
    # Search
    videos = yt_client.search_videos(query, max_results=5)
    
    # Filter by date
    cutoff_date = datetime.now() - timedelta(days=30*months)
    filtered_videos = []
    
    for v in videos:
        pub_at = v.get('published_at')
        if pub_at:
            try:
                # published_at format from YouTube API usually ISO8601
                # parser.parse handles it well
                dt = parser.parse(pub_at).replace(tzinfo=None)
                if dt >= cutoff_date:
                    filtered_videos.append(v)
            except:
                pass
                
    logger.info(f"Found {len(filtered_videos)} videos within last {months} months.")
    
    all_insights = []
    
    for video in filtered_videos:
        logger.info(f"Analyzing Video: {video['title']}")
        transcript = yt_client.get_transcript(video['video_id'])
        
        if not transcript:
            continue
            
        quotes = llm_client.analyze_transcript(transcript, leader_name)
        
        if quotes:
            for quote in quotes:
                quote_data = {
                    "leader": leader_name,
                    "video_title": video['title'],
                    "video_url": video['url'],
                    "published_at": video['published_at'],
                    "quote": quote.get('quote'),
                    "topic": quote.get('topic'),
                    "sentiment": quote.get('sentiment'),
                    "context": quote.get('context'),
                    "tags": quote.get('tags', []),
                    "extracted_at": datetime.utcnow().isoformat()
                }
                all_insights.append(quote_data)
                
    return all_insights
