#!/usr/bin/env python3
"""Official MCP Server v2.0.0 for Karanfil Labs 11-Pillar, 78-Endpoint & Autonomous Agent Swarm Platform (https://karanfillabs.com)."""

import mimetypes
import os
from typing import Any, List, Optional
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

# ============================================================================
# KARANFIL LABS v0.5.0 — CREATIVE STUDIO, E&O COMPLIANCE & PHASE-2 TELEMETRY
# ============================================================================

def _load_image_bytes_for_mcp(image_source: str) -> tuple[bytes, str, str]:
    src = (image_source or "").strip()
    parsed = urlparse(src)
    if parsed.scheme in ("http", "https"):
        with httpx.Client(timeout=25.0, follow_redirects=True) as client:
            r = client.get(src)
            r.raise_for_status()
            fname = os.path.basename(parsed.path) or "frame.jpg"
            ctype = r.headers.get("content-type") or mimetypes.guess_type(fname)[0] or "image/jpeg"
            return r.content, fname, ctype
    p = Path(src).expanduser()
    if not p.is_file():
        raise FileNotFoundError(f"Image file not found: {src}")
    ctype = mimetypes.guess_type(p.name)[0] or "image/jpeg"
    return p.read_bytes(), p.name, ctype


@mcp.tool()
def generate_3d_cube_lut(
    tmdb_id: int = 0,
    scene_id: int = 0,
    color_harmony: str = "teal_orange",
    lut_size: int = 17,
    intensity: float = 0.85,
    save_to_path: str = "",
) -> str:
    """Synthesize a DaVinci Resolve / Premiere Pro / Unreal Engine .cube 3D LUT & ASC-CDL color recipe from any movie TMDB ID, scene_id, or color harmony.

    Args:
        tmdb_id: Optional TMDB ID of an indexed film/series (e.g. 18 for The Fifth Element). Pass 0 to use scene_id or color_harmony.
        scene_id: Optional specific scene_id from cinematography search.
        color_harmony: Fallback harmony when tmdb_id/scene_id are 0 (teal_orange, cyberpunk_neon, cool_noir, warm_vintage).
        lut_size: Lattice cube resolution (17 for standard NLEs, 33 for studio master precision).
        intensity: Look blend strength from 0.1 to 1.0 (default 0.85).
        save_to_path: Optional local file path to save the generated .cube file directly on disk.
    """
    api_key = _get_api_key()
    payload: dict = {"lut_size": int(lut_size), "intensity": float(intensity)}
    if int(scene_id) > 0:
        payload["scene_id"] = int(scene_id)
    elif int(tmdb_id) > 0:
        payload["tmdb_id"] = int(tmdb_id)
    else:
        payload["color_harmony"] = color_harmony

    with httpx.Client(timeout=35.0) as client:
        resp = client.post(f"{API_BASE}/v1/cinematography/generate-lut", headers={"X-API-Key": api_key}, json=payload)
    if resp.status_code >= 400:
        return f"API Error ({resp.status_code}): {resp.text}"
    d = resp.json()
    cube_txt = d.get("lut_cube_document") or ""
    gr = d.get("grading_recipe") or {}
    saved_note = ""
    if save_to_path.strip() and cube_txt:
        out_p = Path(save_to_path.strip()).expanduser()
        out_p.write_text(cube_txt, encoding="utf-8")
        saved_note = f"\nSaved .cube file to: {out_p}"
    return (
        f"Generated 3D LUT: {d.get('filename')} ({d.get('lattice_points')} lattice points | {d.get('latency_ms')} ms)\n"
        f"Shadow / Midtone / Highlight Anchors: {gr.get('shadow_anchor_hex')} -> {gr.get('midtone_anchor_hex')} -> {gr.get('highlight_anchor_hex')}\n"
        f"ASC-CDL Wheels: {gr.get('asc_cdl')}{saved_note}\n\n"
        f"--- .cube Header Preview ---\n" + "\n".join(cube_txt.splitlines()[:18])
    )


@mcp.tool()
def extract_director_style_fingerprint(
    tmdb_id: int,
    media_type: str = "movie",
    target_ai_model: str = "runway",
) -> str:
    """Extract a film's Average Shot Length (ASL editing pace), framing distribution, 3-act color arc & camera-locked AI video prompt.

    Args:
        tmdb_id: TMDB ID of the movie or TV series (e.g. 18).
        media_type: 'movie' or 'tv'.
        target_ai_model: Target AI generator ('runway', 'sora', 'veo', 'kling', or 'midjourney').
    """
    api_key = _get_api_key()
    with httpx.Client(timeout=30.0) as client:
        resp = client.get(
            f"{API_BASE}/v1/cinematography/style-fingerprint/{int(tmdb_id)}",
            headers={"X-API-Key": api_key},
            params={"media_type": media_type, "target_ai_model": target_ai_model},
        )
    if resp.status_code >= 400:
        return f"API Error ({resp.status_code}): {resp.text}"
    d = resp.json()
    pr = d.get("production") or {}
    ed = d.get("editing_and_rhythm_dna") or {}
    sig = d.get("camera_and_color_signature") or {}
    ai = d.get("ai_cinematography_prompts") or {}
    sym_val = sig.get("mean_symmetry_score", ed.get("mean_symmetry"))
    pal_val = sig.get("signature_palette_hex", d.get("signature_palette_hex"))
    src_mode = d.get("analysis_source") or ("frame_indexed_dna" if pal_val else "catalog_fallback_default")
    return (
        f"Title: {pr.get('title')} ({pr.get('year')}) | Format: {pr.get('format_standard')} | Source: {src_mode}\n"
        f"Editing ASL: {ed.get('estimated_asl_sec')}s ({ed.get('pacing_classification')}) | Symmetry: {sym_val}\n"
        f"Signature Palette: {pal_val}\n"
        f"Master AI Prompt ({target_ai_model}):\n{ai.get('model_ready_prompt')}"
    )


@mcp.tool()
def audit_dubbing_lip_sync_fit(
    source_line: str,
    source_lang: str = "en",
    target_lang: str = "tr",
    draft_translation: str = "",
    slot_duration_sec: float = 0.0,
) -> str:
    """Audit 24-language dubbing translation timing (lip-sync isochrony, syllable ratio & CPS speaking speed) against real cinema precedents.

    Args:
        source_line: Original spoken dialogue line.
        source_lang: ISO language code of source_line (e.g. 'en').
        target_lang: Target dubbing ISO language code across 24 languages (e.g. 'tr', 'de', 'es', 'ja').
        draft_translation: Candidate dubbing line to audit for mouth-closure fit.
        slot_duration_sec: Optional exact speaking window in seconds (0 = auto-infer).
    """
    api_key = _get_api_key()
    payload: dict = {
        "source_line": source_line,
        "source_lang": source_lang,
        "target_lang": target_lang,
        "top_k_examples": 5,
    }
    if draft_translation.strip():
        payload["draft_translation"] = draft_translation.strip()
    if slot_duration_sec > 0.2:
        payload["slot_duration_sec"] = float(slot_duration_sec)

    with httpx.Client(timeout=30.0) as client:
        resp = client.post(f"{API_BASE}/v1/dialogue/dubbing-fit", headers={"X-API-Key": api_key}, json=payload)
    if resp.status_code >= 400:
        return f"API Error ({resp.status_code}): {resp.text}"
    d = resp.json()
    env = d.get("isochrony_envelope") or {}
    aud = d.get("draft_lip_sync_audit") or {}
    return (
        f"Slot Window: {env.get('target_slot_duration_sec')}s | Recommended Target Chars: {env.get('recommended_target_char_budget')} (Max {env.get('max_rush_char_ceiling')})\n"
        f"Lip-Sync Verdict: {aud.get('lip_sync_verdict', 'ENVELOPE_ONLY')}\n"
        f"Director Note: {aud.get('dubbing_director_note', 'Provide draft_translation to audit exact CPS & syllable fit.')}"
    )


