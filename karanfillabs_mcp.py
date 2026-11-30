#!/usr/bin/env python3
"""Official MCP Server for Karanfil Labs Visual DNA API (https://karanfillabs.com)."""

import mimetypes
import os
from pathlib import Path
from urllib.parse import urlparse

import httpx
from mcp.server.fastmcp import FastMCP

API_BASE = os.environ.get("KARANFIL_API_BASE", "https://api.karanfillabs.com").rstrip("/")
mcp = FastMCP("Karanfil Labs Visual DNA")


def _get_api_key() -> str:
    key = os.environ.get("KARANFIL_API_KEY", "").strip()
    if not key:
        raise ValueError(
            "KARANFIL_API_KEY environment variable is not set. "
            "Create a free account at https://karanfillabs.com/#portal to receive 50 free API test credits "
            "and your kl_live_... key."
        )
    return key


def _format_matches(data: dict, is_text_search: bool = False) -> str:
    matches = data.get("matches") or []
    latency = data.get("latency_ms", "N/A")
    quota_info = data.get("quota") or {}
    rem = quota_info.get("remaining_quota", "N/A")
    plan = quota_info.get("plan", "unknown")

    header = f"Engine Latency: {latency} ms | Plan: {plan} | Remaining Quota: {rem}"
    if not matches:
        return f"{header}\nNo matching scene found above the similarity threshold in the current indexed catalog."

    lines = [header, ""]
    top_conf = float(matches[0].get("confidence") or 0.0)
    if not is_text_search and top_conf < 0.80:
        lines.append(
            "NOTE: Top match confidence is below 80%. "
            "The exact movie or series may not be indexed in the catalog yet (closest visual neighbors shown)."
        )
        lines.append("")

    for idx, m in enumerate(matches, start=1):
        title = m.get("title", "Unknown")
        year = f" ({m['year']})" if m.get("year") else ""
        mtype = m.get("media_type", "movie")
        ep = f" • {m['episode']}" if m.get("episode") else ""
        tmdb = f" | TMDB #{m['tmdb_id']}" if m.get("tmdb_id") else ""
        conf = float(m.get("confidence") or 0.0) * 100.0
        lines.append(f"{idx}. {title}{year} [{mtype}{ep}] — {conf:.1f}%{tmdb}")

    return "\n".join(lines)


@mcp.tool()
def identify_scene_from_image(
    image_source: str,
    top_k: int = 3,
    min_score: float = 0.70,
) -> str:
    """Identify a movie or TV series episode from a local video frame file path or direct image URL.

    Args:
        image_source: Local image path (PNG, JPG, WEBP) or direct http/https image URL.
        top_k: Number of closest scene candidates to return (1 to 10, default 3).
        min_score: Minimum cosine similarity threshold between 0.0 and 1.0 (default 0.70; 0.82+ recommended for strict matching).
    """
    api_key = _get_api_key()
    top_k = max(1, min(10, int(top_k)))
    min_score = max(0.0, min(1.0, float(min_score)))

    src = image_source.strip()
    if src.startswith(("http://", "https://")):
        with httpx.Client(timeout=20.0, follow_redirects=True) as dl:
            img_resp = dl.get(src)
            img_resp.raise_for_status()
            raw_bytes = img_resp.content
            parsed_name = Path(urlparse(src).path).name or "frame.jpg"
            mime = img_resp.headers.get("content-type", "").split(";")[0].strip() or "image/jpeg"
    else:
        file_path = Path(src).expanduser().resolve()
        if not file_path.is_file():
            return f"Error: Image file not found at '{file_path}'."
        raw_bytes = file_path.read_bytes()
        parsed_name = file_path.name
        mime = mimetypes.guess_type(parsed_name)[0] or "image/jpeg"

    if len(raw_bytes) > 12 * 1024 * 1024:
        return "Error: Image exceeds 12 MB size limit. Please resize or compress the frame."

    with httpx.Client(timeout=30.0) as client:
        resp = client.post(
            f"{API_BASE}/v1/identify",
            headers={"X-API-Key": api_key},
            params={"top_k": top_k, "min_score": min_score},
            files={"file": (parsed_name, raw_bytes, mime)},
        )

    if resp.status_code != 200:
        return f"API Error ({resp.status_code}): {resp.text}"

    return _format_matches(resp.json(), is_text_search=False)


