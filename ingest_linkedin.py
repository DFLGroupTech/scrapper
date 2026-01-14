
import pandas as pd
import requests
import json
import os

API_URL = "http://0.0.0.0:8000/insights"

def ingest_data(file_path):
    if not os.path.exists(file_path):
        print(f"File not found: {file_path}")
        return

    df = pd.read_csv(file_path)
    # Fix Nan values which break JSON
    df = df.fillna("")
    print(f"Loaded {len(df)} posts. Ingesting...")

    success_count = 0
    for _, row in df.iterrows():
        # Construct payload
        # Note: We treat the post text as the "content" and create a dummy "quote" for now
        # Ideally, we run the LLM analyzer here to extract real quotes.
        # For this prototype integration, we treat the whole post as a quote if short, or just store safely.
        
        payload = {
            "leader_name": row['leader'],
            "source": "linkedin",
            "url": row['url'],
            "content": row['text'] or "",
            "published_at": row['published_at'], # Ensure ISO format if possible
            "quotes": [
                {
                    "quote": (row['text'] or "")[:200] + "...", # First 200 chars as 'quote' for dashboard preview
                    "topic": "General",
                    "sentiment": "Neutral",
                    "context": "LinkedIn Post"
                }
            ]
        }

        try:
            res = requests.post(API_URL, json=payload)
            if res.status_code == 200:
                success_count += 1
            else:
                print(f"Failed: {row['url']} - {res.text}")
        except Exception as e:
            print(f"Error: {e}")

    print(f"Ingestion Complete. Success: {success_count}/{len(df)}")

if __name__ == "__main__":
    # Find the latest CSV
    data_dir = "linkedin-integration/data/"
    files = [f for f in os.listdir(data_dir) if f.endswith('.csv')]
    if files:
        latest = sorted(files)[-1]
        ingest_data(os.path.join(data_dir, latest))
    else:
        print("No CSV files found.")