@mcp.tool()
def get_emotional_tension_arc(
    tmdb_id: int,
    media_type: str = "movie",
    segments: int = 16,
) -> str:
    """Compute chronological 0-100 dramatic tension curve, top 3 climax windows & pure visual silence corridors for an indexed movie or series."""
    api_key = _get_api_key()
    with httpx.Client(timeout=30.0) as client:
        resp = client.get(
            f"{API_BASE}/v1/dialogue/emotional-arc/{int(tmdb_id)}",
            headers={"X-API-Key": api_key},
            params={"media_type": media_type, "segments": max(6, min(40, int(segments)))},
        )
    if resp.status_code >= 400:
        return f"API Error ({resp.status_code}): {resp.text}"
    d = resp.json()
    pr = d.get("production") or {}
    peaks = [f"{p['start_tc']}->{p['end_tc']} ({p['tension_score_100']}/100, {p['beat_classification']})" for p in (d.get("top_climax_windows") or [])]
    return (
        f"Title: {pr.get('title')} ({pr.get('year')}) | Span: {pr.get('analyzed_span_tc')}\n"
        f"Top Climax Windows: {' | '.join(peaks)}\n"
        f"Pure Visual Silence Corridors: {len(d.get('pure_visual_silence_corridors') or [])} detected"
    )


@mcp.tool()
def script_to_dop_shotlist(
    script_text: str,
    aspect_ratio: str = "2.39:1",
    pacing_style: str = "cinematic",
    max_beats: int = 8,
    save_fcpxml_path: str = "",
) -> str:
    """Reverse Storyboard: convert screenplay or commercial copy into a cinema-grounded DOP shotlist (camera scale, lens, lighting, 5-HEX palette) + FCPXML/EDL.

    Args:
        script_text: Multi-beat screenplay excerpt or commercial treatment (in any of 24 languages).
        aspect_ratio: '2.39:1', '1.85:1', or '16:9'.
        pacing_style: 'dynamic', 'cinematic', or 'contemplative'.
        max_beats: Maximum beats to synthesize (1 to 16).
        save_fcpxml_path: Optional local file path to write the ready-to-import .fcpxml timeline.
    """
    api_key = _get_api_key()
    with httpx.Client(timeout=45.0) as client:
        resp = client.post(
            f"{API_BASE}/v1/studio/script-to-shotlist",
            headers={"X-API-Key": api_key},
            json={
                "script_text": script_text,
                "aspect_ratio": aspect_ratio,
                "pacing_style": pacing_style,
                "max_beats": max(1, min(16, int(max_beats))),
                "include_fcpxml": True,
            },
        )
    if resp.status_code >= 400:
        return f"API Error ({resp.status_code}): {resp.text}"
    d = resp.json()
    sm = d.get("shotlist_summary") or {}
    lines = [
        f"DOP Shotlist ({sm.get('total_beats')} beats | {sm.get('estimated_sequence_duration_sec')}s | {sm.get('aspect_ratio')}):",
    ]
    for b in d.get("dop_shotlist") or []:
        lines.append(
            f"  Shot #{b['beat_number']} [{b['timeline_in_tc']}->{b['timeline_out_tc']}]: "
            f"{b['recommended_shot_scale']} | {b['recommended_lens']} | {b['recommended_lighting']} | Palette {b['recommended_palette_hex']}"
        )
    if save_fcpxml_path.strip() and d.get("fcpxml_v1_9_template"):
        out_p = Path(save_fcpxml_path.strip()).expanduser()
        out_p.write_text(d["fcpxml_v1_9_template"], encoding="utf-8")
        lines.append(f"Saved FCPXML v1.9 timeline to: {out_p}")
    return "\n".join(lines)


@mcp.tool()
def grade_shot_35mm_authenticity(
    image_source: str,
    target_style: str = "fincher_noir",
    save_corrective_lut_path: str = "",
) -> str:
    """Audit any AI-generated frame or camera still for 35mm Cinematic Authenticity (0-100), AI cliché flags, Fincher/Deakins HEX fixes & corrective .cube LUT.

    Args:
        image_source: Local image file path or http/https image URL.
        target_style: 'fincher_noir', 'deakins_natural', 'villeneuve_anamorphic', 'wong_kar_wai_neon', or 'auto'.
        save_corrective_lut_path: Optional file path to save the corrective 17^3 .cube LUT.
    """
    api_key = _get_api_key()
    raw_b, fname, ctype = _load_image_bytes_for_mcp(image_source)
    with httpx.Client(timeout=40.0) as client:
        resp = client.post(
            f"{API_BASE}/v1/cinematography/grade-my-shot",
            headers={"X-API-Key": api_key},
            files={"file": (fname, raw_b, ctype)},
            data={"target_style": target_style, "include_corrective_lut": "true"},
        )
    if resp.status_code >= 400:
        return f"API Error ({resp.status_code}): {resp.text}"
    d = resp.json()
    tel = d.get("uploaded_frame_telemetry") or {}
    lut_obj = d.get("corrective_3d_lut") or {}
    saved = ""
    if save_corrective_lut_path.strip() and lut_obj.get("lut_cube_document"):
        out_p = Path(save_corrective_lut_path.strip()).expanduser()
        out_p.write_text(lut_obj["lut_cube_document"], encoding="utf-8")
        saved = f"\nSaved corrective 35mm .cube LUT to: {out_p}"
    notes = "\n".join(f"  - {n}" for n in (d.get("colorist_35mm_prescription") or []))
    return (
        f"35mm Cinematic Authenticity Score: {d.get('cinematic_authenticity_score_100')}/100 | Cliché Index: {d.get('cliche_and_plasticity_score_100')}/100\n"
        f"Detected Cliché Flags: {tel.get('detected_cliche_flags')}\n"
        f"Colorist Prescription:\n{notes}{saved}"
    )


@mcp.tool()
def audit_visual_copyright_clearance(
    image_source: str,
    brand_or_project: str = "Commercial_Clearance_Audit",
    top_k: int = 5,
) -> str:
    """Run a zero-retention RAM Visual Copyright / Substantial Similarity E&O Clearance Audit on a storyboard, ad frame, or AI visual."""
    api_key = _get_api_key()
    raw_b, fname, ctype = _load_image_bytes_for_mcp(image_source)
    with httpx.Client(timeout=40.0) as client:
        resp = client.post(
            f"{API_BASE}/v1/compliance/visual-similarity-audit",
            headers={"X-API-Key": api_key},
            files={"file": (fname, raw_b, ctype)},
            data={"brand_or_project": brand_or_project, "top_k": str(max(1, min(12, int(top_k))))},
        )
    if resp.status_code >= 400:
        return f"API Error ({resp.status_code}): {resp.text}"
    d = resp.json()
    c = d.get("compliance_certificate") or {}
    matches = [
        f"  - [{m['composite_resemblance_pct']}% | {m['clearance_flag']}] {m['title']} @ {m['matched_timecode']} {m.get('dna_axis_breakdown')}"
        for m in (d.get("closest_cinema_matches") or [])
    ]
    return (
        f"Certificate: {c.get('audit_certificate_id')} | Verdict: {c.get('overall_clearance_verdict')} (Peak: {c.get('highest_resemblance_pct')}%)\n"
        f"Executive Alert: {c.get('headline_alert_en')}\n"
        f"Top Cinema Overlaps:\n" + "\n".join(matches)
    )


