
from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from supabase import create_client, Client
import os
import sys
import logging
from dotenv import load_dotenv
from pydantic import BaseModel
from typing import List, Optional

# Load env variables for this process
env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
load_dotenv(env_path)

# Setup paths for side-loaded scrapers
# We append the 'src' directories of the sibling projects to sys.path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(os.path.join(BASE_DIR, "linkedin-integration", "src"))
sys.path.append(os.path.join(BASE_DIR, "youtube-prototype", "src"))

# Now try imports (gracefully handle if missing dependencies)
try:
    import linkedin_worker
    import scraper as youtube_scraper
    SCRAPERS_AVAILABLE = True
except ImportError as e:
    print(f"WARNING: Scraper modules could not be imported: {e}")
    SCRAPERS_AVAILABLE = False

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("api")

app = FastAPI(title="Cyber Security Leaders Intelligence API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allow all for local dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Supabase
url: str = os.environ.get("SUPABASE_URL")
key: str = os.environ.get("SUPABASE_KEY")

if not url or not key:
    print("WARNING: Supabase URL or Key not set. DB features will fail.")
    supabase = None
else:
    try:
        supabase: Client = create_client(url, key)
    except Exception as e:
        print(f"Error creating Supabase client: {e}")
        supabase = None

@app.on_event("startup")
async def startup_event():
    logger.info("--------------------------------------------------")
    logger.info("   CISO INTELLIGENCE SYSTEM STARTING...")
    logger.info("--------------------------------------------------")
    
    if supabase:
        try:
            # Test connection
            supabase.table("leaders").select("count", count="exact").execute()
            logger.info("✅ DATABASE CONNECTED: System Intelligence Online")
        except Exception as e:
            logger.warning(f"⚠️  DATABASE ERROR: {e}")
            logger.warning("   Using Mock Mode for demonstration.")
    else:
        logger.warning("⚠️  DATABASE NOT CONFIGURED")
        logger.warning("   Using Mock Mode for demonstration.")


# --- Models ---

class LeaderCreate(BaseModel):
    name: str
    role: Optional[str] = None
    company: Optional[str] = None
    linkedin_url: Optional[str] = None
    keywords: Optional[List[str]] = []

class InsightCreate(BaseModel):
    leader_name: str
    source: str # youtube, linkedin
    url: str
    content: str # transcript or post text
    published_at: Optional[str] = None
    quotes: List[dict] # {quote, topic, sentiment, context}

# --- Helper Functions ---

def run_scrapers_for_leader(leader_id: int, leader_data: dict, months: int = 6):
    """
    Background task to run scrapers and save results.
    """
    logger.info(f"Background: Starting scrape for {leader_data['name']}...")
    
    if not SCRAPERS_AVAILABLE:
        logger.error("Scrapers not available. Skipping.")
        return

    # 1. LinkedIn
    if leader_data.get('linkedin_url'):
        try:
            logger.info(f"Scraping LinkedIn for {leader_data['name']}...")
            posts = linkedin_worker.scrape_leader(leader_data, months=months)
            save_normalized_content(leader_id, posts)
        except Exception as e:
            logger.error(f"LinkedIn scrape failed: {e}")

    # 2. YouTube
    if leader_data.get('keywords') or True: # Always try searching by name
        try:
            logger.info(f"Scraping YouTube for {leader_data['name']}...")
            # Ensure name is part of query
            keywords = leader_data.get('keywords', [])
            videos = youtube_scraper.scrape_leader_videos(leader_data['name'], keywords, months=months)
            save_normalized_content(leader_id, videos)
        except Exception as e:
            logger.error(f"YouTube scrape failed: {e}")
            
    logger.info(f"Background: Scrape finished for {leader_data['name']}.")

def save_normalized_content(leader_id: int, items: List[dict]):
    """
    Saves a list of normalized items (from either scraper) to Supabase.
    Expected item keys: source, video_title/text, url, published_at, quotes/sentiment?
    
    The scrapers return slightly different structures, so we unify here.
    """
    if not supabase: 
        return

    for item in items:
        # Determine content
        content_text = item.get('text') or item.get('quote') or ""
        title = item.get('video_title') or "Social Post"
        
        # 1. Save Content Item
        content_data = {
            "leader_id": leader_id,
            "source_type": item.get('source', 'unknown'),
            "title": title,
            "url": item.get('url') or item.get('video_url'),
            "full_text": content_text,
            "published_at": item.get('published_at'),
            "external_id": item.get('url') or item.get('video_url') # Dedupe key
        }
        
        # Upsert content
        try:
            c_res = supabase.table("content_items").upsert(
                content_data, on_conflict="leader_id, external_id"
            ).execute()
            
            # Get ID
            if c_res.data:
                content_id = c_res.data[0]['id']
            else:
                # Fetch if not returned (was ignored)
                fetch = supabase.table("content_items").select("id").eq("leader_id", leader_id).eq("external_id", content_data['external_id']).execute()
                if fetch.data:
                    content_id = fetch.data[0]['id']
                else:
                    continue
            
            # 2. Save Insights (Quotes)
            # YouTube scraper returns 'quote' in the top object sometimes if flat, or we might need to handle list
            # The current YouTube scraper flattens: one item per quote.
            # LinkedIn scraper items are Posts. We might not have 'quotes' yet if we didn't LLM them.
            # Assuming LinkedList items are just raw text for now? 
            # If the item has 'quote', save it as insight.
            
            if item.get('quote'):
                insight_data = {
                    "content_item_id": content_id,
                    "quote": item.get('quote'),
                    "topic": item.get('topic'),
                    "sentiment": item.get('sentiment'),
                    "context": item.get('context'),
                    "tags": item.get('tags', [])
                }
                supabase.table("insights").insert(insight_data).execute()
            elif item.get('text'):
                 # For LinkedIn posts, treat the full text as the "insight/quote" for now
                 insight_data = {
                    "content_item_id": content_id,
                    "quote": item.get('text'), # Use full text as quote
                    "topic": "Social Post",
                    "sentiment": "Neutral", # Default
                    "context": "LinkedIn Update",
                    "tags": []
                }
                 supabase.table("insights").insert(insight_data).execute()
                 
        except Exception as e:
            logger.error(f"Error saving item {item.get('url')}: {e}")

# --- Endpoints ---

@app.get("/")
def read_root():
    return {"status": "ok", "message": "Intelligence System Online"}

@app.get("/leaders")
def get_leaders():
    # Helper to return mock data
    def return_mock():
        logger.info("Database unavailable. Returning mock data.")
        return [
            {
                "id": 1, 
                "name": "Satya Nadella", 
                "role": "CEO", 
                "company": "Microsoft", 
                "linkedin_url": "https://linkedin.com/in/satyanadella"
            },
            {
                "id": 2, 
                "name": "Sundar Pichai", 
                "role": "CEO", 
                "company": "Google", 
                "linkedin_url": "https://linkedin.com/in/sundarpichai"
            },
            {
                "id": 3, 
                "name": "Nikesh Arora", 
                "role": "CEO", 
                "company": "Palo Alto Networks", 
                "linkedin_url": "https://linkedin.com/in/nikesharora"
            }
        ]

    if not supabase:
        return return_mock()
    
    try:
        response = supabase.table("leaders").select("*").execute()
        return response.data
    except Exception as e:
        logger.error(f"Database error: {e}")
        return return_mock()

@app.post("/leaders")
def add_leader(leader: LeaderCreate, background_tasks: BackgroundTasks):
    if not supabase:
        # Mock success
        logger.info(f"MOCK MODE: Adding leader {leader.name}")
        return {"status": "success", "leader_id": 999, "message": "Leader added (Mock Mode). Data not saved."}
    
    # Check existing
    # Note: simple check by name
    exist = supabase.table("leaders").select("*").ilike("name", leader.name).execute()
    if exist.data:
        # Update? Or just return existing
        leader_id = exist.data[0]['id']
        logger.info(f"Leader {leader.name} exists. Triggering update.")
    else:
        # Create
        data = {
            "name": leader.name,
            "role": leader.role,
            "company": leader.company,
            "linkedin_url": leader.linkedin_url,
            "keywords": leader.keywords
        }
        res = supabase.table("leaders").insert(data).execute()
        leader_id = res.data[0]['id']
        logger.info(f"Created leader {leader.name}.")

    # Trigger Scraping
    background_tasks.add_task(run_scrapers_for_leader, leader_id, leader.dict())
    
    return {"status": "success", "leader_id": leader_id, "message": "Leader added/updated. background scraping started."}

@app.get("/insights")
def get_insights(limit: int = 20):
    # Helper to return mock insights
    def return_mock_insights():
        return [
            {
                "id": 101,
                "url": "https://linkedin.com/feed/update/urn:li:activity:7123456789",
                "published_at": "2024-03-15T10:00:00Z",
                "source": "linkedin",
                "full_text": "Cybersecurity is not just a technology issue, it's a business resilience imperative. #Security #Leadership",
                "quote": "Cybersecurity is not just a technology issue, it's a business resilience imperative.",
                "topic": "Strategy",
                "sentiment": "Positive",
                "tags": ["Security", "Leadership"],
                "leaders": {"name": "Satya Nadella"}
            },
            {
                "id": 102,
                "url": "https://youtube.com/watch?v=abcdef",
                "published_at": "2024-03-14T15:30:00Z",
                "source": "youtube",
                "full_text": "We are observing a shift in how threat actors are leveraging AI to automate attacks.",
                "quote": "Threat actors are leveraging AI to automate attacks.",
                "topic": "AI Security",
                "sentiment": "Negative",
                "tags": ["AI", "Threats"],
                "leaders": {"name": "Nikesh Arora"}
            }
        ]

    if not supabase:
        return return_mock_insights()

    try:
        # Fetch insights with nested content_items -> leaders
        response = supabase.table("insights").select("*, content_items(leaders(name), published_at, url, source_type)").order("created_at", desc=True).limit(limit).execute()
        
        # Flatten structure for frontend
        data = response.data
        for item in data:
            if item.get('content_items'):
                ci = item['content_items']
                if ci.get('leaders'):
                    item['leaders'] = ci['leaders']
                item['url'] = ci.get('url')
                item['published_at'] = ci.get('published_at')
                item['source'] = ci.get('source_type')
        
        return data
    except Exception as e:
        logger.error(f"Database error in insights: {e}")
        return return_mock_insights()

@app.post("/insights")
def create_insights(insight: InsightCreate):
    # Legacy endpoint, maybe useful for manual push
    if not supabase:
        return {"error": "Database not configured"}
    return {"status": "deprecated", "message": "Use automatic scraping via /leaders"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
