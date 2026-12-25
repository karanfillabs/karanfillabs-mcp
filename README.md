# Karanfil Labs Official MCP Server & Autonomous Swarms (`karanfillabs-mcp` v2.0.0)

Official **62-Tool Local Stdio MCP + 72-Tool Remote Streamable HTTP MCP** server for **[Karanfil Labs](https://karanfillabs.com)** — connecting Claude Desktop, Claude Code, Cursor, Windsurf, Cline, and A2A v1.0 enterprise agents to **11 Deterministic & Vector Intelligence Pillars, 3 Autonomous Multi-Agent Swarms, and Plain-Language A4 PDF Audit Reports** across **24 native languages**.

- **Zero External Data Egress & Volatile-RAM Privacy:** Temporary frames, scripts, and sequences are processed in isolated RAM and overwritten (`0x00`) immediately after completion.
- **No-Code Web Agent Studio (5 Free Guest Runs/Day, 50 Free Account Credits):** https://karanfillabs.com/#agent-studio

## What's New in `v2.0.0`
- **3 Autonomous Multi-Agent Swarms (Plain-Language Scorecards + Actionable Advice):**
  - `run_cinema_audit_swarm` — Parallel 3-engine Cinema, Script & Broadcast Compliance Swarm (E&O visual originality, 35mm `.cube` LUT, ITU-R BT.1702 PSE flash safety, `.fcpxml`/`.edl` timeline & viewer excitement/eye-comfort forecast).
  - `run_academic_audit_swarm` — Parallel ScholarCore Academic Swarm across Crossref & OpenAlex (260M+ works) catching AI-hallucinated fake DOIs, unlocking legal Open-Access PDFs, and exporting APA 7 / IEEE / MLA 9 / BibTeX.
  - `run_label_chemical_swarm` — Parallel PureLabel & ChemCore Consumer Safety Swarm across EU CosIng INCI, EFSA E-codes, and FDA/WHO OpenPharma registries.
- **Official A4 PDF Audit Report Exporter (`export_audit_report_pdf`):** Saves branded, plain-language A4 PDF audit certificates (`%PDF-1.4`) with executive summary bullets and step-by-step recommendations.
- **Zero-Install Remote Streamable HTTP MCP (`2025-06-18`) & A2A v1.0:** Direct cloud connection at `https://api.karanfillabs.com/mcp` plus Linux Foundation A2A v1.0 discovery at `https://karanfillabs.com/.well-known/agent.json`.
- **Enhanced Director Style Fingerprint:** Improved `camera_and_color_signature` symmetry and palette provenance parsing.

## 3 Ways to Connect (One Unified `X-API-Key`)

Create a free account at **https://karanfillabs.com/#portal** (**50 instant credits**, no credit card required).

### Option A — Zero-Install Remote Streamable HTTP MCP (Cloud)
Connect any Streamable-HTTP compatible MCP client directly without installing Python locally:

```json
{
  "mcpServers": {
    "karanfil-labs-remote": {
      "type": "streamable-http",
      "url": "https://api.karanfillabs.com/mcp",
      "headers": {
        "X-API-Key": "kl_live_your_api_key_here"
      }
    }
  }
}
```

### Option B — Local PyPI / `uvx` Stdio MCP (Includes Local Image Upload & Local PDF Export)
Add to `claude_desktop_config.json` or `.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "karanfil-labs": {
      "command": "uvx",
      "args": [
        "karanfillabs-mcp@latest"
      ],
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

### Option C — No-Code Web Agent Studio & A2A v1.0
- **Browser Agent Studio (24 Languages):** https://karanfillabs.com/#agent-studio
- **A2A v1.0 Agent Card:** https://karanfillabs.com/.well-known/agent.json (`POST https://api.karanfillabs.com/v2/a2a`)

## The 11 Intelligence Pillars

| # | Pillar | Live Sandbox | Official Data Provenance | Core Capabilities |
|---|---|---|---|---|
| 01 | **Cinema, Studio & Neuro-Cinema (33 Engines)** | `https://karanfillabs.com/` | 102.75M+ Visual, 5.49M+ Cinematography & 3.28M+ Dialogue Vectors | Multi-frame clip ID, .SRT resync, EAA/FCC AD gaps, 9:16 Shorts reframe, .cube LUT, .fcpxml, ITU-R PSE |
| 02 | **Karanfil BioVector** | `https://karanfillabs.com/#biovector` | NIH/NCBI GRCh38 MANE v1.5, ClinVar, ACMG, CPIC | 75,029 human loci, 30,907 CRISPR PAM off-target audit & Karyotypes |
| 03 | **Karanfil AgriDNA** | `https://karanfillabs.com/#agridna` | NIH/NCBI RefSeq Targeted Loci (125K+ barcodes) | Soil/water eDNA pathogen radar & precision crop NPK prescriptions |
| 04 | **ChemCore & OpenPharma** | `https://karanfillabs.com/#chemcore` | IUPAC 118, NIH PubChem, U.S. FDA Orange Book | Deterministic toxic-gas reaction alerts & 2,775+ FDA drug formulas |
| 05 | **Karanfil GeoVector** | `https://karanfillabs.com/#geovector` | IMA / RRUFF (4,586+ minerals) & U.S. USGS | Field rock/ore ID (Mohs/streak) & EV battery/boron critical radar |
| 06 | **Karanfil BioSphere** | `https://karanfillabs.com/#biosphere` | WoRMS Marine, NCBI Taxonomy, Kew Gardens & IUCN | 4,732+ marine/fauna/flora species, neurotoxins & IUCN conservation |
| 07 | **Karanfil AstroVector** | `https://karanfillabs.com/#astrovector` | NASA Exoplanet TAP (6,476) & NASA JPL SBDB | Earth-Twin ESI ranking, Apophis 2029 flyby & 16 Psyche mining math |
| 08 | **Karanfil MatVector** | `https://karanfillabs.com/#matvector` | U.S. DOE / LBNL Materials Project (11,425+) | 9,517 RoHS lead-free crystals, EV cathodes & >2,000 MPa superalloys |
| 09 | **Karanfil PureLabel** | `https://karanfillabs.com/#purelabel` | EU CosIng (22,282+ INCI) & EFSA (578 E-codes) | Sub-1ms GIN cosmetic INCI & food E-code EU-ban, EDC & safety scorer |
| 10 | **Karanfil InfraCore** | `https://karanfillabs.com/#infracore` | Eurocode 8, TBDY 2018, ASME B31.8, API 5L, UIC60 | Subsea tunnels, 320 km/h rail, Barlow pipe wall & seismic specs |
| 11 | **Karanfil ScholarCore** | `https://karanfillabs.com/#scholarcore` | OpenAlex CC0 (260M+ works, 19 faculties) + Crossref | Semantic papers, free Open-Access PDFs, fake-DOI auditor & BibTeX |

## All 62 Local MCP Tools Included in `v2.0.0`

| # | MCP Tool Name | Description |
|---|---|---|
| 1 | `identify_scene_from_image` | Identify a movie or TV series episode from a local video frame file path or direct image URL. |
| 2 | `search_scenes_by_text` | Search millions of cinema and TV frames using an English natural-language scene description. |
| 3 | `search_cinematography_palette` | Search B2B cinema & TV reference scenes by HEX color palette, lighting mood, harmony, camera shot scale, symmetry, and aspect ratio. |
| 4 | `search_dialogue_timestamp` | Find the exact movie/series episode and HH:MM:SS scene timestamp from a remembered quote or dialogue topic across 24 languages. |
| 5 | `check_visual_dna_status` | Check Karanfil Labs API health plus live Visual DNA, Cinematography Color DNA, and 24-Language Dialogue DNA statistics (no API key required). |
| 6 | `match_similar_shot_from_image` | Find visually and colorimetrically matching cinema reference shots from a local storyboard/reference image or URL. |
| 7 | `analyze_dialogue_phrase_context` | Search 24-language dialogue with surrounding speech cadence, clip cut window, aligned parallel tracks, and shot DNA. |
| 8 | `export_nle_editing_timeline` | Generate ready-to-import NLE editing timelines (Final Cut / DaVinci FCPXML 1.10, Premiere CMX3600 EDL, SRT, JSON). |
| 9 | `get_film_color_barcode_timeline` | Retrieve a movie or TV episode's chronological MovieBarcode HEX palette, visual rhythm curve, and symmetry peaks. |
| 10 | `generate_3d_cube_lut` | Synthesize a DaVinci Resolve / Premiere Pro / Unreal Engine .cube 3D LUT & ASC-CDL color recipe from any movie TMDB ID, scene_id, or color harmony. |
| 11 | `extract_director_style_fingerprint` | Extract a film's Average Shot Length (ASL editing pace), framing distribution, 3-act color arc & camera-locked AI video prompt. |
| 12 | `audit_dubbing_lip_sync_fit` | Audit 24-language dubbing translation timing (lip-sync isochrony, syllable ratio & CPS speaking speed) against real cinema precedents. |
| 13 | `get_emotional_tension_arc` | Compute chronological 0-100 dramatic tension curve, top 3 climax windows & pure visual silence corridors for an indexed movie or series. |
| 14 | `script_to_dop_shotlist` | Reverse Storyboard: convert screenplay or commercial copy into a cinema-grounded DOP shotlist (camera scale, lens, lighting, 5-HEX palette) + FCPXML/EDL. |
| 15 | `grade_shot_35mm_authenticity` | Audit any AI-generated frame or camera still for 35mm Cinematic Authenticity (0-100), AI cliché flags, Fincher/Deakins HEX fixes & corrective .cube LUT. |
| 16 | `audit_visual_copyright_clearance` | Run a zero-retention RAM Visual Copyright / Substantial Similarity E&O Clearance Audit on a storyboard, ad frame, or AI visual. |
| 17 | `find_graphic_match_cuts` | Find cross-topic Graphic Match-Cut transitions (e.g. full moon -> coffee cup / eye) sharing radial circularity, mirror symmetry & color axis. |
| 18 | `search_optical_flow_camera_motion` | Search 3.58M+ scenes by Phase-2 Optical Flow Camera Motion DNA (pan, tilt, dolly_zoom, handheld_shake, tracking_dolly, static_locked) + AI camera vectors. |
| 19 | `search_acoustic_atmosphere_envelope` | Search 3.58M+ scenes by Phase-2 Acoustic & Music Envelope (sub_bass_explosion, whisper_intimate, dead_silence_tension, percussive_action_pulse, orchestral_score_swell, ambient_drone). |
| 20 | `search_3d_lighting_direction_rig` | Search 3.58M+ scenes by Phase-2 3D Lighting Angle (rim_backlight, side_split_right, side_split_left, rembrandt_45, top_overhead, frontal_butterfly) + generate Blender bpy & Unreal Lumen rigs. |
| 21 | `query_24lang_cultural_idiom_graph` | Query the 24-Language Cultural Idiom & Transcreation Graph (non-literal cultural equivalents across 24 languages + LLM RLHF/DPO pairs + EdTech cards). |
| 22 | `search_combined_motion_light_atmosphere` | Combined multi-telemetry search filtering camera motion, key-light angle, acoustic atmosphere & optional HEX color simultaneously. |
| 23 | `search_24lang_idiom_scene_atlas` | Cross-align a dramatic phrase across 24 subtitle languages on real cinema scene timestamps (/v1/dialogue/idiom-atlas). |
| 24 | `get_karanfil_corpus_stats` | Return live Karanfil Labs indexed visual frame, CIELAB cinematography & 24-language corpus statistics (/v1/cinematography/stats). |
| 25 | `audit_ai_video_continuity_and_pse` | Run AI video continuity/camera-physics debugging and ITU-R BT.1702 / Harding broadcast epilepsy (PSE) safety check. |
| 26 | `screen_human_dna_biovector` | Screen a human FASTA/nucleotide sequence in volatile RAM (zero disk retention) against 75,029 GRCh38 MANE & ClinVar reference loci. |
| 27 | `audit_crispr_off_target_biovector` | Audit a 20-nt CRISPR guide RNA against 30,907 human exonic PAM guides and 768-d GRCh38 loci. |
| 28 | `scan_soil_edna_agridna` | Scan agricultural soil/water 16S/ITS/Viral/Oomycete/Nematode eDNA against 125,110 NCBI reference taxa and generate precision bio-fertilizer prescription. |
| 29 | `agridna_pathogen_atlas` | [AgriDNA #2] Sequence-Free Crop Pathogen, Pest & Beneficial Rhizosphere Microbiome Reference Atlas (POST /v1/agridna/pathogen-atlas) |
| 30 | `astrovector_asteroid_mining_flyby` | [AstroVector #2] NASA JPL Near-Earth Asteroid Flybys (Apophis 2029) & Metallic/Platinum Asteroid Mining Radar (POST /v1/astrovector/asteroid-mining-flyby) |
| 31 | `astrovector_earth_twin_radar` | [AstroVector #1] Earth Similarity Index (ESI) & Liquid-Water Habitability Radar Across 6,476 Official NASA Exoplanets (POST /v1/astrovector/earth-twin-radar) |
| 32 | `astrovector_exoplanet_star_atlas` | [AstroVector #3] Unified NASA Exoplanet, JPL Asteroid & Stellar Spectrum Atlas (float32 • Zero-Hallucination) (POST /v1/astrovector/exoplanet-star-atlas) |
| 33 | `biosphere_conservation_endemic_radar` | [BioSphere #2] IUCN Endangered Fauna, Endemic Flora & Toxic Plant/Fungi Risk Radar (POST /v1/biosphere/conservation-endemic-radar) |
| 34 | `biosphere_marine_hazard_radar` | [BioSphere #1] WoRMS Marine Species, Invasive Pufferfish/Lionfish Neurotoxin & Conservation Radar (POST /v1/biosphere/marine-hazard-radar) |
| 35 | `biosphere_species_atlas` | [BioSphere #3] 4,732+ Marine, Fauna & Kew/USDA Botanical Taxonomy Atlas (float32 • Zero-Hallucination) (POST /v1/biosphere/species-atlas) |
| 36 | `biovector_clinical_explorer` | [BioVector #3] Sequence-Free Karyotype (47,XYY / 47,XXY / 45,X), Genetic Syndrome & Clinical Gene Explorer (POST /v1/biovector/clinical-explorer) |
| 37 | `chemcore_element_atlas` | [ChemCore #1] All 118 IUPAC Periodic Elements & Full-Precision (float32) Atomic Property Atlas (POST /v1/chemcore/element-atlas) |
| 38 | `chemcore_openpharma_radar` | [OpenPharma #3] 100% Verified FDA Drug Formulation, Excipient Allergen & CYP450 Interaction Radar (Zero-Hallucination) (POST /v1/chemcore/openpharma-radar) |
| 39 | `chemcore_reaction_simulator` | [ChemCore #2] Deterministic Chemical Reaction, Incompatibility & Toxic-Gas Safety Simulator (POST /v1/chemcore/reaction-simulator) |
| 40 | `geovector_critical_tech_radar` | [GeoVector #2] USGS Critical EV Battery, Solar, Semiconductor & Strategic Boron/Rare-Earth Ore Radar (POST /v1/geovector/critical-tech-radar) |
| 41 | `geovector_field_identifier` | [GeoVector #1] Field Rock & Ore Identifier Engine (Mohs Hardness + Streak Color + Magnetism) (POST /v1/geovector/field-identifier) |
| 42 | `geovector_mineral_atlas` | [GeoVector #3] 4,586+ Official IMA/RRUFF World Minerals, Chemical Formula & Crystal System Atlas (float32) (POST /v1/geovector/mineral-atlas) |
| 43 | `infracore_infrastructure_atlas` | [InfraCore #3] 1,193+ Civil, Subsea Tunnel, High-Speed Rail, Asphalt, Pipeline, Cable & Seismic Spec Atlas (Sub-5ms GIN + float32) (POST /v1/infracore/infrastructure-atlas) |
| 44 | `infracore_mega_project_specifier` | [InfraCore #1] 10-Discipline Mega-Infrastructure Specifier (Subsea Tunnel, High-Speed Rail, Bridge, Fiber, Water, Gas & Grid) (POST /v1/infracore/mega-project-specifier) |
| 45 | `infracore_seismic_durability_calculator` | [InfraCore #2] Deterministic ASME B31.8 Barlow Pipe Wall, Subsea Hydrostatic Pressure & Eurocode 8 / TBDY 2018 Seismic Calculator (POST /v1/infracore/seismic-durability-calculator) |
| 46 | `matvector_crystal_formula_atlas` | [MatVector #3] 11,425+ U.S. DOE / LBNL Materials Project Inorganic Crystal, Battery & Perovskite Atlas (float32) (POST /v1/matvector/crystal-formula-atlas) |
| 47 | `matvector_engineering_selector` | [MatVector #1] High-Temperature (300°C–3000°C), RoHS Lead-Free, Bandgap & Conductivity Engineering Material Selector (POST /v1/matvector/engineering-selector) |
| 48 | `matvector_superalloy_steel_radar` | [MatVector #2] Aerospace, Defense & Automotive Superalloy / Ultra-High-Strength Steel Yield (MPa) & Metallic Glass Radar (POST /v1/matvector/superalloy-steel-radar) |
| 49 | `purelabel_food_ecode_radar` | [PureLabel #2] EFSA Food E-Code, EU-Banned Additive (E171), Pediatric Hyperactivity Dye & Vegan Safety Radar (POST /v1/purelabel/food-ecode-radar) |
| 50 | `purelabel_inci_label_scanner` | [PureLabel #1] Cosmetic, Sunscreen & Baby Care INCI Ingredient Toxin, EU Annex II Ban, EDC & Comedogenic Scanner (0–100) (POST /v1/purelabel/inci-label-scanner) |
| 51 | `purelabel_ingredient_atlas` | [PureLabel #3] 22,860+ Official EU CosIng Cosmetic INCI & EFSA Food Additive Atlas (Sub-5ms GIN + float32) (POST /v1/purelabel/ingredient-atlas) |
| 52 | `scholarcore_discipline_landmark_atlas` | [ScholarCore #3] 19-Department Seminal & Modern Breakthrough Literature Atlas (Sub-5ms GIN) (POST /v1/scholarcore/discipline-landmark-atlas) |
| 53 | `scholarcore_doi_citation_auditor` | [ScholarCore #2] Zero-Hallucination Fake Citation / DOI Detector & Instant APA 7, IEEE, MLA 9 & BibTeX Formatter (POST /v1/scholarcore/doi-citation-auditor) |
| 54 | `scholarcore_semantic_paper_finder` | [ScholarCore #1] 19-Faculty Semantic Academic Paper & Legal Free Open-Access PDF Finder (Sub-5ms GIN + 768-d float32 + 260M+ OpenAlex CC0) (POST /v1/scholarcore/semantic-paper-finder) |
| 55 | `identify_clip_batch_sequence` | Identify a movie or series clip using 2 to 8 consecutive frame URLs via temporal consensus across 102.75M+ 768-d vectors. |
| 56 | `resync_shifted_subtitle_srt` | Auto-resynchronize shifted .SRT/.VTT subtitle timestamps and 23.976<->25 FPS drift against 3.28M+ dialogue vectors without video files. |
| 57 | `map_audio_description_ad_windows` | Map European Accessibility Act (EAA) & FCC compliant Audio Description narration silence gaps, word budgets, and .SRT cues. |
| 58 | `plan_vertical_shorts_reframe` | Plan crop-safe 9:16 vertical Shorts/Reels/TikTok peak windows with symmetry/optical-flow tracking and ready FFmpeg commands. |
| 59 | `run_cinema_audit_swarm` | Run the 3-engine Autonomous Cinema, Script & Broadcast Compliance Swarm (plain-language scorecard, action advice, E&O copyright check, 35mm LUT, ITU-R PSE flash safety, FCPXML shotlist & viewer excitement/eye-comfort forecast). |
| 60 | `run_academic_audit_swarm` | Run the Autonomous ScholarCore Academic Citation & Anti-Hallucination Swarm across Crossref & OpenAlex (260M+ works) to verify DOIs, catch fake AI-invented citations, find free Open-Access PDFs, and format APA 7 / IEEE / MLA 9 / BibTeX. |
| 61 | `run_label_chemical_swarm` | Run the 3-engine Autonomous PureLabel & ChemCore Safety Swarm across EU CosIng INCI cosmetics, EFSA food E-codes, and FDA/WHO OpenPharma registries with plain-language scores and action advice. |
| 62 | `export_audit_report_pdf` | Generate and save an official, plain-language Karanfil Labs A4 PDF Audit Report (%PDF-1.4) for an existing volatile-RAM mission_id or by running a new swarm audit. |

- **Interactive OpenAPI / Swagger:** https://api.karanfillabs.com/docs
- **MCP Server Card:** https://karanfillabs.com/.well-known/mcp/server-card.json
- **AI Discovery (`llms.txt`):** https://karanfillabs.com/llms.txt
- **License:** MIT © Karanfil Labs Yazılım ve Teknoloji A.Ş.