@mcp.tool()
def find_graphic_match_cuts(
    image_source: str = "",
    anchor_hex: str = "#1B425E",
    shot_scale: str = "close_up",
    min_symmetry: float = 0.65,
    top_k: int = 5,
) -> str:
    """Find cross-topic Graphic Match-Cut transitions (e.g. full moon -> coffee cup / eye) sharing radial circularity, mirror symmetry & color axis."""
    import base64 as _b64

    api_key = _get_api_key()
    payload: dict = {"top_k": max(1, min(15, int(top_k))), "transition_mode": "graphic_lock"}
    if image_source.strip():
        raw_b, _, ctype = _load_image_bytes_for_mcp(image_source)
        payload["image_b64"] = f"data:{ctype};base64," + _b64.b64encode(raw_b).decode("ascii")
    else:
        payload["anchor_hex"] = anchor_hex
        payload["shot_scale"] = shot_scale
        payload["min_symmetry"] = float(min_symmetry)

    with httpx.Client(timeout=35.0) as client:
        resp = client.post(f"{API_BASE}/v1/cinematography/match-cut", headers={"X-API-Key": api_key}, json=payload)
    if resp.status_code >= 400:
        return f"API Error ({resp.status_code}): {resp.text}"
    d = resp.json()
    rows = [
        f"  - [{m['match_cut_score_100']}/100 | Geom {m.get('geometry_symmetry_lock_pct')}%] {m['title']} ({m.get('year')}) @ {m['exact_frame_timecode']} ({m['shot_scale']})"
        for m in (d.get("match_cut_candidates") or [])
    ]
    return f"Anchor Geometry: {d.get('anchor_reference')}\nMatch-Cut Candidates:\n" + "\n".join(rows)


@mcp.tool()
def search_optical_flow_camera_motion(
    motion_type: str = "dolly_zoom",
    min_velocity: float = 0.0,
    max_velocity: float = 5.0,
    shot_scale: str = "",
    top_k: int = 6,
) -> str:
    """Search 3.58M+ scenes by Phase-2 Optical Flow Camera Motion DNA (pan, tilt, dolly_zoom, handheld_shake, tracking_dolly, static_locked) + AI camera vectors."""
    api_key = _get_api_key()
    body: dict = {
        "motion_type": motion_type,
        "min_velocity": float(min_velocity),
        "max_velocity": float(max_velocity),
        "top_k": max(1, min(20, int(top_k))),
    }
    if shot_scale.strip():
        body["shot_scale"] = shot_scale.strip()
    with httpx.Client(timeout=25.0) as client:
        resp = client.post(f"{API_BASE}/v1/cinematography/camera-motion", headers={"X-API-Key": api_key}, json=body)
    if resp.status_code >= 400:
        return f"API Error ({resp.status_code}): {resp.text}"
    d = resp.json()
    rows = [
        f"  - {s['title']} ({s.get('year')}) @ {s['keyframe_tc']} -> {s['optical_flow_dna']} | Runway: {s['ai_video_conditioning']['runway_gen3_camera_control']}"
        for s in (d.get("scenes") or [])
    ]
    return f"Camera Motion Matches ({d.get('matches_count')}):\n" + "\n".join(rows)


@mcp.tool()
def search_acoustic_atmosphere_envelope(
    atmosphere_profile: str = "sub_bass_explosion",
    min_bpm: float = 0.0,
    max_bpm: float = 240.0,
    min_sub_bass: float = 0.0,
    top_k: int = 6,
) -> str:
    """Search 3.58M+ scenes by Phase-2 Acoustic & Music Envelope (sub_bass_explosion, whisper_intimate, dead_silence_tension, percussive_action_pulse, orchestral_score_swell, ambient_drone)."""
    api_key = _get_api_key()
    body = {
        "atmosphere_profile": atmosphere_profile,
        "min_bpm": float(min_bpm),
        "max_bpm": float(max_bpm),
        "min_sub_bass": float(min_sub_bass),
        "top_k": max(1, min(20, int(top_k))),
    }
    with httpx.Client(timeout=25.0) as client:
        resp = client.post(f"{API_BASE}/v1/cinematography/audio-atmosphere", headers={"X-API-Key": api_key}, json=body)
    if resp.status_code >= 400:
        return f"API Error ({resp.status_code}): {resp.text}"
    d = resp.json()
    rows = [
        f"  - {s['title']} ({s.get('year')}) @ {s['timecode']} -> {s['acoustic_envelope_dna']}"
        for s in (d.get("scenes") or [])
    ]
    return f"Acoustic Envelope Matches ({d.get('matches_count')}):\n" + "\n".join(rows)


@mcp.tool()
def search_3d_lighting_direction_rig(
    key_light_angle: str = "rim_backlight",
    min_rim_light: float = 0.0,
    min_key_to_fill_ratio: float = 1.0,
    top_k: int = 4,
    save_blender_rig_path: str = "",
) -> str:
    """Search 3.58M+ scenes by Phase-2 3D Lighting Angle (rim_backlight, side_split_right, side_split_left, rembrandt_45, top_overhead, frontal_butterfly) + generate Blender bpy & Unreal Lumen rigs."""
    api_key = _get_api_key()
    body = {
        "key_light_angle": key_light_angle,
        "min_rim_light": float(min_rim_light),
        "min_key_to_fill_ratio": float(min_key_to_fill_ratio),
        "include_blender_script": True,
        "top_k": max(1, min(15, int(top_k))),
    }
    with httpx.Client(timeout=25.0) as client:
        resp = client.post(f"{API_BASE}/v1/cinematography/lighting-direction", headers={"X-API-Key": api_key}, json=body)
    if resp.status_code >= 400:
        return f"API Error ({resp.status_code}): {resp.text}"
    d = resp.json()
    scenes = d.get("scenes") or []
    saved = ""
    if save_blender_rig_path.strip() and scenes and scenes[0].get("blender_bpy_rig_script"):
        out_p = Path(save_blender_rig_path.strip()).expanduser()
        out_p.write_text(scenes[0]["blender_bpy_rig_script"], encoding="utf-8")
        saved = f"\nSaved Blender 4.x Python 3D rig to: {out_p}"
    rows = [
        f"  - {s['title']} ({s.get('year')}) @ {s['timecode']} -> {s['lighting_geometry_dna']}"
        for s in scenes
    ]
    return f"3D Lighting Matches ({d.get('matches_count')}):\n" + "\n".join(rows) + saved


@mcp.tool()
def query_24lang_cultural_idiom_graph(
    query_idiom: str,
    source_lang: str = "en",
    top_k_cinema_anchors: int = 3,
) -> str:
    """Query the 24-Language Cultural Idiom & Transcreation Graph (non-literal cultural equivalents across 24 languages + LLM RLHF/DPO pairs + EdTech cards)."""
    api_key = _get_api_key()
    with httpx.Client(timeout=30.0) as client:
        resp = client.post(
            f"{API_BASE}/v1/dialogue/idiom-graph",
            headers={"X-API-Key": api_key},
            json={"query_idiom": query_idiom, "source_lang": source_lang, "top_k_cinema_anchors": int(top_k_cinema_anchors)},
        )
    if resp.status_code >= 400:
        return f"API Error ({resp.status_code}): {resp.text}"
    d = resp.json()
    nd = d.get("matched_idiom_graph_node") or {}
    ad = nd.get("cultural_adaptations_24lang") or {}
    pairs_str = ", ".join(f"{k}: {v}" for k, v in list(ad.items())[:12])
    return (
        f"Idiom Concept: {nd.get('concept_slug')} | EN: {nd.get('en_canonical')} <-> TR: {nd.get('tr_canonical')}\n"
        f"Literal Trap Warning: {nd.get('literal_translation_trap')}\n"
        f"Cultural Adaptations (Sample): {pairs_str}\n"
        f"DPO Training Pairs Generated: {len(d.get('llm_rlhf_dpo_dataset_preview') or [])}"
    )


