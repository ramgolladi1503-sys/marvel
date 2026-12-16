# Spatial coverage

This inventory links every source event to its declared legacy assets, held
artwork and available spatial studies. Links alone do not establish complete
visual staging, timeline fidelity, rights or approval. Proposed geography links
are distinguished from declared event links. Archived artwork is excluded
from held artwork counts.

| Measure | Count |
| --- | ---: |
| Source events | 2139 |
| Events with a proposed legacy primary asset | 549 |
| Proposed primary assets with a declared event link | 121 |
| Events with a partial scene study | 10 |
| Events linked to a spatial study | 11 |
| Events with held artwork | 812 |
| Spatial studies | 10 |
| Legacy GLBs passing structural audit | 86 / 86 |
| Approved events | 0 |

See [event records](SPATIAL_COVERAGE.json) and the
[spatial review hub](../../spatial/index.html). The hub records each study's
limitations and browser evidence. The cinematic atlas carries the proposed
2D composition and timing links.

## Run and migration

From the production root run `python3 spatial/build_coverage.py` after
updating the spatial manifest or held art map. Run
`python3 spatial/build_coverage.py --check` in validation. This adds
review-only indexes. Existing asset files and production behavior are unchanged.
No founder approval or publication is implied.
