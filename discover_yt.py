
from youtube_transcript_api import YouTubeTranscriptApi
import inspect

print(f"Type of YouTubeTranscriptApi: {type(YouTubeTranscriptApi)}")
print(f"Dir: {dir(YouTubeTranscriptApi)}")

try:
    yt = YouTubeTranscriptApi()
    print(f"Instance Dir: {dir(yt)}")
except:
    print("Cannot instantiate.")