@mcp.tool()
def search_combined_motion_light_atmosphere(
    camera_motion: str = "static_locked",
    key_light_angle: str = "rembrandt_45",
    atmosphere_profile: str = "ambient_drone",
    target_hex: str = "",
    top_k: int = 5,
) -> str:
    """Combined multi-telemetry search filtering camera motion, key-light angle, acoustic atmosphere & optional HEX color simultaneously."""
    api_key = _get_api_key()
    body: dict = {
        "camera_motion": camera_motion,
        "key_light_angle": key_light_angle,
        "atmosphere_profile": atmosphere_profile,
        "top_k": max(1, min(20, int(top_k))),
    }
    if target_hex.strip():
        body["target_hex"] = target_hex.strip()
    with httpx.Client(timeout=25.0) as client:
        resp = client.post(f"{API_BASE}/v1/cinematography/motion-light-search", headers={"X-API-Key": api_key}, json=body)
    if resp.status_code >= 400:
        return f"API Error ({resp.status_code}): {resp.text}"
    d = resp.json()
    rows = [f"  - {s['title']} @ {s['timecode']} | Palette {s.get('palette_hex')}" for s in (d.get("scenes") or [])]
    return f"Combined Telemetry Matches ({d.get('matches_count')}):\n" + "\n".join(rows)


@mcp.tool()
def search_24lang_idiom_scene_atlas(
    phrase: str,
    top_k_scenes: int = 4,
) -> str:
    """Cross-align a dramatic phrase across 24 subtitle languages on real cinema scene timestamps (/v1/dialogue/idiom-atlas)."""
    api_key = _get_api_key()
    with httpx.Client(timeout=25.0) as client:
        resp = client.post(
            f"{API_BASE}/v1/dialogue/idiom-atlas",
            headers={"X-API-Key": api_key},
            json={"phrase": phrase, "top_k_scenes": max(1, min(10, int(top_k_scenes)))},
        )
    if resp.status_code >= 400:
        return f"API Error ({resp.status_code}): {resp.text}"
    d = resp.json()
    return f"Discovered {d.get('total_languages_discovered')} aligned languages ({d.get('languages_present')}) across {len(d.get('idiom_atlas_scenes') or [])} scenes."


@mcp.tool()
def get_karanfil_corpus_stats() -> str:
    """Return live Karanfil Labs indexed visual frame, CIELAB cinematography & 24-language corpus statistics (/v1/cinematography/stats)."""
    with httpx.Client(timeout=15.0) as client:
        resp = client.get(f"{API_BASE}/v1/cinematography/stats")
    if resp.status_code >= 400:
        return f"API Error ({resp.status_code}): {resp.text}"
    return f"Live Corpus Telemetry: {resp.text}"


def main() -> None:
    mcp.run()



def _api_json_post(endpoint_path: str, payload_dict: dict) -> dict:
    import urllib.request as _ur
    k = os.environ.get("KARANFIL_API_KEY", "").strip()
    if not k:
        return {"ok": False, "error": "Set KARANFIL_API_KEY=kl_live_... (Get 50 free credits at https://karanfillabs.com)"}
    base = os.environ.get("KARANFIL_API_BASE", "https://api.karanfillabs.com").rstrip("/")
    req = _ur.Request(
        base + endpoint_path,
        data=json.dumps(payload_dict).encode("utf-8"),
        headers={"Content-Type": "application/json", "X-API-Key": k, "User-Agent": "karanfillabs-mcp/2.0.0"},
        method="POST",
    )
    with _ur.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


# --- PHASE 3 & MULTI-PROJECT TOOLS (CINEMA 21-29 + BIOVECTOR + AGRIDNA) ---
@mcp.tool()
def audit_ai_video_continuity_and_pse(
    ai_generator: str = "sora",
    clip_duration_sec: float = 6.0,
    sequence_profile: str = "auto_cinema_scan",
    lang: str = "en",
) -> str:
    """Run AI video continuity/camera-physics debugging and ITU-R BT.1702 / Harding broadcast epilepsy (PSE) safety check."""
    r_cont = _api_json_post("/v1/studio/continuity-debugger", {"ai_generator": ai_generator, "clip_duration_sec": clip_duration_sec, "telemetry_preset": "morph_drift_at_3s", "lang": lang})
    r_pse = _api_json_post("/v1/compliance/pse-flash-audit", {"tmdb_id": 18, "sequence_profile": sequence_profile, "fps": 24.0, "lang": lang})
    return json.dumps({"continuity_debugger": r_cont, "pse_broadcast_audit": r_pse}, ensure_ascii=False, indent=2)


@mcp.tool()
def screen_human_dna_biovector(
    dna_sequence: str,
    clinical_focus: str = "auto_all",
    lang: str = "en",
) -> str:
    """Screen a human FASTA/nucleotide sequence in volatile RAM (zero disk retention) against 75,029 GRCh38 MANE & ClinVar reference loci."""
    res = _api_json_post("/v1/biovector/variant-radar", {"dna_sequence": dna_sequence, "clinical_focus": clinical_focus, "top_k": 4, "lang": lang})
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def audit_crispr_off_target_biovector(
    guide_rna_20nt: str,
    cas_nuclease: str = "SpCas9_NGG",
    lang: str = "en",
) -> str:
    """Audit a 20-nt CRISPR guide RNA against 30,907 human exonic PAM guides and 768-d GRCh38 loci."""
    res = _api_json_post("/v1/biovector/crispr-audit", {"guide_rna_20nt": guide_rna_20nt, "cas_nuclease": cas_nuclease, "lang": lang})
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def scan_soil_edna_agridna(
    edna_sequence: str,
    crop_type: str = "tomato_greenhouse",
    sample_source: str = "rhizosphere_soil",
    lang: str = "en",
) -> str:
    """Scan agricultural soil/water 16S/ITS/Viral/Oomycete/Nematode eDNA against 125,110 NCBI reference taxa and generate precision bio-fertilizer prescription."""
    res = _api_json_post("/v1/agridna/microbiome-scan", {"edna_sequence": edna_sequence, "crop_type": crop_type, "sample_source": sample_source, "top_k": 4, "lang": lang})
    return json.dumps(res, ensure_ascii=False, indent=2)




# --- PHASE 4-12 SCIENTIFIC, ENGINEERING & ACADEMIC PILLARS (v1.0.0) ---