@mcp.tool()
def search_scenes_by_text(
    query: str,
    top_k: int = 5,
    min_score: float = 0.22,
) -> str:
    """Search millions of cinema and TV frames using an English natural-language scene description.

    Args:
        query: English scene description (e.g. 'car chase in rainy neon street'). Translate non-English prompts to English before calling.
        top_k: Number of closest matching scenes to return (1 to 10, default 5).
        min_score: Minimum text-to-image similarity threshold (0.0 to 1.0, default 0.22).
    """
    api_key = _get_api_key()
    clean_query = query.strip()
    if not clean_query:
        return "Error: Scene query cannot be empty."

    top_k = max(1, min(10, int(top_k)))
    min_score = max(0.0, min(1.0, float(min_score)))

    with httpx.Client(timeout=30.0) as client:
        resp = client.post(
            f"{API_BASE}/v1/search",
            headers={"X-API-Key": api_key, "Content-Type": "application/json"},
            json={"query": clean_query, "top_k": top_k, "min_score": min_score},
        )

    if resp.status_code != 200:
        return f"API Error ({resp.status_code}): {resp.text}"

    return _format_matches(resp.json(), is_text_search=True)


import json as _json
import re as _re
from typing import Optional as _Optional

_HEX_RE = _re.compile(r"^#?[0-9A-Fa-f]{6}$")


