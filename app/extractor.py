"""Thin wrapper around yt-dlp that returns the same shape the Android app used
(VideoDetails + FormatOption list)."""
from typing import Any

import yt_dlp

BASE_OPTS: dict[str, Any] = {
    "quiet": True,
    "no_warnings": True,
    "skip_download": True,
    "noplaylist": True,
    "socket_timeout": 15,
}


def _fmt_size(f: dict) -> int | None:
    return f.get("filesize") or f.get("filesize_approx")


def _build_formats(info: dict) -> dict[str, list[dict]]:
    video, audio, muxed = [], [], []
    for f in info.get("formats", []):
        url = f.get("url")
        if not url or f.get("protocol", "").startswith(("m3u8", "dash", "mhtml")) and not f.get("vcodec"):
            continue
        vcodec = f.get("vcodec") or "none"
        acodec = f.get("acodec") or "none"
        item = {
            "format_id": f.get("format_id"),
            "ext": f.get("ext"),
            "url": url,
            "filesize": _fmt_size(f),
            "http_headers": f.get("http_headers") or {},
        }
        if vcodec != "none" and acodec != "none":
            item.update(kind="muxed", height=f.get("height"), label=f"{f.get('height')}P")
            muxed.append(item)
        elif vcodec != "none":
            item.update(kind="video_only", height=f.get("height"), vcodec=vcodec,
                        label=f"{f.get('height')}P", fps=f.get("fps"))
            video.append(item)
        elif acodec != "none":
            abr = int(f.get("abr") or 0)
            item.update(kind="audio", abr=abr, acodec=acodec, label=f"{f.get('ext','').upper()} ({abr}K)")
            audio.append(item)
    video.sort(key=lambda x: x.get("height") or 0, reverse=True)
    muxed.sort(key=lambda x: x.get("height") or 0, reverse=True)
    audio.sort(key=lambda x: x.get("abr") or 0, reverse=True)
    return {"muxed": muxed, "video_only": video, "audio": audio}


def _details(info: dict, with_formats: bool) -> dict:
    d = {
        "id": info.get("id"),
        "title": info.get("title"),
        "uploader": info.get("uploader") or info.get("channel"),
        "duration": info.get("duration"),
        "view_count": info.get("view_count"),
        "thumbnail": info.get("thumbnail"),
        "webpage_url": info.get("webpage_url") or info.get("url"),
        "extractor": info.get("extractor_key"),
    }
    if with_formats:
        d["formats"] = _build_formats(info)
    return d


def extract(url: str) -> dict:
    with yt_dlp.YoutubeDL(BASE_OPTS) as ydl:
        info = ydl.extract_info(url, download=False)
    return _details(info, True)


def search(query: str, limit: int = 20) -> list[dict]:
    opts = {**BASE_OPTS, "extract_flat": True}
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(f"ytsearch{limit}:{query}", download=False)
    return [_details(e, False) | {"webpage_url": e.get("url")} for e in info.get("entries", []) if e]


def playlist(url: str, limit: int = 50) -> dict:
    opts = {**BASE_OPTS, "noplaylist": False, "extract_flat": True, "playlistend": limit}
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=False)
    return {
        "id": info.get("id"),
        "title": info.get("title"),
        "entries": [_details(e, False) | {"webpage_url": e.get("url")} for e in info.get("entries", []) if e],
    }
