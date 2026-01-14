# 🛡️ CISO Intelligence Platform

**Automated Cybersecurity Insights Dashboard**

This platform aggregates, analyzes, and visualizes real-time intelligence from India's top Cybersecurity Leaders (CISOs, CEOs, Researchers). It scrapes content from **LinkedIn** and **YouTube**, processes it for insights (using LLMs), stores it in a **Supabase** database, and presents it via a modern **React + Glassmorphism** dashboard.

---

## 🏗️ Architecture

The system is built on a modular microservices-like architecture:

1.  **Data Ingestion Layer (Scrapers)**
    *   **LinkedIn Integration**: Uses **Apify** (Actor: `apimaestro/linkedin-profile-posts`) to scrape recent posts from target leaders.
    *   **YouTube Prototype**: Uses `youtube-transcript-api` and `google-api-python-client` to search videos and extract transcripts (currently utilizing Apify/Proxies recommended for scale).
2.  **Backend Layer (FastAPI)**
    *   **Framework**: FastAPI (Python).
    *   **Database**: Supabase (PostgreSQL) with Row Level Security (RLS).
    *   **Endpoints**: Serves Leaders list and aggregated Insights.
3.  **Frontend Layer (React)**
    *   **Framework**: Vite + React.
    *   **Styling**: Tailwind CSS v4 + Custom Glassmorphism CSS.
    *   **State**: Axios for API consumption.

---

## 🚀 Prerequisites

Ensure you have the following installed:

*   **Python 3.10+** (Recommended: 3.13)
*   **Node.js 18+** & `npm`
*   **Supabase Account** (for Database)
*   **Apify Account** (for LinkedIn Scraping)
*   **OpenAI API Key** (for future LLM analysis)

---

## 🛠️ Setup Guide

### 1. Repository Setup
```bash
git clone <repository_url>
cd ciso-insights
```

### 2. Backend Setup (FastAPI + Supabase)

1.  **Create Virtual Environment**
    We use a shared virtual environment for the project.
    ```bash
    # Create venv if not exists
    python3 -m venv youtube-prototype/venv
    
    # Activate venv
    source youtube-prototype/venv/bin/activate
    ```

2.  **Install Dependencies**
    ```bash
    pip install -r backend/requirements.txt
    ```

3.  **Configure Supabase Database**
    *   Go to [Supabase SQL Editor](https://supabase.com/dashboard/project/_/sql).
    *   Copy content from `backend/database/schema.sql`.
    *   Run the SQL to create tables (`leaders`, `content_items`, `insights`).

4.  **Environment Variables**
    Create `backend/.env`:
    ```ini
    SUPABASE_URL=https://your-project.supabase.co
    SUPABASE_KEY=your-service-role-secret-key
    ```
    > **Note:** Use the **Service Role Key** (Secret) for the backend to allow write permissions.

### 3. Frontend Setup (React + Tailwind)

1.  **Install Dependencies**
    ```bash
    cd frontend
    npm install
    ```

2.  **Tailwind Configuration**
    Tailwind v4 is configured in `frontend/src/index.css`. No `tailwind.config.js` is needed.

### 4. Scrapers Setup

#### LinkedIn (Apify)
1.  **Setup Env**: `linkedin-integration/.env`
    ```ini
    APIFY_API_TOKEN=your_apify_token
    OPENAI_API_KEY=your_openai_key
    ```
2.  **Configure Leaders**: Edit `linkedin-integration/config/leaders.json`.

#### YouTube
1.  **Setup Env**: `youtube-prototype/.env`
    ```ini
    YOUTUBE_API_KEY=your_google_api_key
    OPENAI_API_KEY=your_openai_key
    ```

---

## 🏃‍♂️ Usage / Running the Project

You need to run the **Backend** and **Frontend** in separate terminals.

### Terminal 1: Backend API
```bash
# Ensure venv is activated
source youtube-prototype/venv/bin/activate

# Run FastAPI Server
# Reload flag enables auto-restart on code changes
uvicorn backend.app.main:app --reload --port 8000
```
*API will be live at: `http://localhost:8000`*
*Docs at: `http://localhost:8000/docs`*

### Terminal 2: Frontend Dashboard
```bash
cd frontend
npm run dev
```
*Dashboard will be live at: `http://localhost:5173`*

### Terminal 3: Data Ingestion (Manual Trigger)
To scrape LinkedIn and upload new data:

1.  **Step 1: Scrape LinkedIn**
    ```bash
    source youtube-prototype/venv/bin/activate
    python linkedin-integration/src/linkedin_worker.py
    # This saves a CSV to linkedin-integration/data/
    ```

2.  **Step 2: Ingest to Database**
    ```bash
    # This reads the latest CSV and uploads to Supabase via API
    python ingest_linkedin.py
    ```

---

## 📂 Project Structure

```
ciso-insights/
├── backend/                 # FastAPI Backend
│   ├── app/                 # App logic (main.py, endpoints)
│   ├── database/            # SQL Schemas
│   └── .env                 # Backend Secrets
├── frontend/                # React Frontend
│   ├── src/                 # Components, Styles (index.css)
│   └── vite.config.js       # Vite Config
├── linkedin-integration/    # LinkedIn Scraper (Apify)
│   ├── config/              # Leaders JSON list
│   ├── src/                 # Scraper logic
│   └── data/                # Scraped CSVs
├── youtube-prototype/       # YouTube Scraper
│   ├── src/                 # Transcript & LLM logic
│   └── venv/                # Shared Python Virtual Environment
├── ingest_linkedin.py       # Script to upload CSV -> API
└── README.md                # This file
```

---

## 🔧 Troubleshooting

*   **Frontend "Connection Refused"**: Ensure Backend is running on port 8000.
*   **Database Permission Error (42501)**: Ensure `backend/.env` uses the **Service Role Key**, not the Anon Key.
*   **Tailwind Not Working**: Ensure you have installed `@tailwindcss/postcss` and your `index.css` has `@import "tailwindcss";`.
