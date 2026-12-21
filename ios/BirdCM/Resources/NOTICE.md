# Notices: models and data

BirdCM's code is MIT. Desktop models are downloaded (see `models.toml`), never committed, and each keeps its own licence.

| File | What | Licence / terms |
|---|---|---|
| `bioclip-2.5-vith14-visual-int8.safetensors` | BioCLIP 2.5 image tower, rounded to int8 ([imageomics/bioclip-2.5-vith14](https://huggingface.co/imageomics/bioclip-2.5-vith14)) | MIT; please cite BioCLIP 2.5 |
| `bioclip-2.5-vith14-avilist-2026-names.npz` | 11,172 AviList v2026 species as text vectors | AviList: CC BY 4.0 (AviList Core Team. 2026. AviList: The Global Avian Checklist, v2026. https://doi.org/10.2173/avilist.v2026); TreeOfLife-200M vectors CC0 |
| `owlv2-base-patch16-ensemble-int8.safetensors` | OWLv2 detector, int8 ([google/owlv2-base-patch16-ensemble](https://huggingface.co/google/owlv2-base-patch16-ensemble)) | Apache-2.0 |
| `parts.safetensors`, `flight.safetensors` | Eye/beak and flight heads (bioclip-bird-heads) | **Non-commercial use only** (trained on CUB-200-2011 and CC BY-NC photos) |
| `clear.safetensors` | "Is there a clear bird" gate (bioclip-bird-heads) | Trained only on CC BY and CC0 photos; CC BY asks for attribution: the photo list with attributions is `clear-training-photos.csv`, published with the weights. No non-commercial restriction on our reading |
| `aesthetic.safetensors` | Whole-photo aesthetic head on BioCLIP block 15 | Fitted on EVA scores (CC0). The EVA images come from AVA / dpchallenge.com and stay the photographers' copyright; **their licence for this use is not established** — treat as personal / research use until settled (`AESTHETIC-WEIGHTS-LICENSE.md`) |
| `BirdNET+_Geomodel_V3.0.4_Global_14K_FP32.onnx` | Location prior, BirdNET+ geo model 3.0.4 (birdnet-team/geomodel release v3.0.4), downloaded from that release, never committed | The geomodel repository's `LICENSE-MODELS.md` (https://github.com/birdnet-team/geomodel/blob/main/LICENSE-MODELS.md, read 2026-11-17 on `main`) says **Apache-2.0** for model weights and label files. The `birdnet` pip package README (https://github.com/birdnet-team/birdnet) says its models are **CC BY-NC-SA 4.0**. We download the release file directly and do not use the pip package; the two statements conflict and the owner should decide which to rely on. Please cite BirdNET |
| `engine/birdcm/data/avilist-birdnet-geo3.csv` (in this repository) | AviList row -> geo model output index, derived from gardener's `avilist_map.csv` and the model's label order | Index numbers only |
| `engine/birdcm/data/countries.csv`, `regions.csv` (in this repository) | Representative points and Chinese / English names of countries and US / CA / CN first-level divisions | Hand-entered approximate points (±1–2°), MIT with the code |
| `rarity-us-ca-cn.sqlite` | GBIF record counts per region and month, tiered, and IUCN categories (bioclip-bird `distill/rarity_pack.py`) | GBIF.org occurrence data, accessed 2026-11-17 — cite "GBIF.org (17 November 2026) GBIF Occurrence Download / search API". IUCN: "IUCN (2026). The IUCN Red List of Threatened Species. Version 2026-1. https://doi.org/10.15468/0qnb58", the checklist dataset published through GBIF, CC BY 4.0; in this app the categories come from the repository's `engine/birdcm/data/iucn.csv` (see `Models/rarity-global.sqlite` below) |
| Map tiles (not shipped) | Shown only in the map dialog, loaded from tile.openstreetmap.org when it is opened | © OpenStreetMap contributors, ODbL; attribution shown on the map; OSM tile usage policy (no prefetching) |
| `engine/birdcm/data/zh-names.csv` (in this repository) | Chinese bird names (simplified, and traditional where the source has one) for 11,113 of 11,172 AviList v2026 species; `source` column per row | 11,111 rows from the "Chinese" / "Chinese (Traditional)" columns of the IOC World Bird List Multilingual Version v15.2 (`Multiling IOC 15.2.xlsx`, https://www.worldbirdnames.org/new/ioc-lists/master-list-2/, downloaded 2026-11-17, sha256 fb130d0d…5d82). The site states: "IOC World Bird List v15.2 by Frank Gill, David Donsker & Pamela Rasmussen (Eds) is licensed under a Creative Commons Attribution 3.0 Unported License." (http://creativecommons.org/licenses/by/3.0/). Cite: Gill F, D Donsker & P Rasmussen (Eds). 2026. IOC World Bird List (v15.2). doi 10.14344/IOC.ML.15.2. Multilingual list compiled by Peter Kovalik; its Chinese names are credited to Zheng Guangmei (Ed.) 2021, *A Checklist on the Classification and Distribution of the Birds of the World* (2nd ed., Science Press); Jian Mei 2023; China Bird Report Editors 2022, *The CBR Checklist of Birds of China* v10.0; Zheng Zuoxin 2002, 世界鸟类名称 (2nd ed.); traditional names: Juan Ching-Sung 2017, *World Traditional Chinese Bird List* (Wild Bird Society of Taipei). The spreadsheet itself has no separate licence line for these columns: we rely on the site-wide CC BY 3.0 statement. 2 rows from Wikidata labels (https://www.wikidata.org/wiki/Wikidata:Licensing: "All data in Wikidata has a CC0 license."). Matched by scientific name, then by identical English name for genus transfers, plus 6 reviewed lumps where AviList's broader species takes the IOC name of a lumped constituent (4 by identical English name; *Porphyrio porphyrio* 紫水鸡 and *Taeniopygia guttata* 斑胸草雀 by judgement: the taxon seen in China / the US); *Butorides striata* left empty and *B. virescens* from Wikidata because the IOC names look swapped; 59 species (mostly 2025–26 splits) have no name and show English |
| `engine/birdcm/data/region-grid.csv` (in this repository) | Points covering each country and first-level division of the place list, for reading the location prior over a whole region | Derived from Natural Earth 1:50m cultural vectors v5.1.1 (admin 0 countries, admin 1 states/provinces), public domain (https://www.naturalearthdata.com/about/terms-of-use/); built by `engine/tools/build_region_grid.py` |

The iOS Round 3 build uses the global table described below; desktop table selection is separate.

## Native iOS application (`ios/`)

The native app's code is MIT. Its downloaded `mobile-v0` BioCLIP 2.5 Core ML tower uses 8-bit weights (MIT),
`Detector.mlpackage` is D-FINE nano (Apache-2.0), and `Heads.mlpackage` uses the same eye/beak and flight weights
listed above: **non-commercial use only**, disclosed in the app's About screen. Models are bundled in Round 3 and never committed.
The app bundles the Chinese-name table with the IOC v15.2 CC BY 3.0 attribution above, and the clear gate's small
linear parameters together with `clear-training-photos.csv` and `CLEAR-WEIGHTS-LICENSE.md`.
BirdNET runs the original SHA-checked FP32 ONNX weights using an exported fixed graph and Apple's Accelerate;
this does not change the conflicting licence statements recorded above. GBIF/IUCN attribution is also in About;
`-hideIUCN YES` disables IUCN display. The IUCN categories in the bundled table are written from `engine/birdcm/data/iucn.csv`
(CC BY 4.0) at build time; `BIRDCM_BUNDLE_IUCN=0` ships none. The open global rarity table is supplied by a local path at build time, pinned by SHA256 in
`ios/tools/fetch_models.py`; development keeps a `-rarityPath` override.
Only verified CC0 iNaturalist images (including a resized derivative) are in `ios/Tests/Fixtures`; their sources,
attributions and original hashes are recorded in `photos.json`. No owner's photographs are included.


## Natural Earth boundaries (iOS Round 2)

`boundaries.json` is copied without changes from BirdCM impl efec7dbf4b0c0f4b1122219bbc75f71d5370b58e, engine/birdcm/data/boundaries.json. Derived from Natural Earth country/admin-1 outlines; Natural Earth data is public domain: https://www.naturalearthdata.com/about/terms-of-use/. Used locally for point membership, including the desktop's 0.15-degree coastal tolerance. It is a simplified reference, not a legal boundary authority.

## Round 3: files inside the iOS installation

The iOS app now bundles models, compiled on the build machine. No models are committed to Git.
`ios/tools/model-assets.json` pins every published source file and SHA256. `Models/integrity.json`
is generated from the actual compiled resources; launch checks it without copying files from the bundle.

| Bundled file(s) | Licence and attribution |
|---|---|
| `Models/BioCLIP.mlmodelc/**` | BioCLIP 2.5 int8, MIT, Imageomics; compiled from the mobile-v0 release |
| `Models/Detector.mlmodelc/**` | D-FINE nano, Apache-2.0; compiled from mobile-v0 |
| `Models/Heads.mlmodelc/**` | Eye/beak and flight heads, non-commercial only; CUB-200-2011 and CC BY-NC training sources |
| `Models/names.f16`, `Models/names.tsv` | TreeOfLife-200M text vectors CC0; AviList Core Team (2026), AviList v2026, CC BY 4.0, doi:10.2173/avilist.v2026 |
| `Models/BirdNET+_Geomodel_V3.0.4_Global_14K_FP32.onnx` | Direct official v3.0.4 release. Both conflicting licence statements above remain unresolved: geomodel LICENSE-MODELS.md Apache-2.0; birdnet README CC BY-NC-SA 4.0. Cite BirdNET |
| `geo-graph.json`, `avilist-birdnet-geo3.json` | Exported fixed graph/index mapping for those BirdNET weights; same unresolved model statements |
| `clear.json`, `CLEAR-WEIGHTS-LICENSE.md`, `clear-training-photos.csv` | Clear linear weights derived from CC BY / CC0 training photos; complete attribution and weight licence travel with the app |
| `Models/rarity-global.sqlite` | The open global table (`rarity-global-open.sqlite`, bioclip-bird release v0.1.0): only GBIF occurrences whose licence is CC0 1.0 or CC BY 4.0, queried 2026-11-20 through the GBIF.org occurrence search API. Attribution: GBIF.org and the data publishers listed in the table's `sources` table and in `gbif-sources.csv` (published with the table); terms in `Models/rarity-DATA-LICENSE.md`. The compilation is CC BY 4.0, the CC0 records keep their dedication. Counts are reports, not abundance; neither GBIF nor the publishers endorse this app. A `cn_protected` table (国家重点保护野生动物名录 2021, birds, from `engine/birdcm/data/cn_protected_birds.tsv`) is added at build time. IUCN categories: IUCN (2026). The IUCN Red List of Threatened Species. Version 2026-1. https://www.iucnredlist.org. Downloaded on 2026-07-28. https://doi.org/10.15468/0qnb58 — the checklist dataset published through GBIF, **CC BY 4.0** (https://creativecommons.org/licenses/by/4.0/legalcode). Modified: birds only, the global category code only, scientific names matched to AviList v2026 (exact, reviewed synonym, genus transfer or spelling; 575 of 11,172 species unmatched and shown without a category); written into the table's `species.iucn` column from the repository's `engine/birdcm/data/iucn.csv` at build time (`iucn-LICENSE.md` beside it has the full notice). IUCN and GBIF do not endorse this app. `BIRDCM_BUNDLE_IUCN=0` ships no IUCN value. Natural Earth shapes public domain |
| `zh-names.json` | IOC World Bird List v15.2, Gill, Donsker & Rasmussen (Eds), doi:10.14344/IOC.ML.15.2, CC BY 3.0; multilingual compilation Peter Kovalik, detailed Chinese credits above. Wikidata fallback CC0 |
| `species-map.json` | Derived from the repository's `data/species-map.sqlite` by `ios/tools/build_species_map.py` (match state, Wikidata QID and note, zh/en Wikipedia article titles, Commons file name, accepted iNaturalist id and GBIF key): Wikidata CC0; GBIF Backbone Taxonomy CC BY 4.0, GBIF Secretariat, doi:10.15468/39omei, accessed 2026-11-18; iNaturalist ids (facts only) |
| Wikipedia summaries and Wikimedia Commons images (not shipped; fetched on demand when a species page opens, while 在线物种资料 is on; cached in the app's Caches folder, at most 200 MiB) | Wikipedia text CC BY-SA 4.0, Wikipedia contributors, shown with title, link, history and revision; each Commons file under its own licence, checked per file (CC0 / CC BY / CC BY-SA with a version; CC BY-NC labelled NC; ND, unknown, public domain without a verified basis refused), author and licence shown under the image. Only the species' article titles, QID and Commons file name are sent, never photos, places or typed text |
| iNaturalist taxon default photos (not shipped; small thumbnails fetched at runtime for species lists, while 在线物种资料 is on and its notice was seen; cached in the same Caches folder, within the same 200 MiB, cleared by 删除网络缓存) | Each photo under its own licence as reported by the iNaturalist API (`license_code`): CC0, CC BY, CC BY-SA, CC BY-NC and CC BY-NC-SA shown (NC labelled); ND and all rights reserved refused. Author and licence on long press with a link to the taxon page. Only the species' iNaturalist taxon ids (from species-map.json, accepted matches only) are sent to api.inaturalist.org, then the photo is downloaded from inaturalist-open-data.s3.amazonaws.com; never photos, places or typed text. Reference pictures only, never used in records or stats |
| `countries.json`, `regions.json` | Hand-entered representative locations and translations, MIT |
| `region-grid.json`, `boundaries.json` | Natural Earth 1:50m v5.1.1, public domain, https://www.naturalearthdata.com/about/terms-of-use/ |
| `Models/*.source-sha`, `Models/integrity.json`, `Models/iucn-build-flag` | Generated build metadata, MIT with BirdCM code |
| `Localizable.xcstrings`, `PrivacyInfo.xcprivacy`, `NOTICE.md`, app icons / executable | BirdCM code, translations, metadata and generated icon, MIT |

Apple MapKit search/tiles are provided by Apple at runtime; their native attribution is preserved.
Test photos remain CC0-only and are not resources of the Release app. No owner photographs are used.
