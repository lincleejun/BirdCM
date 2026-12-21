<!-- Copied unchanged from bioclip-bird release/DATA-LICENSE.md (sha256 d1ff4f4513055b0ce945347d32018278a447808c643add5fe4362e39fa875247); published beside rarity-global-open.sqlite. -->

# Rarity data licences and attribution

This notice applies to **`rarity-global-open.sqlite`**, built by
`python3 -m distill.rarity_release --fetch --build`. The repository's MIT licence
covers code; it does not replace the licences of the accompanying data.
The older `rarity-global.sqlite`, `rarity-us-ca-cn.sqlite`, and the 0.5° grid
were collected without this licence filter and are **not** covered by this notice.

## GBIF occurrence counts

The open pack uses only occurrences whose interpreted GBIF `license` is
**CC0 1.0** or **CC BY 4.0**. CC BY-NC and missing/unknown licences are excluded.
Every region-month query requests a licence facet and checks that all returned
records have an allowed licence. Source dataset facets are collected in the
same request, and incomplete/truncated responses prevent the build.

Attribution: **GBIF.org and the data publishers listed in `gbif-sources.csv`**
(`docs/gbif-sources.csv` in the repository). Retain that CSV, including source
citations, DOI links and licence information, with redistributed packs. The
same source information is embedded in the SQLite `sources` table. Display a
link to this notice and the source list in an app's Data sources/About screen.
Retrieval dates and exact licence filters are in the pack's `meta` table and
`rarity-global-open.manifest.json`.

Each row links to the source dataset's full creator credits, copyright information
and recommended citation (`creator_credit_url`). Rows marked `linked-source` use
publisher/title/DOI citations with that credit link; rows marked `gbif-metadata`
retain the citation obtained from the full GBIF metadata. This follows the
linked-attribution mechanism in CC BY 4.0 section 3(a)(2). Preserve these links
when redistributing the pack, as well as the notices and CSV itself.

Changes: occurrence reports are aggregated by species, region and calendar
month across all years; names are matched to AviList 2026; GADM identifiers are
converted to ISO region identifiers; report shares are converted to local
rarity tiers. These counts measure reporting, **not population abundance**.
Source counts in the attribution list include records not identified to species;
those records do not enter the rarity denominators. Region-level source counts
overlap country and subdivision queries and must not be summed as unique records.

The compiled pack's copyrightable additions are available under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Underlying CC0 data
remain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
Do not impose additional restrictions on the CC-licensed material.
Dataset-level licences are recorded separately from the licences of the
individual occurrences actually used; they may differ.
GBIF documents its [record-by-record licence processing](https://data-blog.gbif.org/post/gbif-occurrence-license-processing/),
including mixed-licence sources such as iNaturalist. The filter applies to
the interpreted occurrence licence, not the licence of associated photographs.

GBIF's [data user agreement](https://www.gbif.org/terms/data-user) requires
acknowledging the original publishers and complying with their selected licences.
The [citation guidelines](https://www.gbif.org/citation-guidelines) explain
derived dataset DOIs for search-API results. This build includes individual
source citations; it does **not** claim to have registered a derived dataset DOI.

## IUCN categories

IUCN (2026). *The IUCN Red List of Threatened Species. Version 2026-1.*
https://www.iucnredlist.org. Downloaded by the GBIF checklist provider on
2026-07-28. https://doi.org/10.15468/0qnb58, accessed via GBIF.org.

Only scientific-name/category associations are included, reused from this
project's 2026-11-18 global pack and mapped to AviList names. Assessment prose,
distribution maps, photographs and logos are not included. This particular
[GBIF checklist](https://api.gbif.org/v1/dataset/19491596-35ae-4a91-9a98-85cf505f1bd3)
is licensed CC BY 4.0; its registry history records the change from CC BY-NC
to CC BY following consultation with IUCN on 2023-11-17. A copy of that registry
metadata is in `docs/data-licenses/iucn-gbif.json`.

Taxonomic mappings can differ between IUCN/GBIF and AviList; categories are
provided for information and do not constitute legal protection status.

## Names and region boundaries

- AviList Core Team. 2026. *AviList: The Global Avian Checklist, v2026.*
  https://doi.org/10.2173/avilist.v2026. CC BY 4.0. Names were matched by exact
  name, selected spelling aliases and unambiguous GBIF synonyms.
- [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/), version
  5.1.1, 1:50m admin-0/admin-1: public domain. Boundaries were converted to
  float32 rings; several small overseas regions use approximate rectangles.
  Chinese subdivision names are from Natural Earth/Wikidata (CC0).
- Country display names were obtained from macOS Foundation's localized region
  names (CLDR-derived). The Unicode licence notice is reproduced in
  `docs/data-licenses/UNICODE-LICENSE.txt`.

Licence texts are in `docs/data-licenses/` and accompany the release bundle.
Neither GBIF nor the source publishers endorse this application or guarantee
the accuracy or completeness of its results.
