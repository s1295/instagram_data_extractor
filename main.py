import logging
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel

from app.services.ai_service import AIService
from app.services.preprocessing import preprocess_profile_data
from app.services.report_service import build_overall_analysis
from app.services.scraper_service import InstagramScraperService, PrivateAccountError, ScrapingError
from app.utils.extract_username import extract_username

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)
logger = logging.getLogger("instagram-analyzer")

app = FastAPI(title="Instagram Profile Analyzer", version="1.0.0")


class AnalyzeRequest(BaseModel):
    instagram_url: str


class AnalyzeResponse(BaseModel):
    profile: Dict[str, Any]
    raw_data: Dict[str, Any]
    analysis: Dict[str, Any]
    overall_analysis: Dict[str, Any]
    output_file: str


@app.post("/analyze", response_model=AnalyzeResponse)
async def analyze_instagram_profile(payload: AnalyzeRequest) -> Dict[str, Any]:
    try:
        username = extract_username(payload.instagram_url)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    scraper = InstagramScraperService()
    try:
        scraped = await scraper.scrape_profile(payload.instagram_url, username=username)
    except PrivateAccountError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ScrapingError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    profile = scraped["profile"]
    posts = scraped["posts"]
    raw_data = scraped["raw_data"]

    combined_text, heuristics = preprocess_profile_data(profile, posts)
    ai_service = AIService()
    analysis = await ai_service.analyze(combined_text=combined_text, heuristics=heuristics)
    overall_analysis = build_overall_analysis({"profile": profile, "raw_data": raw_data, "analysis": analysis})

    result = {"profile": profile, "raw_data": raw_data, "analysis": analysis, "overall_analysis": overall_analysis}
    outputs_dir = Path("outputs")
    outputs_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    out_path = outputs_dir / f"{username}_{ts}.json"
    out_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    return {
        "profile": profile,
        "raw_data": raw_data,
        "analysis": analysis,
        "overall_analysis": overall_analysis,
        "output_file": str(out_path),
    }


class AnalyzeFromFileRequest(BaseModel):
    json_file_path: str


def _load_and_enrich_json_file(file_path: Path) -> Dict[str, Any]:
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="JSON file not found.")

    try:
        data = json.loads(file_path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Invalid JSON file: {exc}") from exc

    overall_analysis = build_overall_analysis(data)
    data["overall_analysis"] = overall_analysis
    file_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"overall_analysis": overall_analysis, "updated_file": str(file_path)}


@app.post("/analyze-from-file")
async def analyze_from_file(payload: AnalyzeFromFileRequest) -> Dict[str, Any]:
    return _load_and_enrich_json_file(Path(payload.json_file_path))


@app.get("/analyze-from-file")
async def analyze_from_file_get(
    path: str | None = Query(
        default=None,
        description="Absolute path to the saved JSON file (URL-encoded), e.g. C:/Users/you/origin_final/outputs/foo.json",
    ),
    file: str | None = Query(
        default=None,
        description="Filename only, resolved under ./outputs (safer for browser usage), e.g. instagram_20260410T032341Z.json",
    ),
) -> Dict[str, Any]:
    if not path and not file:
        raise HTTPException(
            status_code=400,
            detail=(
                "Provide ?file=your.json (recommended) or ?path=C:/full/path/your.json. "
                "Browsers use GET by default; POST /analyze-from-file is also available in /docs."
            ),
        )

    if file:
        file_path = Path("outputs") / file
    else:
        file_path = Path(path or "")

    return _load_and_enrich_json_file(file_path)


@app.get("/")
async def root() -> Dict[str, str]:
    return {"message": "Open /docs for Swagger UI.", "docs": "/docs", "health": "/health"}


@app.get("/health")
async def health() -> Dict[str, str]:
    return {"status": "ok"}

