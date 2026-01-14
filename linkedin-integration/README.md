# LinkedIn Integration (Apify)

This module handles scraping LinkedIn posts using Apify.

## Setup
1.  **Dependencies:**
    ```bash
    pip install apify-client pandas python-dotenv
    ```
2.  **API Keys:**
    -   Edit `.env` inside `linkedin-integration/`.
    -   Add `APIFY_API_TOKEN` (Get from [console.apify.com](https://console.apify.com)).

## Usage
Run the scraper:
```bash
python3 src/linkedin_worker.py
```

## Configuration
-   Edit `config/leaders.json` to add/remove profiles.
