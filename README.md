# Loreverse · private cinematic pre-production

The current creative direction uses 2D circular-diorama artwork and
interactive editorial framing. The original 3D/WebGL studies remain in this
repository as historical, incomplete work.

From the repository root, run

```sh
python3 -m http.server 8767 --bind 127.0.0.1
```

Open http://127.0.0.1:8767/cinematic/review.html for the private storyboard review hub.
It links the atlas, screen studies, story cuts, panels, direction and sound.
The director desk, sound library, panel viewer and screen review are linked
from the review pages. The app contains spoilers and is intended for local
review. It is not a public authentication boundary.

The [WebGL event review](previs/event-review.html) links stored browser
captures to their live geometry studies. The [spatial study index](studies/index.html)
is an additional provisional spatial model. Neither constitutes visual approval.
Run `python3 previs/audit_event_frames.py --check` to verify stored hashes and
recorded draw evidence. Run `python3 previs/check_event_review.py` to replay a
scoped Chrome/SwiftShader smoke test. Set `CHROME_PATH` if Chrome is installed
elsewhere. These checks do not validate every scene or grant approval.


See [cinematic/README.md](cinematic/README.md) for rebuild and validation
commands, [current coverage](docs/preproduction/CINEMATIC_COVERAGE.json) and
[unresolved work](docs/preproduction/CINEMATIC_UNRESOLVED.md). Source handoff
instructions and work orders are in [handoff](handoff/README.md). Original
input archives remain outside Git.

**Status · HOLD.** Founder approval, source fidelity, distinct shots and rights
review remain open. The cropped frames are 2D proposals. The original 3D
requirements remain incomplete.

## Historical R7–R16 package

# Loreverse R7–R16 · working production package

**Private only.** Run `python3 serve.py` or `Open_Loreverse.command`; opens localhost. Python 3.9+ (3.13 tested for server), no npm dependencies. Chrome/Safari require WebGL2. Models are genuine GLBs; no image fallback. If browser WebGL fails, the application shows an explicit message. Local server gates data for the visitor flow but is not a public authorization system. Source files in this package contain spoilers.

Start with the Stark journey (14 shot stops); each title requires separate permission. Continue is explicit; use the projected + marker or Inspect story to reveal source/direction. Browse all 205 indexed titles. The first 80 models retain R5 checksums. Six new assets are procedural studies, not final cinematic assets. Audio samples are separate audition files, not part of the runtime. See `docs/PRODUCTION_BIBLE.md` and `docs/STORYBOARD.html` before modifying anything.

R7–R10 = draft production documents, R11 = partial pilot asset build, R12 = playable pilot blocking; R13–R16 not production-approved. All 2,139 source records remain preserved; only 549 have inherited primary geometry. The application uses neutral slates for unmapped events.

Rebuild registries and new props: `python3 source/build_preproduction.py` (requires numpy/trimesh), then `python3 source/build_states.py`, then `python3 source/build_audio.py`. Rebuild scripts regenerate registry/manifest status; do not run them over hand-authored revisions without a checkpoint. For QA run `python3 serve.py 8766 --no-open` in one terminal, then `python3 source/verify_pilot.py` and `python3 source/verify_state_and_entry.py` in another with Playwright/Chromium installed. On Linux software test used Xvfb :99 and SwiftShader. QA fixture is not a public runtime architecture. Native browser localhost navigation could not be verified under this environment's policy. All rights and visual quality remain unapproved.
