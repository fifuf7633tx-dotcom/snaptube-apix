import os
from pathlib import Path
from urllib.parse import quote

import httpx
from fastapi import Depends, FastAPI, Header, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from . import extractor
from .security import UnsafeUrl, validate_public_url

API_KEY = os.getenv("API_KEY", "")  # empty = open API
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "*").split(",")
STATIC = Path(__file__).parent / "static"

app = FastAPI(title="SnapTube API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=ALLOWED_ORIGINS,
                   allow_methods=["GET"], allow_headers=["*"])


def auth(x_api_key: str | None = Header(default=None), key: str | None = Query(default=None)):
    if API_KEY and (x_api_key or key) != API_KEY:
        raise HTTPException(401, "invalid or missing API key")


def safe(url: str) -> str:
    try:
        return validate_public_url(url)
    except UnsafeUrl as e:
        raise HTTPException(400, str(e))


def run(fn, *a):
    try:
        return fn(*a)
    except HTTPException:
        raise
    except Exception as e:  # yt-dlp raises DownloadError etc.
        raise HTTPException(422, f"extraction failed: {str(e)[:300]}")


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/api/extract", dependencies=[Depends(auth)])
def api_extract(url: str):
    """Video details + all formats (muxed / video_only / audio) with direct links."""
    return run(extractor.extract, safe(url))


@app.get("/api/search", dependencies=[Depends(auth)])
def api_search(q: str = Query(min_length=1, max_length=200), limit: int = Query(20, ge=1, le=50)):
    return {"results": run(extractor.search, q, limit)}


@app.get("/api/playlist", dependencies=[Depends(auth)])
def api_playlist(url: str, limit: int = Query(50, ge=1, le=200)):
    return run(extractor.playlist, safe(url), limit)


@app.get("/api/download", dependencies=[Depends(auth)])
async def api_download(request: Request, url: str, filename: str = "download"):
    """Streams a media URL (from /api/extract) through the server.
    Forwards the Range header so players/download managers can resume."""
    target = safe(url)
    headers = {"User-Agent": "Mozilla/5.0"}
    if "range" in request.headers:
        headers["Range"] = request.headers["range"]
    client = httpx.AsyncClient(timeout=30, follow_redirects=False)
    upstream = await client.send(client.build_request("GET", target, headers=headers), stream=True)
    if upstream.is_redirect:  # re-validate each hop manually (SSRF-safe)
        loc = safe(upstream.headers.get("location", ""))
        await upstream.aclose()
        upstream = await client.send(client.build_request("GET", loc, headers=headers), stream=True)
    out = {"Content-Disposition": f"attachment; filename*=UTF-8''{quote(filename)}"}
    for h in ("content-type", "content-length", "content-range", "accept-ranges"):
        if h in upstream.headers:
            out[h] = upstream.headers[h]

    async def body():
        try:
            async for chunk in upstream.aiter_bytes(64 * 1024):
                yield chunk
        finally:
            await upstream.aclose()
            await client.aclose()

    return StreamingResponse(body(), status_code=upstream.status_code, headers=out)


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(STATIC / "index.html")


app.mount("/static", StaticFiles(directory=STATIC), name="static")
