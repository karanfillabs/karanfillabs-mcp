# Karanfil Labs Official MCP Server (`karanfillabs-mcp` v1.0.0)

Official **54-Tool Model Context Protocol (MCP)** server for **[Karanfil Labs](https://karanfillabs.com)** — connecting Claude, Cursor, Windsurf, Cline, and autonomous AI agents to **11 Intelligence Pillars and 73 Live Endpoints** across **24 native languages**.

## The 11 Intelligence Pillars (Single Unified API Key)

| # | Pillar | Stage URL | Official Golden Data Provenance | Core Capabilities |
|---|---|---|---|---|
| 01 | **Cinema & Neuro-Cinema (29 Engines)** | `https://karanfillabs.com/` | 97M+ Visual/Audio Vectors, TMDB, ITU-R BT.1702, SMPTE | Scene ID, CIELAB .cube LUT, .fcpxml, Foley, E&O, PSE |
| 02 | **Karanfil BioVector** | `https://karanfillabs.com/#biovector` | NIH/NCBI GRCh38 MANE v1.5, ClinVar, ACMG, CPIC | 75,029 human loci, 30,907 CRISPR PAM audit, Karyotypes |
| 03 | **Karanfil AgriDNA** | `https://karanfillabs.com/#agridna` | NIH/NCBI RefSeq Targeted Loci (125K+ barcodes) | Soil/water eDNA pathogen radar & crop NPK prescription |
| 04 | **ChemCore & OpenPharma** | `https://karanfillabs.com/#chemcore` | IUPAC 118, NIH PubChem, U.S. FDA Orange Book | Reaction & toxic-gas simulator + 2,775+ FDA drug formulas |
| 05 | **Karanfil GeoVector** | `https://karanfillabs.com/#geovector` | IMA / RRUFF (4,586+ minerals) & U.S. USGS | Field rock/ore ID (Mohs/streak) & EV battery/boron radar |
| 06 | **Karanfil BioSphere** | `https://karanfillabs.com/#biosphere` | WoRMS Marine, NCBI Taxonomy, Kew Gardens & IUCN | 4,732+ marine/fauna/flora species, toxins & IUCN alerts |
| 07 | **Karanfil AstroVector** | `https://karanfillabs.com/#astrovector` | NASA Exoplanet TAP (6,476) & NASA JPL SBDB | Earth-Twin ESI ranking, Apophis 2029 & 16 Psyche mining |
| 08 | **Karanfil MatVector** | `https://karanfillabs.com/#matvector` | U.S. DOE / LBNL Materials Project (11,425+) | RoHS semiconductors, EV cathodes & >2,000 MPa alloys |
| 09 | **Karanfil PureLabel** | `https://karanfillabs.com/#purelabel` | EU CosIng (22,282+ INCI) & EFSA (578 E-codes) | Cosmetic INCI & food E-code EU-ban, EDC & baby/acne score |
| 10 | **Karanfil InfraCore** | `https://karanfillabs.com/#infracore` | Eurocode 8, TBDY 2018, ASME B31.8, API 5L, UIC60 | Subsea tunnels, 320 km/h rail, bridges & seismic specs |
| 11 | **Karanfil ScholarCore** | `https://karanfillabs.com/#scholarcore` | OpenAlex CC0 (260M+ works, 19 faculties) + Crossref | Semantic papers, free OA PDFs, fake-DOI auditor & BibTeX |

## Quick Start

Get 50 free API test credits at **https://karanfillabs.com/#portal** (or run 5 free daily guest scans in browser), then add:

```json
{
  "mcpServers": {
    "karanfil-labs": {
      "command": "uvx",
      "args": [
        "karanfillabs-mcp"
      ],
      "env": {
        "KARANFIL_API_KEY": "kl_live_your_api_key_here"
      }
    }
  }
}
```

Or install via PyPI: `pip install -U karanfillabs-mcp`

## All 54 MCP Tools in `v1.0.0`

| # | Tool | Description |
|---|---|---|
| 1 | `identify_scene_from_image` | Identify a movie or TV series episode from a local video frame file path or direct image URL. |
| 2 | `search_scenes_by_text` | Search millions of cinema and TV frames using an English natural-language scene description. |
| 3 | `search_cinematography_palette` | Search B2B cinema & TV reference scenes by HEX color palette, lighting mood, harmony, camera shot scale, symme |
| 4 | `search_dialogue_timestamp` | Find the exact movie/series episode and HH:MM:SS scene timestamp from a remembered quote or dialogue topic acr |
| 5 | `check_visual_dna_status` | Check Karanfil Labs API health plus live Visual DNA, Cinematography Color DNA, and 24-Language Dialogue DNA st |
| 6 | `match_similar_shot_from_image` | Find visually and colorimetrically matching cinema reference shots from a local storyboard/reference image or  |
| 7 | `analyze_dialogue_phrase_context` | Search 24-language dialogue with surrounding speech cadence, clip cut window, aligned parallel tracks, and sho |
| 8 | `export_nle_editing_timeline` | Generate ready-to-import NLE editing timelines (Final Cut / DaVinci FCPXML 1.10, Premiere CMX3600 EDL, SRT, JS |
| 9 | `get_film_color_barcode_timeline` | Retrieve a movie or TV episode's chronological MovieBarcode HEX palette, visual rhythm curve, and symmetry pea |
| 10 | `generate_3d_cube_lut` | Synthesize a DaVinci Resolve / Premiere Pro / Unreal Engine .cube 3D LUT & ASC-CDL color recipe from any movie |
| 11 | `extract_director_style_fingerprint` | Extract a film's Average Shot Length (ASL editing pace), framing distribution, 3-act color arc & camera-locked |
| 12 | `audit_dubbing_lip_sync_fit` | Audit 24-language dubbing translation timing (lip-sync isochrony, syllable ratio & CPS speaking speed) against |
| 13 | `get_emotional_tension_arc` | Compute chronological 0-100 dramatic tension curve, top 3 climax windows & pure visual silence corridors for a |
| 14 | `script_to_dop_shotlist` | Reverse Storyboard: convert screenplay or commercial copy into a cinema-grounded DOP shotlist (camera scale, l |
| 15 | `grade_shot_35mm_authenticity` | Audit any AI-generated frame or camera still for 35mm Cinematic Authenticity (0-100), AI cliché flags, Fincher |
| 16 | `audit_visual_copyright_clearance` | Run a zero-retention RAM Visual Copyright / Substantial Similarity E&O Clearance Audit on a storyboard, ad fra |
| 17 | `find_graphic_match_cuts` | Find cross-topic Graphic Match-Cut transitions (e.g. full moon -> coffee cup / eye) sharing radial circularity |
| 18 | `search_optical_flow_camera_motion` | Search 3.58M+ scenes by Phase-2 Optical Flow Camera Motion DNA (pan, tilt, dolly_zoom, handheld_shake, trackin |
| 19 | `search_acoustic_atmosphere_envelope` | Search 3.58M+ scenes by Phase-2 Acoustic & Music Envelope (sub_bass_explosion, whisper_intimate, dead_silence_ |
| 20 | `search_3d_lighting_direction_rig` | Search 3.58M+ scenes by Phase-2 3D Lighting Angle (rim_backlight, side_split_right, side_split_left, rembrandt |
| 21 | `query_24lang_cultural_idiom_graph` | Query the 24-Language Cultural Idiom & Transcreation Graph (non-literal cultural equivalents across 24 languag |
| 22 | `search_combined_motion_light_atmosphere` | Combined multi-telemetry search filtering camera motion, key-light angle, acoustic atmosphere & optional HEX c |
| 23 | `search_24lang_idiom_scene_atlas` | Cross-align a dramatic phrase across 24 subtitle languages on real cinema scene timestamps (/v1/dialogue/idiom |
| 24 | `get_karanfil_corpus_stats` | Return live Karanfil Labs indexed visual frame, CIELAB cinematography & 24-language corpus statistics (/v1/cin |
| 25 | `audit_ai_video_continuity_and_pse` | Run AI video continuity/camera-physics debugging and ITU-R BT.1702 / Harding broadcast epilepsy (PSE) safety c |
| 26 | `screen_human_dna_biovector` | Screen a human FASTA/nucleotide sequence in volatile RAM (zero disk retention) against 75,029 GRCh38 MANE & Cl |
| 27 | `audit_crispr_off_target_biovector` | Audit a 20-nt CRISPR guide RNA against 30,907 human exonic PAM guides and 768-d GRCh38 loci. |
| 28 | `scan_soil_edna_agridna` | Scan agricultural soil/water 16S/ITS/Viral/Oomycete/Nematode eDNA against 125,110 NCBI reference taxa and gene |
| 29 | `agridna_pathogen_atlas` | [AgriDNA #2] DNA Kodu Olmadan Ürün Bazlı Patojen, Zararlı ve Faydalı Bakteri Atlası (POST /v1/agridna/pathogen |
| 30 | `astrovector_asteroid_mining_flyby` | [AstroVector #2] NASA JPL Dünya'ya Yaklaşan Asteroitler (Apophis 2029) & Platin/Metalik Göktaşı Madenciliği Mo |
| 31 | `astrovector_earth_twin_radar` | [AstroVector #1] 6.476 Resmi NASA Ötegezegeni İçinde Dünya İkizi (ESI) & Sıvı Su Yaşanabilirlik Radarı (POST / |
| 32 | `astrovector_exoplanet_star_atlas` | [AstroVector #3] Birleşik NASA Ötegezegen, JPL Göktaşı & Yıldız Spektrum Atlası (float32 • Zero-Hallucination) |
| 33 | `biosphere_conservation_endemic_radar` | [BioSphere #2] IUCN Nesli Tehlikedeki Hayvanlar, Endemik Bitkiler & Zehirli Bitki/Mantar Radarı (POST /v1/bios |
| 34 | `biosphere_marine_hazard_radar` | [BioSphere #1] WoRMS Deniz Canlıları, İstilacı Balon/Aslan Balığı Toksin & Koruma Radarı (POST /v1/biosphere/m |
| 35 | `biosphere_species_atlas` | [BioSphere #3] 4.000+ Deniz, Hayvan & Kew/USDA Bitki Taksonomi Atlası (float32 • Zero-Hallucination) (POST /v1 |
| 36 | `biovector_clinical_explorer` | [BioVector #3] DNA Kodu Olmadan Karyotip (47,XYY / 47,XXY / 45,X), Sendrom ve Klinik Gen Araştırma Motoru (POS |
| 37 | `chemcore_element_atlas` | [ChemCore #1] 118 IUPAC Periyodik Element & Tam Hassasiyetli (float32) Özellik Atlası (POST /v1/chemcore/eleme |
| 38 | `chemcore_openpharma_radar` | [OpenPharma #3] %100 Doğrulanmış FDA Açık İlaç Formülasyonu, Alerjen & İlaç Çarpışma Radarı (Zero-Hallucinatio |
| 39 | `chemcore_reaction_simulator` | [ChemCore #2] Ne İle Ne Birleşirse Ne Olur? Deterministik Molekül & Zehirli Gaz Güvenlik Simülatörü (POST /v1/ |
| 40 | `geovector_critical_tech_radar` | [GeoVector #2] USGS Kritik EV Batarya, Güneş Paneli, Yarı İletken & Stratejik Bor/Nadir Toprak Maden Radarı (P |
| 41 | `geovector_field_identifier` | [GeoVector #1] Arazide Taş & Cevher Tanıma Motoru (Mohs Sertliği + Çizgi Rengi + Mıknatıslanma) (POST /v1/geov |
| 42 | `geovector_mineral_atlas` | [GeoVector #3] 3.000+ Resmi IMA Dünya Minerali, Kimyasal Formül & Kristal Sistemi Atlası (float32) (POST /v1/g |
| 43 | `infracore_infrastructure_atlas` | [InfraCore #3] 1.200+ İnşaat, Tünel, Ray, Asfalt, Boru, Kablo & Deprem Malzeme Atlası (Sub-5ms GIN + float32)  |
| 44 | `infracore_mega_project_specifier` | [InfraCore #1] 10 Disiplinli Mega-Altyapı (Deniz Altı Tünel, YHT Ray, Otoyol/Köprü, Fiber, Su, Doğalgaz, Kanal |
| 45 | `infracore_seismic_durability_calculator` | [InfraCore #2] Deterministik Barlow Boru Et Kalınlığı, Deniz Altı Tünel Basıncı & TBDY 2018 Deprem/Zemin Hesap |
| 46 | `matvector_crystal_formula_atlas` | [MatVector #3] 10.000+ ABD Enerji Bakanlığı (DOE/LBNL) İnorganik Bileşik, Batarya & Perovskit DNA Atlası (floa |
| 47 | `matvector_engineering_selector` | [MatVector #1] Yüksek Isı (300°C–3000°C), Kurşunsuz (RoHS), Düşük Maliyet & İletkenlik Mühendislik Malzeme Seç |
| 48 | `matvector_superalloy_steel_radar` | [MatVector #2] Savunma, Havacılık & Otomotiv Süper Çelik / Alaşım Akma Dayanımı (MPa) & Metalik Cam Radarı (PO |
| 49 | `purelabel_food_ecode_radar` | [PureLabel #2] Gıda E-Kodu, AB Yasaklı Katkı (E171), Çocuk Hiperaktivite Boyası & Vegan Radarı (POST /v1/purel |
| 50 | `purelabel_inci_label_scanner` | [PureLabel #1] Şampuan, Krem, Güneş Koruyucu & Bebek Ürünü INCI Etiket Zehir/Hormon Bozucu/Sivilce Tarayıcı (0 |
| 51 | `purelabel_ingredient_atlas` | [PureLabel #3] 23.000+ Resmi EU CosIng Kozmetik INCI & EFSA Katkı Maddesi Atlası (float32 • Zero-Hallucination |
| 52 | `scholarcore_discipline_landmark_atlas` | [ScholarCore #3] 19-Department Seminal & Modern Breakthrough Literature Atlas (Sub-5ms GIN) (POST /v1/scholarc |
| 53 | `scholarcore_doi_citation_auditor` | [ScholarCore #2] Zero-Hallucination Fake Citation / DOI Detector & Instant APA 7, IEEE, MLA 9 & BibTeX Formatt |
| 54 | `scholarcore_semantic_paper_finder` | [ScholarCore #1] 19-Faculty Semantic Academic Paper & Legal Free Open-Access PDF Finder (Sub-5ms GIN + 768-d f |

- **OpenAPI / Swagger (73 Endpoints):** https://api.karanfillabs.com/docs
- **AI Discovery:** https://karanfillabs.com/llms.txt
- **License:** MIT