@mcp.tool()
def search_cinematography_palette(
    target_hex: _Optional[str] = None,
    color_tolerance: float = 22.0,
    lighting_style: _Optional[str] = None,
    shot_scale: _Optional[str] = None,
    color_harmony: _Optional[str] = None,
    min_symmetry: _Optional[float] = None,
    min_aspect_ratio: _Optional[float] = None,
    max_aspect_ratio: _Optional[float] = None,
    media_type: _Optional[str] = None,
    tmdb_id: _Optional[int] = None,
    top_k: int = 8,
) -> str:
    """Search B2B cinema & TV reference scenes by HEX color palette, lighting mood, harmony, camera shot scale, symmetry, and aspect ratio.

    Args:
        target_hex: Optional 6-digit HEX color (#RRGGBB, e.g. '#6EB4E1'). Matched perceptually across all 5 scene swatches.
        color_tolerance: Perceptual color distance tolerance from 2.0 to 50.0 (default 22.0).
        lighting_style: Optional lighting mood: 'low_key', 'high_key', 'chiaroscuro', 'silhouette', 'balanced'.
        shot_scale: Optional framing scale: 'extreme_close_up', 'close_up', 'medium_shot', 'wide_shot'.
        color_harmony: Optional harmony: 'teal_orange', 'cyberpunk_neon', 'warm_vintage', 'cool_noir', 'monochrome', 'natural_balanced'.
        min_symmetry: Optional minimum left-right symmetry score (0.0 to 1.0).
        min_aspect_ratio: Optional minimum active aspect ratio (e.g. 2.30).
        max_aspect_ratio: Optional maximum active aspect ratio.
        media_type: Optional filter: 'movie' or 'tv'.
        tmdb_id: Optional TMDB ID to inspect scenes inside one specific title.
        top_k: Maximum reference scenes to return (1 to 50, default 8).
    """
    api_key = _get_api_key()
    payload: dict = {
        "top_k": max(1, min(50, int(top_k))),
        "color_tolerance": max(2.0, min(50.0, float(color_tolerance))),
    }
    if target_hex:
        hx = target_hex.strip()
        if not _HEX_RE.match(hx):
            return "Error: target_hex must be a 6-character HEX color like '#6EB4E1'."
        payload["target_hex"] = hx if hx.startswith("#") else f"#{hx}"
    if lighting_style:
        payload["lighting_style"] = lighting_style.strip().lower()
    if shot_scale:
        payload["shot_scale"] = shot_scale.strip().lower()
    if color_harmony:
        payload["color_harmony"] = color_harmony.strip().lower()
    if min_symmetry is not None:
        payload["min_symmetry"] = max(0.0, min(1.0, float(min_symmetry)))
    if min_aspect_ratio is not None:
        payload["min_aspect_ratio"] = float(min_aspect_ratio)
    if max_aspect_ratio is not None:
        payload["max_aspect_ratio"] = float(max_aspect_ratio)
    if media_type:
        payload["media_type"] = media_type.strip().lower()
    if tmdb_id is not None:
        payload["tmdb_id"] = int(tmdb_id)

    with httpx.Client(timeout=30.0) as client:
        resp = client.post(
            f"{API_BASE}/v1/cinematography/search",
            headers={"X-API-Key": api_key, "Content-Type": "application/json"},
            json=payload,
        )
    if resp.status_code != 200:
        return f"API Error ({resp.status_code}): {resp.text}"

    data = resp.json()
    matches = data.get("matches") or []
    q = data.get("quota") or {}
    hdr = f"Cinematography Latency: {data.get('latency_ms')} ms | Plan: {q.get('plan')} | Remaining Quota: {q.get('remaining_quota')}"
    if not matches:
        return f"{hdr}\nNo scenes matched these filters. Try increasing color_tolerance or removing a filter."

    lines = [hdr, ""]
    for idx, m in enumerate(matches, start=1):
        yr = f" ({m['year']})" if m.get("year") else ""
        ep = f" • {m['episode']}" if m.get("episode") else ""
        tmdb = f" | TMDB #{m['tmdb_id']}" if m.get("tmdb_id") else ""
        dist = f" | Dist: {m['color_distance']}" if "color_distance" in m else ""
        sw = ", ".join(f"{s.get('hex')} ({float(s.get('ratio') or 0)*100:.0f}%)" for s in (m.get("palette") or []))
        lines.append(f"{idx}. {m.get('title')}{yr} [{m.get('media_type', 'movie')}{ep}] @ {m.get('timecode')} ({m.get('frame_sec')}s){tmdb}{dist}")
        lines.append(f"   Palette: {sw}")
        lines.append(f"   Light={m.get('lighting_style')} | Scale={m.get('shot_scale')} | Harmony={m.get('color_harmony')} | Aspect={m.get('aspect_ratio')}:1 | Sym={m.get('symmetry_score')}")
    return "\n".join(lines)


