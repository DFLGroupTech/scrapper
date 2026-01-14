
from youtube_transcript_api import YouTubeTranscriptApi

try:
    yt = YouTubeTranscriptApi()
    # Video ID from Raj Shamani's debug output
    video_id = "N5wlsnAryzY" 
    
    print("Listing transcripts...")
    params = yt.list(video_id)
    print(f"List result type: {type(params)}")
    print(f"List result: {params}")
    
    # Check if we can find a transcript
    try:
        # Assuming it returns a TranscriptList object
        t = params.find_transcript(['hi', 'en'])
        print(f"Found transcript: {t}")
        data = t.fetch()
        print(f"Data length: {len(data)}")
    except Exception as e:
        print(f"Find/Fetch failed: {e}")
        
except Exception as e:
    print(f"Top level error: {e}")