@mcp.tool()
def agridna_pathogen_atlas(crop_type: str = 'tomato_greenhouse', category_filter: str = 'fungal_oomycete', keyword: str = '', top_k: int = 5, lang: str = 'auto') -> str:
    """[AgriDNA #2] Sequence-Free Crop Pathogen, Pest & Beneficial Rhizosphere Microbiome Reference Atlas (POST /v1/agridna/pathogen-atlas)"""
    raw_p = {
        "crop_type": crop_type,
        "category_filter": category_filter,
        "keyword": keyword,
        "top_k": top_k,
        "lang": lang,
    }
    res = _api_json_post("/v1/agridna/pathogen-atlas", {k: v for k, v in raw_p.items() if v is not None})
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def astrovector_asteroid_mining_flyby(radar_mode: str = 'close_earth_flybys_2026_2036', query: str = '', top_k: int = 6, lang: str = 'auto') -> str:
    """[AstroVector #2] NASA JPL Near-Earth Asteroid Flybys (Apophis 2029) & Metallic/Platinum Asteroid Mining Radar (POST /v1/astrovector/asteroid-mining-flyby)"""
    raw_p = {
        "radar_mode": radar_mode,
        "query": query,
        "top_k": top_k,
        "lang": lang,
    }
    res = _api_json_post("/v1/astrovector/asteroid-mining-flyby", {k: v for k, v in raw_p.items() if v is not None})
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def astrovector_earth_twin_radar(filter_preset: str = 'earth_twins_liquid_water', max_distance_ly: Optional[float] = None, top_k: int = 6, lang: str = 'auto') -> str:
    """[AstroVector #1] Earth Similarity Index (ESI) & Liquid-Water Habitability Radar Across 6,476 Official NASA Exoplanets (POST /v1/astrovector/earth-twin-radar)"""
    raw_p = {
        "filter_preset": filter_preset,
        "max_distance_ly": max_distance_ly,
        "top_k": top_k,
        "lang": lang,
    }
    res = _api_json_post("/v1/astrovector/earth-twin-radar", {k: v for k, v in raw_p.items() if v is not None})
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def astrovector_exoplanet_star_atlas(query: str = 'TRAPPIST-1 e', top_k: int = 6, lang: str = 'auto') -> str:
    """[AstroVector #3] Unified NASA Exoplanet, JPL Asteroid & Stellar Spectrum Atlas (float32 • Zero-Hallucination) (POST /v1/astrovector/exoplanet-star-atlas)"""
    raw_p = {
        "query": query,
        "top_k": top_k,
        "lang": lang,
    }
    res = _api_json_post("/v1/astrovector/exoplanet-star-atlas", {k: v for k, v in raw_p.items() if v is not None})
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def biosphere_conservation_endemic_radar(iucn_filter: str = 'threatened_cr_en_vu', realm_filter: str = 'all', keyword: str = '', top_k: int = 6, lang: str = 'auto') -> str:
    """[BioSphere #2] IUCN Endangered Fauna, Endemic Flora & Toxic Plant/Fungi Risk Radar (POST /v1/biosphere/conservation-endemic-radar)"""
    raw_p = {
        "iucn_filter": iucn_filter,
        "realm_filter": realm_filter,
        "keyword": keyword,
        "top_k": top_k,
        "lang": lang,
    }
    res = _api_json_post("/v1/biosphere/conservation-endemic-radar", {k: v for k, v in raw_p.items() if v is not None})
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def biosphere_marine_hazard_radar(query: str = '', filter_mode: str = 'invasive_and_toxic_alerts', top_k: int = 6, lang: str = 'auto') -> str:
    """[BioSphere #1] WoRMS Marine Species, Invasive Pufferfish/Lionfish Neurotoxin & Conservation Radar (POST /v1/biosphere/marine-hazard-radar)"""
    raw_p = {
        "query": query,
        "filter_mode": filter_mode,
        "top_k": top_k,
        "lang": lang,
    }
    res = _api_json_post("/v1/biosphere/marine-hazard-radar", {k: v for k, v in raw_p.items() if v is not None})
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def biosphere_species_atlas(query: str = 'Olea europaea', search_mode: str = 'exact_verified_taxonomy', top_k: int = 6, lang: str = 'auto') -> str:
    """[BioSphere #3] 4,732+ Marine, Fauna & Kew/USDA Botanical Taxonomy Atlas (float32 • Zero-Hallucination) (POST /v1/biosphere/species-atlas)"""
    raw_p = {
        "query": query,
        "search_mode": search_mode,
        "top_k": top_k,
        "lang": lang,
    }
    res = _api_json_post("/v1/biosphere/species-atlas", {k: v for k, v in raw_p.items() if v is not None})
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def biovector_clinical_explorer(preset_mode: str = 'karyotype_47xyy', query_text: str = '47,XYY', max_genes: int = 18, lang: str = 'auto') -> str:
    """[BioVector #3] Sequence-Free Karyotype (47,XYY / 47,XXY / 45,X), Genetic Syndrome & Clinical Gene Explorer (POST /v1/biovector/clinical-explorer)"""
    raw_p = {
        "preset_mode": preset_mode,
        "query_text": query_text,
        "max_genes": max_genes,
        "lang": lang,
    }
    res = _api_json_post("/v1/biovector/clinical-explorer", {k: v for k, v in raw_p.items() if v is not None})
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def chemcore_element_atlas(query: str = 'Au', top_k: int = 6, lang: str = 'auto') -> str:
    """[ChemCore #1] All 118 IUPAC Periodic Elements & Full-Precision (float32) Atomic Property Atlas (POST /v1/chemcore/element-atlas)"""
    raw_p = {
        "query": query,
        "top_k": top_k,
        "lang": lang,
    }
    res = _api_json_post("/v1/chemcore/element-atlas", {k: v for k, v in raw_p.items() if v is not None})
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def chemcore_openpharma_radar(drug_query: str = 'Paracetamol', co_medication: str = '', search_mode: str = 'exact_verified_fda', top_k: int = 5, lang: str = 'auto') -> str:
    """[OpenPharma #3] 100% Verified FDA Drug Formulation, Excipient Allergen & CYP450 Interaction Radar (Zero-Hallucination) (POST /v1/chemcore/openpharma-radar)"""
    raw_p = {
        "drug_query": drug_query,
        "co_medication": co_medication,
        "search_mode": search_mode,
        "top_k": top_k,
        "lang": lang,
    }
    res = _api_json_post("/v1/chemcore/openpharma-radar", {k: v for k, v in raw_p.items() if v is not None})
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def chemcore_reaction_simulator(reactant_a: str = 'Na', reactant_b: str = 'Cl', reactant_c: str = '', lang: str = 'auto') -> str:
    """[ChemCore #2] Deterministic Chemical Reaction, Incompatibility & Toxic-Gas Safety Simulator (POST /v1/chemcore/reaction-simulator)"""
    raw_p = {
        "reactant_a": reactant_a,
        "reactant_b": reactant_b,
        "reactant_c": reactant_c,
        "lang": lang,
    }
    res = _api_json_post("/v1/chemcore/reaction-simulator", {k: v for k, v in raw_p.items() if v is not None})
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def geovector_critical_tech_radar(tech_sector: str = 'ev_battery', element_filter: str = '', top_k: int = 8, lang: str = 'auto') -> str:
    """[GeoVector #2] USGS Critical EV Battery, Solar, Semiconductor & Strategic Boron/Rare-Earth Ore Radar (POST /v1/geovector/critical-tech-radar)"""
    raw_p = {
        "tech_sector": tech_sector,
        "element_filter": element_filter,
        "top_k": top_k,
        "lang": lang,
    }
    res = _api_json_post("/v1/geovector/critical-tech-radar", {k: v for k, v in raw_p.items() if v is not None})
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def geovector_field_identifier(mohs_hardness: Optional[float] = 6.0, hardness_tolerance: float = 1.0, streak_or_color: str = 'black', magnetism_filter: str = 'any', top_k: int = 6, lang: str = 'auto') -> str:
    """[GeoVector #1] Field Rock & Ore Identifier Engine (Mohs Hardness + Streak Color + Magnetism) (POST /v1/geovector/field-identifier)"""
    raw_p = {
        "mohs_hardness": mohs_hardness,
        "hardness_tolerance": hardness_tolerance,
        "streak_or_color": streak_or_color,
        "magnetism_filter": magnetism_filter,
        "top_k": top_k,
        "lang": lang,
    }
    res = _api_json_post("/v1/geovector/field-identifier", {k: v for k, v in raw_p.items() if v is not None})
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def geovector_mineral_atlas(query: str = 'Spodumene', search_mode: str = 'exact_verified_ima', top_k: int = 6, lang: str = 'auto') -> str:
    """[GeoVector #3] 4,586+ Official IMA/RRUFF World Minerals, Chemical Formula & Crystal System Atlas (float32) (POST /v1/geovector/mineral-atlas)"""
    raw_p = {
        "query": query,
        "search_mode": search_mode,
        "top_k": top_k,
        "lang": lang,
    }
    res = _api_json_post("/v1/geovector/mineral-atlas", {k: v for k, v in raw_p.items() if v is not None})
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def infracore_infrastructure_atlas(query: str = 'DENIZ ALTI KARAYOLU', search_mode: str = 'exact_gin_verified', top_k: int = 6, lang: str = 'auto') -> str:
    """[InfraCore #3] 1,193+ Civil, Subsea Tunnel, High-Speed Rail, Asphalt, Pipeline, Cable & Seismic Spec Atlas (Sub-5ms GIN + float32) (POST /v1/infracore/infrastructure-atlas)"""
    raw_p = {
        "query": query,
        "search_mode": search_mode,
        "top_k": top_k,
        "lang": lang,
    }
    res = _api_json_post("/v1/infracore/infrastructure-atlas", {k: v for k, v in raw_p.items() if v is not None})
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def infracore_mega_project_specifier(infrastructure_domain: str = 'subsea_road_rail_tunnel', depth_or_pressure_value: float = 106.0, seismic_zone: str = 'high_pga_fault_crossing', top_k: int = 5, lang: str = 'auto') -> str:
    """[InfraCore #1] 10-Discipline Mega-Infrastructure Specifier (Subsea Tunnel, High-Speed Rail, Bridge, Fiber, Water, Gas & Grid) (POST /v1/infracore/mega-project-specifier)"""
    raw_p = {
        "infrastructure_domain": infrastructure_domain,
        "depth_or_pressure_value": depth_or_pressure_value,
        "seismic_zone": seismic_zone,
        "top_k": top_k,
        "lang": lang,
    }
    res = _api_json_post("/v1/infracore/mega-project-specifier", {k: v for k, v in raw_p.items() if v is not None})
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def infracore_seismic_durability_calculator(calculation_type: str = 'gas_or_water_pipe_wall_barlow', diameter_or_depth_mm_or_m: float = 914.0, operating_pressure_bar_or_pga_g: float = 75.0, soil_class_tbdy: str = 'ZF', steel_or_material_grade: str = 'API 5L X70', lang: str = 'auto') -> str:
    """[InfraCore #2] Deterministic ASME B31.8 Barlow Pipe Wall, Subsea Hydrostatic Pressure & Eurocode 8 / TBDY 2018 Seismic Calculator (POST /v1/infracore/seismic-durability-calculator)"""
    raw_p = {
        "calculation_type": calculation_type,
        "diameter_or_depth_mm_or_m": diameter_or_depth_mm_or_m,
        "operating_pressure_bar_or_pga_g": operating_pressure_bar_or_pga_g,
        "soil_class_tbdy": soil_class_tbdy,
        "steel_or_material_grade": steel_or_material_grade,
        "lang": lang,
    }
    res = _api_json_post("/v1/infracore/seismic-durability-calculator", {k: v for k, v in raw_p.items() if v is not None})
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def matvector_crystal_formula_atlas(query: str = 'LiFePO4', search_mode: str = 'exact_verified_doe', top_k: int = 6, lang: str = 'auto') -> str:
    """[MatVector #3] 11,425+ U.S. DOE / LBNL Materials Project Inorganic Crystal, Battery & Perovskite Atlas (float32) (POST /v1/matvector/crystal-formula-atlas)"""
    raw_p = {
        "query": query,
        "search_mode": search_mode,
        "top_k": top_k,
        "lang": lang,
    }
    res = _api_json_post("/v1/matvector/crystal-formula-atlas", {k: v for k, v in raw_p.items() if v is not None})
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def matvector_engineering_selector(min_operating_temp_c: int = 300, electrical_behavior: str = 'high_conductor_metal', require_lead_free_rohs: bool = True, low_cost_earth_abundant_only: bool = True, must_contain_element: str = '', top_k: int = 6, lang: str = 'auto') -> str:
    """[MatVector #1] High-Temperature (300°C–3000°C), RoHS Lead-Free, Bandgap & Conductivity Engineering Material Selector (POST /v1/matvector/engineering-selector)"""
    raw_p = {
        "min_operating_temp_c": min_operating_temp_c,
        "electrical_behavior": electrical_behavior,
        "require_lead_free_rohs": require_lead_free_rohs,
        "low_cost_earth_abundant_only": low_cost_earth_abundant_only,
        "must_contain_element": must_contain_element,
        "top_k": top_k,
        "lang": lang,
    }
    res = _api_json_post("/v1/matvector/engineering-selector", {k: v for k, v in raw_p.items() if v is not None})
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def matvector_superalloy_steel_radar(min_yield_strength_mpa: float = 1400.0, alloy_family: str = 'all_high_strength', top_k: int = 6, lang: str = 'auto') -> str:
    """[MatVector #2] Aerospace, Defense & Automotive Superalloy / Ultra-High-Strength Steel Yield (MPa) & Metallic Glass Radar (POST /v1/matvector/superalloy-steel-radar)"""
    raw_p = {
        "min_yield_strength_mpa": min_yield_strength_mpa,
        "alloy_family": alloy_family,
        "top_k": top_k,
        "lang": lang,
    }
    res = _api_json_post("/v1/matvector/superalloy-steel-radar", {k: v for k, v in raw_p.items() if v is not None})
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def purelabel_food_ecode_radar(food_label_or_ecodes: str = 'E171, E250, E102, E621, E300', lang: str = 'auto') -> str:
    """[PureLabel #2] EFSA Food E-Code, EU-Banned Additive (E171), Pediatric Hyperactivity Dye & Vegan Safety Radar (POST /v1/purelabel/food-ecode-radar)"""
    raw_p = {
        "food_label_or_ecodes": food_label_or_ecodes,
        "lang": lang,
    }
    res = _api_json_post("/v1/purelabel/food-ecode-radar", {k: v for k, v in raw_p.items() if v is not None})
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def purelabel_inci_label_scanner(ingredient_list_text: str = 'Aqua, Glycerin, Sodium Lauryl Sulfate, Isopropyl Myristate, Niacinamide, Parfum, Butylphenyl Methylpropional, Propylparaben', target_profile: str = 'general_adult', lang: str = 'auto') -> str:
    """[PureLabel #1] Cosmetic, Sunscreen & Baby Care INCI Ingredient Toxin, EU Annex II Ban, EDC & Comedogenic Scanner (0–100) (POST /v1/purelabel/inci-label-scanner)"""
    raw_p = {
        "ingredient_list_text": ingredient_list_text,
        "target_profile": target_profile,
        "lang": lang,
    }
    res = _api_json_post("/v1/purelabel/inci-label-scanner", {k: v for k, v in raw_p.items() if v is not None})
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def purelabel_ingredient_atlas(query: str = 'Butylphenyl Methylpropional', search_mode: str = 'exact_verified_cosing_efsa', top_k: int = 6, lang: str = 'auto') -> str:
    """[PureLabel #3] 22,860+ Official EU CosIng Cosmetic INCI & EFSA Food Additive Atlas (Sub-5ms GIN + float32) (POST /v1/purelabel/ingredient-atlas)"""
    raw_p = {
        "query": query,
        "search_mode": search_mode,
        "top_k": top_k,
        "lang": lang,
    }
    res = _api_json_post("/v1/purelabel/ingredient-atlas", {k: v for k, v in raw_p.items() if v is not None})
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def scholarcore_discipline_landmark_atlas(discipline: str = 'computer_science_ai', era_filter: str = 'all_time_landmarks', top_k: int = 8, lang: Optional[str] = 'en') -> str:
    """[ScholarCore #3] 19-Department Seminal & Modern Breakthrough Literature Atlas (Sub-5ms GIN) (POST /v1/scholarcore/discipline-landmark-atlas)"""
    raw_p = {
        "discipline": discipline,
        "era_filter": era_filter,
        "top_k": top_k,
        "lang": lang,
    }
    res = _api_json_post("/v1/scholarcore/discipline-landmark-atlas", {k: v for k, v in raw_p.items() if v is not None})
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def scholarcore_doi_citation_auditor(doi_or_citation_text: str, lang: Optional[str] = 'en') -> str:
    """[ScholarCore #2] Zero-Hallucination Fake Citation / DOI Detector & Instant APA 7, IEEE, MLA 9 & BibTeX Formatter (POST /v1/scholarcore/doi-citation-auditor)"""
    raw_p = {
        "doi_or_citation_text": doi_or_citation_text,
        "lang": lang,
    }
    res = _api_json_post("/v1/scholarcore/doi-citation-auditor", {k: v for k, v in raw_p.items() if v is not None})
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def scholarcore_semantic_paper_finder(query: str, discipline: str = 'all', only_free_open_access_pdf: bool = False, min_publication_year: Optional[int] = None, include_global_260m_federation: bool = True, top_k: int = 6, lang: Optional[str] = 'en') -> str:
    """[ScholarCore #1] 19-Faculty Semantic Academic Paper & Legal Free Open-Access PDF Finder (Sub-5ms GIN + 768-d float32 + 260M+ OpenAlex CC0) (POST /v1/scholarcore/semantic-paper-finder)"""
    raw_p = {
        "query": query,
        "discipline": discipline,
        "only_free_open_access_pdf": only_free_open_access_pdf,
        "min_publication_year": min_publication_year,
        "include_global_260m_federation": include_global_260m_federation,
        "top_k": top_k,
        "lang": lang,
    }
    res = _api_json_post("/v1/scholarcore/semantic-paper-finder", {k: v for k, v in raw_p.items() if v is not None})
    return json.dumps(res, ensure_ascii=False, indent=2)