@mcp.tool()
def search_dialogue_timestamp(
    query: str,
    lang: _Optional[str] = None,
    media_type: _Optional[str] = None,
    tmdb_id: _Optional[int] = None,
    top_k: int = 5,
    min_score: float = 0.72,
) -> str:
    """Find the exact movie/series episode and HH:MM:SS scene timestamp from a remembered quote or dialogue topic across 24 languages.

    Args:
        query: Remembered quote or conversational topic in Turkish, English, or any of 24 languages (do NOT enter a movie title).
        lang: Optional ISO-639-1 subtitle language filter (e.g. 'tr', 'en', 'fr', 'ja'). Leave None for automatic 24-language search.
        media_type: Optional filter: 'movie' or 'tv'.
        tmdb_id: Optional TMDB ID to search inside one specific title.
        top_k: Number of matches to return (1 to 20, default 5).
        min_score: Minimum semantic similarity score (0.50 to 0.99, default 0.72).
    """
    api_key = _get_api_key()
    clean_q = query.strip()
    if len(clean_q) < 2:
        return "Error: Dialogue query must be at least 2 characters."

    payload: dict = {
        "query": clean_q,
        "top_k": max(1, min(20, int(top_k))),
        "min_score": max(0.50, min(0.99, float(min_score))),
    }
    if lang:
        payload["lang"] = lang.strip().lower()[:3]
    if media_type:
        payload["media_type"] = media_type.strip().lower()
    if tmdb_id is not None:
        payload["tmdb_id"] = int(tmdb_id)

    with httpx.Client(timeout=30.0) as client:
        resp = client.post(
            f"{API_BASE}/v1/dialogue/search",
            headers={"X-API-Key": api_key, "Content-Type": "application/json"},
            json=payload,
        )
    if resp.status_code != 200:
        return f"API Error ({resp.status_code}): {resp.text}"

    data = resp.json()
    matches = data.get("matches") or []
    q = data.get("quota") or {}
    hdr = f"Dialogue DNA Latency: {data.get('latency_ms')} ms | Plan: {q.get('plan')} | Remaining Quota: {q.get('remaining_quota')}"
    if not matches:
        return f"{hdr}\nNo dialogue match above threshold (archive harvesting continues 24/7)."

    lines = [hdr, ""]
    for idx, m in enumerate(matches, start=1):
        yr = f" ({m['year']})" if m.get("year") else ""
        ep = f" • {m['episode']}" if m.get("episode") else ""
        tmdb = f" | TMDB #{m['tmdb_id']}" if m.get("tmdb_id") else ""
        mlang = str(m.get("matched_lang") or "auto").upper()
        conf = float(m.get("confidence") or 0.0) * 100.0
        lines.append(f"{idx}. {m.get('title')}{yr} [{m.get('media_type', 'movie')}{ep}] @ {m.get('timecode')} ({m.get('start_sec')}s-{m.get('end_sec')}s) — {conf:.1f}% | Lang: {mlang}{tmdb}")
    return "\n".join(lines)


@mcp.tool()
def check_visual_dna_status() -> str:
    """Check Karanfil Labs API health plus live Visual DNA, Cinematography Color DNA, and 24-Language Dialogue DNA statistics (no API key required)."""
    out = {}
    with httpx.Client(timeout=15.0) as client:
        rh = client.get(f"{API_BASE}/health")
        out["visual_dna_health"] = rh.json() if rh.status_code == 200 else f"HTTP {rh.status_code}"
        rb = client.get(f"{API_BASE}/v1/cinematography/stats")
        if rb.status_code == 200:
            out["cinematography_and_dialogue_stats"] = rb.json()
    return _json.dumps(out, indent=2, ensure_ascii=False)


