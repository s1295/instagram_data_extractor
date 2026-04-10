# Instagram Profile Data Extractor and Analyzer

FastAPI backend for human-like Instagram profile scraping and AI-powered business insight extraction.

# uniqueness 
by using behavior analysis we can by pass all the challenges from meta services cause it's like human interaction only so it doesn't take it as bots

## Setup

1. Activate venv:
   - PowerShell: `C:\Users\sabar\origin_final\turfcourt\Scripts\Activate.ps1`
2. Install dependencies:
   - `pip install -r requirements.txt`
3. Install Playwright browser:
   - `playwright install chromium`
4. Configure env:
   - Copy `.env.example` to `.env`
   - Set `OPENAI_API_KEY`

## Run

```bash
uvicorn app.main:app --reload
```

## API

### POST `/analyze`

Request body:

```json
{
  "instagram_url": "https://www.instagram.com/username/"
}
```

Response body:

- `profile`: extract Instagram profile + post data
- `analysis`: structured AI-generated analysis from JSON file, which is from URL

## Notes

- Uses headful Playwright browsing with human-like interaction to reduce bot signals.
- Includes cookie/session reuse via `cookies/instagram_cookies.json`.
- Does not use CAPTCHA bypass services.