# --- CINEMA ENGINES 30-33 (BATCH CONSENSUS, VIDEO-FREE SRT RESYNC, EAA AD WINDOWS, 9:16 REFRAME) ---
@mcp.tool()
def identify_clip_batch_sequence(
    image_urls: list[str] | None = None,
    demo_preset_tmdb_id: int = 1233413,
    frame_interval_sec: float = 1.5,
    top_k: int = 3,
    lang: str = "en",
) -> str:
    """Identify a movie or series clip using 2 to 8 consecutive frame URLs via temporal consensus across 102.75M+ 768-d vectors."""
    payload = {"frame_interval_sec": frame_interval_sec, "top_k": top_k, "lang": lang}
    if image_urls:
        payload["image_urls"] = image_urls[:8]
    else:
        payload["demo_preset_tmdb_id"] = demo_preset_tmdb_id
    return json.dumps(_api_json_post("/v1/identify/batch-sequence", payload), ensure_ascii=False, indent=2)


@mcp.tool()
def resync_shifted_subtitle_srt(
    srt_content: str,
    tmdb_id: int | None = None,
    solve_fps_drift: bool = True,
    lang: str = "en",
) -> str:
    """Auto-resynchronize shifted .SRT/.VTT subtitle timestamps and 23.976<->25 FPS drift against 3.28M+ dialogue vectors without video files."""
    payload = {"srt_content": srt_content, "solve_fps_drift": solve_fps_drift, "lang": lang}
    if tmdb_id:
        payload["tmdb_id"] = int(tmdb_id)
    return json.dumps(_api_json_post("/v1/dialogue/resync-srt", payload), ensure_ascii=False, indent=2)