@mcp.tool()
def match_similar_shot_from_image(
    image_source: str,
    target_hex: str = "",
    color_tolerance: float = 26.0,
    color_harmony: str = "",
    lighting_style: str = "",
    shot_scale: str = "",
    media_type: str = "",
    top_k: int = 5,
) -> str:
    """Find visually and colorimetrically matching cinema reference shots from a local storyboard/reference image or URL.

    Combines 768-d CLIP visual composition matching (95M+ vectors) with 5-color perceptual CIELAB palette,
    lighting style, and camera framing scale matching (POST /v1/cinematography/similar-shot).

    Args:
        image_source: Local image file path (PNG, JPG, WEBP) or direct http/https image URL.
        target_hex: Optional explicit HEX override (#RRGGBB). Leave empty to auto-extract palette from uploaded image.
        color_tolerance: Perceptual color distance tolerance when target_hex is provided (default 26.0).
        color_harmony: Optional filter: teal_orange, cyberpunk_neon, warm_vintage, cool_noir, monochrome, natural_balanced.
        lighting_style: Optional filter: low_key, high_key, chiaroscuro, silhouette, balanced.
        shot_scale: Optional filter: extreme_close_up, close_up, medium_shot, wide_shot.
        media_type: Optional filter: 'movie' or 'tv'.
        top_k: Number of matching cinema reference shots to return (1 to 30, default 5).
    """
    api_key = _get_api_key()
    top_k = max(1, min(30, int(top_k)))

    src = image_source.strip()
    if src.startswith(("http://", "https://")):
        with httpx.Client(timeout=25.0, follow_redirects=True) as dl:
            img_resp = dl.get(src)
            img_resp.raise_for_status()
            raw_bytes = img_resp.content
            parsed_name = Path(urlparse(src).path).name or "reference.jpg"
            mime = img_resp.headers.get("content-type", "").split(";")[0].strip() or "image/jpeg"
    else:
        file_path = Path(src).expanduser().resolve()
        if not file_path.is_file():
            return f"Error: Reference image not found at '{file_path}'."
        raw_bytes = file_path.read_bytes()
        parsed_name = file_path.name
        mime = mimetypes.guess_type(parsed_name)[0] or "image/jpeg"

    params = {"top_k": top_k, "color_tolerance": float(color_tolerance)}
    if target_hex.strip():
        params["target_hex"] = target_hex.strip()
    if color_harmony.strip():
        params["color_harmony"] = color_harmony.strip()
    if lighting_style.strip():
        params["lighting_style"] = lighting_style.strip()
    if shot_scale.strip():
        params["shot_scale"] = shot_scale.strip()
    if media_type.strip():
        params["media_type"] = media_type.strip()

    with httpx.Client(timeout=40.0) as client:
        resp = client.post(
            f"{API_BASE}/v1/cinematography/similar-shot",
            headers={"X-API-Key": api_key},
            params=params,
            files={"file": (parsed_name, raw_bytes, mime)},
        )
    if resp.status_code >= 400:
        return f"API Error ({resp.status_code}): {resp.text}"

    data = resp.json()
    ref_dna = data.get("reference_frame_dna") or {}
    quota = data.get("quota") or {}
    matches = data.get("matches") or []
    ref_pal = ", ".join(
        f"{p['hex']} ({int(round(p.get('weight', 0)*100))}%)"
        for p in (ref_dna.get("extracted_palette") or [])[:4]
    )

    lines = [
        f"Engine Latency: {data.get('latency_ms')} ms | Plan: {quota.get('plan')} | Remaining Quota: {quota.get('remaining_quota')}",
        f"Reference Frame DNA: {ref_dna.get('resolution')} | Lighting: {ref_dna.get('inferred_lighting')} | Palette: {ref_pal}",
        "",
    ]
    if not matches:
        lines.append("No matching reference shots found for the given filters.")
        return "\n".join(lines)

    for idx, m in enumerate(matches, 1):
        cin = m.get("cinematography") or {}
        pal_str = " ".join(p.get("hex", "") for p in (cin.get("palette") or [])[:4])
        ep = f" • {m['episode']}" if m.get("episode") else ""
        yr = f" ({m['year']})" if m.get("year") else ""
        lines.append(
            f"{idx}. {m.get('title')}{yr}{ep} @ {m.get('timecode')} | Score: {float(m.get('confidence') or 0)*100:.1f}% "
            f"| Shot: {cin.get('shot_scale')} | Light: {cin.get('lighting_style')} | Harmony: {cin.get('color_harmony')} "
            f"| Palette: {pal_str} | TMDB #{m.get('tmdb_id')} (scene_id={m.get('scene_id')})"
        )
    return "\n".join(lines)


