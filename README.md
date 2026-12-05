# Karanfil Labs MCP Server (`karanfillabs-mcp` v0.5.0)

Official **24-Tool Model Context Protocol (MCP)** server for **[Karanfil Labs](https://karanfillabs.com)** — the Cinema, Visual DNA, Color Science, E&O Copyright Clearance, and 24-Language Dialogue AI Platform.

Connects **Claude Desktop, Cursor, Windsurf, Cline, and any MCP-compatible AI agent** directly to:
- **95M+ 768-d CLIP visual scene fingerprints**
- **3.58M+ CIELAB & Phase-2 Cinematography keyframes** (Optical Flow Camera Motion, Acoustic BPM/dBFS/Sub-Bass Envelopes & Spherical 3D Blender/Unreal Lighting Rigs)
- **24-Language aligned cinema dialogue & Cultural Idiom Transcreation Graph**

> **100% Zero-Copyright Architecture:** All endpoints return pure derived mathematical vectors, timecodes, `.cube` 3D LUTs, `.fcpxml`/`.edl` NLE timelines, Blender `.py` scripts, and compliance certificates. Uploaded images are analyzed strictly in volatile RAM and discarded immediately.

---

## Quick Start (Claude Desktop / Cursor / Windsurf)

1. Get your free API key (**50 instant test credits**) at **[karanfillabs.com/#portal](https://karanfillabs.com/#portal)** (or try 5 daily guest scans with zero signup on [karanfillabs.com](https://karanfillabs.com)).
2. Add `karanfillabs-mcp` to your `claude_desktop_config.json` or `.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "karanfil-labs": {
      "command": "uvx",
      "args": ["karanfillabs-mcp"],
      "env": {
        "KARANFIL_API_KEY": "kl_live_your_api_key_here"
      }
    }
  }
}
```

Or install via `pip`:

```bash
pip install -U karanfillabs-mcp
```

---

## Complete 24 MCP Tools Included in `v0.5.0`

| # | MCP Tool Name | API Endpoint | Description |
|---|---|---|---|
| 1 | `identify_scene_from_image` | `POST /v1/identify` | Identify exact movie/series episode & timestamp from a screenshot or URL. |
| 2 | `search_scenes_by_text` | `POST /v1/search` | Natural-language 768-d CLIP semantic visual search across 95M+ frames. |
| 3 | `check_visual_dna_status` | `GET /health` | Check live API health & indexed vector telemetry. |
| 4 | `get_karanfil_corpus_stats` | `GET /v1/cinematography/stats` | Live cinematography, color & 24-language corpus statistics. |
| 5 | `search_cinematography_palette` | `POST /v1/cinematography/search` | Search 3.58M+ scenes by 5-HEX CIELAB Delta-E color, harmony, lighting, scale & symmetry. |
| 6 | `match_similar_shot_from_image` | `POST /v1/cinematography/similar-shot` | Hybrid visual frame + CIELAB color reference shot matcher. |
| 7 | `get_film_color_barcode_timeline` | `GET /v1/cinematography/timeline/{tmdb_id}` | Chronological MovieBarcode HEX strip & peak symmetry shots. |
| 8 | `export_nle_editing_timeline` | `POST /v1/cinematography/export-nle` | Export scene lists to `.fcpxml`, CMX3600 `.edl`, or `.srt` (~22 ms). |
| 9 | `generate_3d_cube_lut` | `POST /v1/cinematography/generate-lut` | Generate 17^3 or 33^3 DaVinci / Premiere / Unreal `.cube` 3D LUTs & ASC-CDL wheels. |
| 10 | `extract_director_style_fingerprint` | `GET /v1/cinematography/style-fingerprint/{tmdb_id}` | Extract Average Shot Length (ASL), 3-act color arc & Runway/Sora/Veo/Midjourney prompts. |
| 11 | `grade_shot_35mm_authenticity` | `POST /v1/cinematography/grade-my-shot` | Score any AI/camera frame (0-100) vs 35mm Fincher/Deakins benchmarks + corrective `.cube` LUT. |
| 12 | `find_graphic_match_cuts` | `POST /v1/cinematography/match-cut` | Cross-topic radial & symmetric Graphic Match-Cut Finder (Moon -> Cup) + `.fcpxml`. |
| 13 | `script_to_dop_shotlist` | `POST /v1/studio/script-to-shotlist` | Dual-Space Reverse Storyboard: screenplay/ad copy -> DOP shotlist, lenses, 5-HEX & `.fcpxml`. |
| 14 | `audit_visual_copyright_clearance` | `POST /v1/compliance/visual-similarity-audit` | Pre-release Brand & Ad Visual Copyright / Homage Radar + signed SHA-256 `KL-AUD` E&O dossier. |
| 15 | `search_optical_flow_camera_motion` | `POST /v1/cinematography/camera-motion` | Search `pan`, `tilt`, `dolly_zoom`, `handheld_shake` & `static_locked` + Runway/Kling vectors. |
| 16 | `search_acoustic_atmosphere_envelope` | `POST /v1/cinematography/audio-atmosphere` | Search BPM, silence dBFS & 20-85Hz LFE sub-bass impacts + Wwise/FMOD audio cues. |
| 17 | `search_3d_lighting_direction_rig` | `POST /v1/cinematography/lighting-direction` | Search spherical azimuth/elevation & rim-light + export Blender 4.x `.py` & UE5 Lumen rigs. |
| 18 | `search_combined_motion_light_atmosphere` | `POST /v1/cinematography/motion-light-search` | Combined multi-telemetry search across camera motion, light angle, audio & HEX color. |
| 19 | `search_dialogue_timestamp` | `POST /v1/dialogue/search` | Semantic quote-to-timestamp search across 24 languages. |
| 20 | `analyze_dialogue_phrase_context` | `POST /v1/dialogue/phrase-context` | Dialogue speaking cadence, clip cut window & 24-language aligned tracks. |
| 21 | `audit_dubbing_lip_sync_fit` | `POST /v1/dialogue/dubbing-fit` | Audit dubbing translation syllable isochrony & CPS mouth-closure fit across 24 languages. |
| 22 | `get_emotional_tension_arc` | `GET /v1/dialogue/emotional-arc/{tmdb_id}` | Map chronological 0-100 dramatic tension curve, climax peaks & silent suspense corridors. |
| 23 | `search_24lang_idiom_scene_atlas` | `POST /v1/dialogue/idiom-atlas` | Cross-align dramatic expressions across 24 subtitle languages on real cinema scenes. |
| 24 | `query_24lang_cultural_idiom_graph` | `POST /v1/dialogue/idiom-graph` | Non-literal cultural idiom equivalents across 24 languages + LLM RLHF/DPO `.jsonl` pairs. |

---

## Developer Resources
- **Live Interactive Studio (60 FPS):** [https://karanfillabs.com](https://karanfillabs.com)
- **Bilingual Swagger Docs (EN / TR):** [https://api.karanfillabs.com/docs](https://api.karanfillabs.com/docs)
- **OpenAPI 3.1 Spec (v4.0.0):** [https://karanfillabs.com/openapi.json](https://karanfillabs.com/openapi.json)
- **Postman v2.1 Collection:** [https://karanfillabs.com/postman_collection.json](https://karanfillabs.com/postman_collection.json)
- **LLM Manifest (`llms.txt`):** [https://karanfillabs.com/llms.txt](https://karanfillabs.com/llms.txt)
- **License:** MIT © Karanfil Labs