@mcp.tool()
def map_audio_description_ad_windows(
    tmdb_id: int = 18,
    min_gap_sec: float = 3.5,
    narration_wpm: int = 145,
    lang: str = "en",
) -> str:
    """Map European Accessibility Act (EAA) & FCC compliant Audio Description narration silence gaps, word budgets, and .SRT cues."""
    return json.dumps(_api_json_post("/v1/compliance/ad-windows", {"tmdb_id": tmdb_id, "min_gap_sec": min_gap_sec, "narration_wpm": narration_wpm, "lang": lang}), ensure_ascii=False, indent=2)


@mcp.tool()
def plan_vertical_shorts_reframe(
    tmdb_id: int = 18,
    target_aspect: str = "9:16",
    clip_duration_sec: float = 24.0,
    lang: str = "en",
) -> str:
    """Plan crop-safe 9:16 vertical Shorts/Reels/TikTok peak windows with symmetry/optical-flow tracking and ready FFmpeg commands."""
    return json.dumps(_api_json_post("/v1/studio/vertical-reframe", {"tmdb_id": tmdb_id, "target_aspect": target_aspect, "clip_duration_sec": clip_duration_sec, "lang": lang}), ensure_ascii=False, indent=2)


# --- PHASE 13: AUTONOMOUS MULTI-AGENT SWARMS & OFFICIAL A4 PDF AUDIT REPORTS (v2.0.0) ---
def _execute_v2_swarm_mission(
    mission_type: str,
    input_text: str = "",
    lang: str = "en",
    target_profile: str = "general_adult",
    image_source: Optional[str] = None,
) -> dict:
    import json as _json
    import time as _time

    api_key = _get_api_key()
    headers = {"X-API-Key": api_key, "User-Agent": "karanfillabs-mcp/2.0.0"}
    form_data = {
        "mission_type": mission_type,
        "input_text": (input_text or "").strip(),
        "lang": (lang or "en").strip(),
        "target_profile": (target_profile or "general_adult").strip(),
    }

    files_payload = None
    if image_source and image_source.strip():
        src = image_source.strip()
        if src.startswith(("http://", "https://")):
            with httpx.Client(timeout=25.0, follow_redirects=True) as dl:
                r_img = dl.get(src)
                r_img.raise_for_status()
                raw_bytes = r_img.content
                fname = Path(urlparse(src).path).name or "frame.jpg"
                mime = r_img.headers.get("content-type", "").split(";")[0].strip() or "image/jpeg"
        else:
            fp = Path(src).expanduser().resolve()
            if not fp.is_file():
                raise ValueError(f"Image file not found at '{fp}'.")
            raw_bytes = fp.read_bytes()
            fname = fp.name
            mime = mimetypes.guess_type(fname)[0] or "image/jpeg"
        if len(raw_bytes) > 15 * 1024 * 1024:
            raise ValueError("Image exceeds 15 MB volatile-RAM limit.")
        files_payload = {"file": (fname, raw_bytes, mime)}

    with httpx.Client(timeout=60.0) as client:
        if files_payload:
            r_create = client.post(f"{API_BASE}/v2/missions", data=form_data, files=files_payload, headers=headers)
        else:
            r_create = client.post(f"{API_BASE}/v2/missions", data=form_data, headers=headers)
        if r_create.status_code >= 400:
            try:
                detail = r_create.json().get("detail", r_create.text[:220])
            except Exception:
                detail = r_create.text[:220]
            raise ValueError(f"Swarm mission error (HTTP {r_create.status_code}): {detail}")

        created = r_create.json()
        mid = created["mission_id"]

        t0 = _time.perf_counter()
        final_payload = None
        with client.stream(
            "GET",
            f"{API_BASE}/v2/missions/{mid}/stream",
            headers={**headers, "Accept": "text/event-stream"},
        ) as stream_resp:
            event_type = ""
            data_lines = []
            for raw_line in stream_resp.iter_lines():
                line = raw_line.strip()
                if not line:
                    if data_lines:
                        parsed = _json.loads("\n".join(data_lines))
                        if event_type == "report_ready":
                            final_payload = parsed
                            break
                        if event_type == "mission_error":
                            raise ValueError(parsed.get("detail") or "Swarm execution failed.")
                    event_type = ""
                    data_lines = []
                elif line.startswith("event:"):
                    event_type = line[6:].strip()
                elif line.startswith("data:"):
                    data_lines.append(line[5:].strip())

        elapsed_s = round(_time.perf_counter() - t0, 2)
        if final_payload and final_payload.get("report"):
            return {
                "ok": True,
                "mission_id": mid,
                "elapsed_sec": final_payload.get("total_sec") or elapsed_s,
                "credits_used": final_payload.get("credits_final"),
                "remaining_quota": final_payload.get("remaining_quota"),
                "volatile_ram_zero_retention": True,
                "report": final_payload["report"],
            }

        r_stat = client.get(f"{API_BASE}/v2/missions/{mid}", headers=headers)
        r_stat.raise_for_status()
        st_data = r_stat.json()
        return {
            "ok": st_data.get("status") == "completed",
            "mission_id": mid,
            "elapsed_sec": elapsed_s,
            "volatile_ram_zero_retention": True,
            "report": st_data.get("report") or {},
        }