@mcp.tool()
def analyze_dialogue_phrase_context(
    query: str,
    source_lang: str = "",
    target_langs: str = "en,tr,es,de,fr,ja",
    media_type: str = "",
    tmdb_id: int = 0,
    context_window_sec: float = 30.0,
    include_visual_dna: bool = True,
    top_k: int = 5,
) -> str:
    """Search 24-language dialogue with surrounding speech cadence, clip cut window, aligned parallel tracks, and shot DNA.

    Ideal for language-learning apps, multi-language subtitle alignment, and contextual video clip extraction
    (POST /v1/dialogue/phrase-context).

    Args:
        query: Phrase, idiom, or remembered dialogue line in any of 24 languages.
        source_lang: Optional ISO-639-1 primary search language (e.g. 'en', 'tr', 'ja'). Empty searches all 24 languages.
        target_langs: Comma-separated ISO-639-1 language codes to time-align at the matched scene (e.g. 'en,tr,es,ja').
        media_type: Optional filter: 'movie' or 'tv'.
        tmdb_id: Optional TMDB ID (>0) to search inside a specific movie or series.
        context_window_sec: Surrounding seconds (+/-) to inspect for dialogue cadence (5 to 90, default 30).
        include_visual_dna: Include synchronized camera shot scale, lighting, and HEX palette (default True).
        top_k: Number of contextual matches to return (1 to 15, default 5).
    """
    api_key = _get_api_key()
    payload = {
        "query": query.strip(),
        "context_window_sec": max(5.0, min(90.0, float(context_window_sec))),
        "include_visual_dna": bool(include_visual_dna),
        "top_k": max(1, min(15, int(top_k))),
    }
    if source_lang.strip():
        payload["source_lang"] = source_lang.strip().lower()
    if target_langs.strip():
        t_list = [x.strip().lower() for x in target_langs.split(",") if x.strip()]
        if t_list:
            payload["target_langs"] = t_list
    if media_type.strip():
        payload["media_type"] = media_type.strip().lower()
    if int(tmdb_id) > 0:
        payload["tmdb_id"] = int(tmdb_id)

    with httpx.Client(timeout=35.0) as client:
        resp = client.post(
            f"{API_BASE}/v1/dialogue/phrase-context",
            headers={"X-API-Key": api_key},
            json=payload,
        )
    if resp.status_code >= 400:
        return f"API Error ({resp.status_code}): {resp.text}"

    data = resp.json()
    quota = data.get("quota") or {}
    matches = data.get("matches") or []
    lines = [
        f"Engine Latency: {data.get('latency_ms')} ms | Plan: {quota.get('plan')} | Remaining Quota: {quota.get('remaining_quota')}",
        "",
    ]
    if not matches:
        lines.append("No contextual dialogue matches found above the similarity threshold.")
        return "\n".join(lines)

    for idx, m in enumerate(matches, 1):
        cad = m.get("dialogue_cadence") or {}
        cw = cad.get("recommended_clip_window") or {}
        vdna = m.get("visual_dna") or {}
        ep = f" • {m['episode']}" if m.get("episode") else ""
        yr = f" ({m['year']})" if m.get("year") else ""
        par_str = ", ".join(f"{t['lang'].upper()}@{t['timecode']}" for t in (m.get("parallel_24lang_tracks") or [])) or "None in target window"
        langs_all = ",".join(m.get("available_scene_langs") or [])
        vis_str = f"Shot={vdna.get('shot_scale')}, Light={vdna.get('lighting_style')}" if vdna else "N/A"
        lines.append(
            f"{idx}. {m.get('title')}{yr}{ep} [{m.get('matched_lang', '').upper()} @ {m.get('timecode')}] "
            f"— {float(m.get('confidence') or 0)*100:.1f}% | TMDB #{m.get('tmdb_id')}\n"
            f"   Recommended Clip Window: {cw.get('start_timecode')} -> {cw.get('end_timecode')} ({cw.get('duration_sec')}s) "
            f"| Pace: {cad.get('scene_lines_per_min')} lines/min\n"
            f"   Parallel Tracks: {par_str} | All Scene Langs: [{langs_all}] | Visual DNA: {vis_str}"
        )
    return "\n".join(lines)


