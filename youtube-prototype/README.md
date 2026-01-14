# Content Extraction Prototype (YouTube)

This is the Phase 1 prototype for extracting Cyber Security insights from YouTube transcripts.

## Setup

1.  **Install Dependencies:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    ```

2.  **Configure API Keys:**
    -   Copy `.env.example` (or just create `.env`):
        ```bash
        cp .env .env
        ```
    -   Edit `.env` and add your keys:
        -   `YOUTUBE_API_KEY`: Get from Google Cloud Console.
        -   `OPENAI_API_KEY`: Get from OpenAI Platform.

## Running the App

Run the orchestrator script:

```bash
source venv/bin/activate
python3 -m src.main
```

## Results

Extracted insights will be saved to `data/processed/insights_YYYYMMDD_HHMMSS.csv`.
Logs are printed to the console.