@mcp.tool()
def run_cinema_audit_swarm(
    script_or_scene_text: str = "",
    image_source: Optional[str] = None,
    lang: str = "en",
) -> str:
    """Run the 3-engine Autonomous Cinema, Script & Broadcast Compliance Swarm (plain-language scorecard, action advice, E&O copyright check, 35mm LUT, ITU-R PSE flash safety, FCPXML shotlist & viewer excitement/eye-comfort forecast).

    Args:
        script_or_scene_text: Screenplay scene or shot description (optional if image_source is provided).
        image_source: Optional local PNG/JPG/WEBP frame path or image URL for volatile-RAM visual audit.
        lang: 24-language ISO response code (e.g. 'en', 'tr', 'de', 'ja', 'fr', 'es', 'ar').
    """
    import json as _json
    if not (script_or_scene_text or "").strip() and not (image_source or "").strip():
        return "Error: Provide either script_or_scene_text or image_source."
    res = _execute_v2_swarm_mission("cinema-audit", input_text=script_or_scene_text, lang=lang, image_source=image_source)
    return _json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def run_academic_audit_swarm(
    citation_or_text: str,
    lang: str = "en",
) -> str:
    """Run the Autonomous ScholarCore Academic Citation & Anti-Hallucination Swarm across Crossref & OpenAlex (260M+ works) to verify DOIs, catch fake AI-invented citations, find free Open-Access PDFs, and format APA 7 / IEEE / MLA 9 / BibTeX.

    Args:
        citation_or_text: DOI number, bibliography line, or research claim to audit.
        lang: 24-language ISO response code (default 'en').
    """
    import json as _json
    res = _execute_v2_swarm_mission("academic-audit", input_text=citation_or_text, lang=lang)
    return _json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def run_label_chemical_swarm(
    ingredients_text: str,
    target_profile: str = "general_adult",
    lang: str = "en",
) -> str:
    """Run the 3-engine Autonomous PureLabel & ChemCore Safety Swarm across EU CosIng INCI cosmetics, EFSA food E-codes, and FDA/WHO OpenPharma registries with plain-language scores and action advice.

    Args:
        ingredients_text: Comma-separated cosmetic INCI ingredients, food E-codes, or active compound.
        target_profile: Consumer profile ('general_adult', 'baby_and_pregnancy', or 'acne_prone_skin').
        lang: 24-language ISO response code (default 'en').
    """
    import json as _json
    res = _execute_v2_swarm_mission(
        "label-chemical-audit",
        input_text=ingredients_text,
        lang=lang,
        target_profile=target_profile,
    )
    return _json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def export_audit_report_pdf(
    output_pdf_path: str,
    mission_id: str = "",
    input_text: str = "",
    mission_type: str = "cinema-audit",
    lang: str = "en",
) -> str:
    """Generate and save an official, plain-language Karanfil Labs A4 PDF Audit Report (%PDF-1.4) for an existing volatile-RAM mission_id or by running a new swarm audit.

    Args:
        output_pdf_path: Local file path where the A4 PDF report will be saved (e.g. './audit_report.pdf').
        mission_id: Existing mission_id (klm_...) from a recent swarm run, or leave blank to run input_text first.
        input_text: Scene text, DOI/citation, or product ingredient list if mission_id is not provided.
        mission_type: 'cinema-audit', 'academic-audit', or 'label-chemical-audit' when running from input_text.
        lang: Report language ('tr' or 'en', default 'en').
    """
    api_key = _get_api_key()
    headers = {"X-API-Key": api_key, "User-Agent": "karanfillabs-mcp/2.0.0"}
    out_file = Path(output_pdf_path).expanduser().resolve()
    out_file.parent.mkdir(parents=True, exist_ok=True)

    mid = (mission_id or "").strip()
    rep_obj = None
    elapsed = 0.0

    if not mid:
        if not (input_text or "").strip():
            return "Error: Provide either an active mission_id or input_text to audit."
        ran = _execute_v2_swarm_mission(mission_type, input_text=input_text, lang=lang)
        mid = ran["mission_id"]
        rep_obj = ran.get("report")
        elapsed = float(ran.get("elapsed_sec") or 0.0)

    with httpx.Client(timeout=35.0) as client:
        if rep_obj:
            r_pdf = client.post(
                f"{API_BASE}/v2/report/pdf",
                json={"mission_id": mid, "lang": lang, "total_sec": elapsed, "report": rep_obj},
                headers={**headers, "Content-Type": "application/json"},
            )
        else:
            r_pdf = client.get(f"{API_BASE}/v2/missions/{mid}/report.pdf", params={"lang": lang}, headers=headers)

        if r_pdf.status_code >= 400:
            return f"Error generating A4 PDF report (HTTP {r_pdf.status_code}): {r_pdf.text[:200]}"
        pdf_bytes = r_pdf.content

    out_file.write_bytes(pdf_bytes)
    return f"Official A4 PDF Audit Report saved to '{out_file}' ({len(pdf_bytes):,} bytes, mission_id={mid})."
# --- END PHASE 13 SWARMS ---

if __name__ == "__main__":
    main()