@mcp.tool()
def export_nle_editing_timeline(
    export_format: str = "fcpxml",
    fps: str = "24",
    sequence_title: str = "Karanfil Studio Assembly",
    dialogue_query: str = "",
    lang: str = "",
    target_hex: str = "",
    color_harmony: str = "",
    lighting_style: str = "",
    shot_scale: str = "",
    media_type: str = "",
    tmdb_id: int = 0,
    scene_ids_csv: str = "",
    pad_before_sec: float = 2.0,
    pad_after_sec: float = 2.5,
    top_k: int = 5,
    save_to_path: str = "",
) -> str:
    """Generate ready-to-import NLE editing timelines (Final Cut / DaVinci FCPXML 1.10, Premiere CMX3600 EDL, SRT, JSON).

    Assembles B-roll or dialogue cut-lists with exact SMPTE timecodes and FFmpeg trim arguments
    (POST /v1/cinematography/export-nle). Optionally writes the timeline file directly to save_to_path.

    Args:
        export_format: 'fcpxml' (Final Cut Pro / DaVinci Resolve), 'edl' (Premiere / Avid), 'srt', or 'json'.
        fps: Frame rate: '23.976', '24', '25', '29.97', or '30'.
        sequence_title: Timeline sequence title embedded in the exported project.
        dialogue_query: Optional 24-language quote/topic to cut scenes by dialogue.
        lang: Optional ISO-639-1 language filter when dialogue_query is used.
        target_hex: Optional HEX color filter (#RRGGBB).
        color_harmony: Optional harmony filter (teal_orange, cyberpunk_neon, warm_vintage, cool_noir, monochrome, natural_balanced).
        lighting_style: Optional lighting filter (low_key, high_key, chiaroscuro, silhouette, balanced).
        shot_scale: Optional framing scale (extreme_close_up, close_up, medium_shot, wide_shot).
        media_type: Optional 'movie' or 'tv'.
        tmdb_id: Optional TMDB ID (>0) to build cuts from a single title.
        scene_ids_csv: Optional comma-separated scene_id integers from prior Cinematography searches.
        pad_before_sec: Pre-roll seconds added before matched moment (default 2.0).
        pad_after_sec: Post-roll seconds added after matched moment (default 2.5).
        top_k: Maximum cuts to assemble (1 to 30, default 5).
        save_to_path: Optional local file path (e.g. '~/Desktop/broll.fcpxml') to save the exported timeline directly.
    """
    api_key = _get_api_key()
    payload = {
        "export_format": export_format.strip().lower(),
        "fps": str(fps).strip(),
        "sequence_title": sequence_title.strip() or "Karanfil Studio Assembly",
        "pad_before_sec": float(pad_before_sec),
        "pad_after_sec": float(pad_after_sec),
        "top_k": max(1, min(30, int(top_k))),
    }
    if scene_ids_csv.strip():
        payload["scene_ids"] = [int(x.strip()) for x in scene_ids_csv.split(",") if x.strip().isdigit()]
    if dialogue_query.strip():
        payload["dialogue_query"] = dialogue_query.strip()
    if lang.strip():
        payload["lang"] = lang.strip().lower()
    if target_hex.strip():
        payload["target_hex"] = target_hex.strip()
    if color_harmony.strip():
        payload["color_harmony"] = color_harmony.strip()
    if lighting_style.strip():
        payload["lighting_style"] = lighting_style.strip()
    if shot_scale.strip():
        payload["shot_scale"] = shot_scale.strip()
    if media_type.strip():
        payload["media_type"] = media_type.strip().lower()
    if int(tmdb_id) > 0:
        payload["tmdb_id"] = int(tmdb_id)

    with httpx.Client(timeout=35.0) as client:
        resp = client.post(
            f"{API_BASE}/v1/cinematography/export-nle",
            headers={"X-API-Key": api_key},
            json=payload,
        )
    if resp.status_code >= 400:
        return f"API Error ({resp.status_code}): {resp.text}"

    data = resp.json()
    quota = data.get("quota") or {}
    cuts = data.get("cuts") or []
    doc_txt = data.get("exported_document") or json.dumps(cuts, indent=2)
    saved_note = ""
    if save_to_path.strip():
        out_p = Path(save_to_path.strip()).expanduser().resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(doc_txt, encoding="utf-8")
        saved_note = f"\nSaved Timeline File: {out_p}"

    lines = [
        f"Engine Latency: {data.get('latency_ms')} ms | Format: {data.get('export_format', '').upper()} @ {data.get('fps')} fps "
        f"| Cuts: {data.get('total_cuts')} ({data.get('total_timeline_duration_sec')}s) | Remaining Quota: {quota.get('remaining_quota')}"
        + saved_note,
        "",
    ]
    for c in cuts:
        yr = f" ({c['year']})" if c.get("year") else ""
        lines.append(
            f"Cut #{c['cut_index']}: {c['title']}{yr} | SMPTE {c['in_smpte']} -> {c['out_smpte']} "
            f"| FFmpeg: {c['ffmpeg_trim_args']} | Shot: {c.get('shot_scale')} | HEX: {c.get('primary_hex')}"
        )
    if not save_to_path.strip():
        lines.append("")
        lines.append(f"--- {data.get('filename')} ---")
        lines.append(doc_txt[:4000])
    return "\n".join(lines)


