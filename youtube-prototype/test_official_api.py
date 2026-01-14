
import os
import googleapiclient.discovery
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("YOUTUBE_API_KEY")

def test_captions_list(video_id):
    youtube = googleapiclient.discovery.build("youtube", "v3", developerKey=api_key)

    print(f"Testing captions.list for video: {video_id}")
    try:
        request = youtube.captions().list(
            part="snippet",
            videoId=video_id
        )
        response = request.execute()
        print("Success! Items:", response)
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    # Test with one of the video IDs found earlier (Vishal Salvi video: aK6qnz8f4yk)
    test_captions_list("aK6qnz8f4yk")
