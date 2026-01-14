import os
from supabase import create_client
from dotenv import load_dotenv

env_path = os.path.join(os.path.dirname(__file__), '.env')
load_dotenv(env_path)

url = os.environ.get("SUPABASE_URL")
key = os.environ.get("SUPABASE_KEY")

print(f"Testing connection to: {url}")
try:
    supabase = create_client(url, key)
    res = supabase.table("leaders").select("count", count="exact").execute()
    print("SUCCESS: Connected to Database!")
    print(f"Row count in leaders table: {res.count}")
except Exception as e:
    print(f"FAILURE: Could not connect to Database. Error: {e}")
