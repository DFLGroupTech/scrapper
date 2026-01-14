
import os
import json
import logging
from typing import List, Optional, Dict, Any
from googleapiclient.discovery import build
from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled, NoTranscriptFound
import yaml
from datetime import datetime, timedelta

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class YouTubeClient:
    def __init__(self, config_path: str = None):
        if config_path is None:
             # Resolve relative to this file: ../../config/settings.yaml
             base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
             config_path = os.path.join(base_dir, 'config', 'settings.yaml')
             
        self.config = self._load_config(config_path)
        self.api_key = os.getenv("YOUTUBE_API_KEY")
        if not self.api_key:
            raise ValueError("YOUTUBE_API_KEY environment variable is not set.")
        self.youtube = build('youtube', 'v3', developerKey=self.api_key)

    def _load_config(self, path: str) -> Dict[str, Any]:
        """Loads configuration from YAML file."""
        try:
            with open(path, 'r') as f:
                return yaml.safe_load(f)
        except Exception as e:
            logger.error(f"Failed to load config: {e}")
            raise

    def search_videos(self, query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """
        Searches for videos based on the query.
        Uses configuration to filter for closed captions and video duration.
        """
        try:
            # Calculate publishAfter date (e.g., last 6 months to keep it relevant)
            # You can make this configurable too
            search_response = self.youtube.search().list(
                q=query,
                part='id,snippet',
                maxResults=max_results,
                type='video',
                # videoCaption='closedCaption', # Removed to allow auto-captions
                order=self.config['youtube']['order'],
                videoDuration=self.config['youtube']['video_duration'],
                # publishedAfter=published_after # Removed to get historical data
            ).execute()

            videos = []
            for item in search_response.get('items', []):
                videos.append({
                    'video_id': item['id']['videoId'],
                    'title': item['snippet']['title'],
                    'channel_title': item['snippet']['channelTitle'],
                    'published_at': item['snippet']['publishedAt'],
                    'url': f"https://www.youtube.com/watch?v={item['id']['videoId']}"
                })
            
            logger.info(f"Found {len(videos)} videos for query: {query}")
            return videos

        except Exception as e:
            logger.error(f"Error searching videos for {query}: {e}")
            return []

    def get_transcript(self, video_id: str) -> str:
        """
        Retrieves the transcript for a given video ID.
        Uses instance-based fetch() method found in this specific library version.
        """
        try:
            # Instantiate the API
            yt_api = YouTubeTranscriptApi()
            
            # Fetch transcript using list() as get_transcript() doesn't exist in this version
            transcript_list = YouTubeTranscriptApi.list(video_id)
            
            # Try to find a transcript in Hindi or English (manual or auto)
            # This handles 'hi', 'en', 'hi-IN', 'en-IN' preference
            transcript = transcript_list.find_transcript(['hi', 'en', 'hi-IN', 'en-IN'])
            
            transcript_data = transcript.fetch()

            # Combine text
            full_text = " ".join([entry.text for entry in transcript_data])
            
            return full_text

        except Exception as e:
            # Generic catch because specific exceptions might be named differently in this version
            if "TranscriptsDisabled" in str(e) or "NoTranscriptFound" in str(e):
                 logger.warning(f"No transcript found for {video_id}: {e}")
            else:
                 logger.error(f"Error fetching transcript for {video_id}: {e}")
            return ""

if __name__ == "__main__":
    # Smoke Test
    try:
        # NOTE: You must set YOUTUBE_API_KEY env var before running this
        client = YouTubeClient()
        test_videos = client.search_videos("Vishal Salvi Cyber Security")
        if test_videos:
            print(f"Test Video found: {test_videos[0]['title']}")
            transcript = client.get_transcript(test_videos[0]['video_id'])
            print(f"Transcript Snippet: {transcript[:100]}...")
    except Exception as e:
        print(f"Smoke test failed: {e}")