@mcp.tool()
def get_film_color_barcode_timeline(
    tmdb_id: int,
    media_type: str = "movie",
    season: int = 0,
    episode: int = 0,
    buckets: int = 40,
    include_dialogue_density: bool = True,
) -> str:
    """Retrieve a movie or TV episode's chronological MovieBarcode HEX palette, visual rhythm curve, and symmetry peaks.

    Analyzes all indexed frames of a title from start to end (GET /v1/cinematography/timeline/{tmdb_id}).

    Args:
        tmdb_id: TMDB ID of the movie or TV series (e.g. 18 for The Fifth Element, 150540 for Inside Out).
        media_type: 'movie' or 'tv' (default 'movie').
        season: Season number for TV episodes (0 for movies).
        episode: Episode number for TV episodes (0 for movies).
        buckets: Number of chronological time slices for barcode and pacing curve (5 to 200, default 40).
        include_dialogue_density: Include dialogue line pacing and available subtitle languages (default True).
    """
    api_key = _get_api_key()
    params = {
        "media_type": media_type.strip().lower() or "movie",
        "season": max(0, int(season)),
        "episode": max(0, int(episode)),
        "buckets": max(5, min(200, int(buckets))),
        "include_dialogue_density": str(bool(include_dialogue_density)).lower(),
    }
    with httpx.Client(timeout=30.0) as client:
        resp = client.get(
            f"{API_BASE}/v1/cinematography/timeline/{int(tmdb_id)}",
            headers={"X-API-Key": api_key},
            params=params,
        )
    if resp.status_code >= 400:
        return f"API Error ({resp.status_code}): {resp.text}"

    data = resp.json()
    prod = data.get("production") or {}
    sig = data.get("signature_dna") or {}
    peaks = sig.get("peak_moments") or {}
    sym = peaks.get("most_symmetrical_shot") or {}
    dark = peaks.get("darkest_frame") or {}
    bright = peaks.get("brightest_frame") or {}
    quota = data.get("quota") or {}

    harms = ", ".join(f"{h['harmony']} ({float(h['share'])*100:.1f}%)" for h in (sig.get("dominant_harmonies") or [])[:4])
    scales = ", ".join(f"{k}: {float(v)*100:.1f}%" for k, v in (sig.get("shot_scale_distribution") or {}).items())
    barcode_str = " ".join((data.get("color_barcode") or [])[:40])

    return "\n".join([
        f"Title: {prod.get('title')} ({prod.get('year')}) [TMDB #{prod.get('tmdb_id')} | {prod.get('media_type')}]",
        f"Analyzed Frames: {prod.get('indexed_frames_count')} | Span: {prod.get('indexed_span_timecode')} | Speed: {data.get('latency_ms')} ms | Remaining Quota: {quota.get('remaining_quota')}",
        f"Available Subtitle Languages: {prod.get('available_dialogue_langs')}",
        f"Dominant Harmonies: {harms}",
        f"Shot Scale Ratios: {scales}",
        f"Peak Symmetry Shot: {sym.get('timecode')} (score={sym.get('symmetry_score')}, {sym.get('shot_scale')}, {sym.get('primary_hex')})",
        f"Darkest / Brightest: {dark.get('timecode')} ({dark.get('primary_hex')}) / {bright.get('timecode')} ({bright.get('primary_hex')})",
        f"Chronological MovieBarcode ({data.get('buckets_count')} slices): {barcode_str}",
    ])


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
