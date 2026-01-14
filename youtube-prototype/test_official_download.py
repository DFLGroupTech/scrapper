
import os
import googleapiclient.discovery
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("YOUTUBE_API_KEY")

def test_captions_download(caption_id):
    # Note: captions.download requires OAuth2 usually, testing with API Key first.
    # Documentation says: "The method requires an authorization token that grants permission to the account that owns the video."
    
    youtube = googleapiclient.discovery.build("youtube", "v3", developerKey=api_key)

    print(f"Testing captions.download for ID: {caption_id}")
    try:
        request = youtube.captions().download(
            id=caption_id,
            tfmt="srt"
        )
        response = request.execute()
        print("Success! Content length:", len(response))
        print("Snippet:", response[:100])
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    # Use the ID found in the previous step: AUieDaZZ8r0c5aW8s8-Q7YpgQkFR_RUrlkr9iCJAt6nFYzgd_ko
    test_captions_download("AUieDaZZ8r0c5aW8s8-Q7YpgQkFR_RUrlkr9iCJAt6nFYzgd_ko")
