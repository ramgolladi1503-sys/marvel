# Visual pre-production checkpoint

Disposition **HOLD**. This is a checkpoint, not founder approval. No final website
production or public deployment has begun in this checkpoint.

| Gate | Current evidence and remaining work |
| --- | --- |
| S0.1 | R15 source contracts are available. The required immutable R3 archive is missing at the path in `handoff/INPUTS.json`. `python3 handoff/prepare_inputs.py` exits with the missing/hash-mismatch error. Restore the exact archive and rerun the preparation command before asserting a complete input lock. |
| S0.2 | The existing 36 screen boards and 107 proposed edges remain available. Thirty-six additional responsive composition studies have scoped browser captures. They use held art or neutral states. Complete screen-specific spatial compositions and all live edge reviews remain open. |
| S0.3 | The source index contains 2,139 events and 6,417 required slots. The stored WebGL capture audit verifies 21 events and 63 frames. These are proposed studies, not approved panels. Separate 2D framing studies remain labeled as such. |
| S0.4 | The inherited 86 GLBs remain inventoried. Additional library, theatre and greenhouse studies have editable Blender files and GLBs. Library and greenhouse revisions include portable textures. The greenhouse has a static stylized figure. Exact location fidelity, animation and finished art remain open. |
| S0.5 | Three source-specific WebGL events support orbit, camera playback, object inspection and return across nine study revisions. Three camera positions per latest study have stored browser captures. Next shows an explicit unavailable-scene slate. This is partial choreography. Event-specific scene transitions and the full world-state coverage remain open. |
| S0.6 | The local production review links the event capture viewer and spatial study index. It remains a partial review package. |
| S0.7 | Stored hash checks, scoped Chrome/SwiftShader drawing, camera motion, object inspection and return passed. Sound audition and responsive composition checks passed within their stated scopes. These tests do not establish complete visual fidelity, rights, physical-device performance or complete transition coverage. |
| S0.8 | Founder approval pending. No panels or events are approved. The production lock remains open. |

## Evidence and reproduction

From the repository root run

```sh
python3 previs/audit_event_frames.py --check
python3 previs/audit_spatial_sequences.py
python3 -m unittest discover -s previs -p 'test_audit_event_frames.py'
python3 studies/build_index.py --check
python3 previs/check_event_review.py
python3 previs/check_event_review.py --studies
python3 cinematic/build_composition_index.py --check
python3 previs/check_event_review.py --compositions
python3 cinematic/check_sound_browser.py
```

Chrome and Node are required for browser checks. Set `CHROME_PATH` to the local
Chrome executable when needed. Browser tests use loopback and isolated profiles.
The nine additional spatial captures and their camera and draw evidence are in
`docs/preproduction/spatial-sequence-captures/`. They remain provisional. The
rendered library study has simplified character and architecture and falls short
of the supplied cinematic reference. The last scoped results are in `qa/WEBGL_REVIEW_SMOKE.json` and
`qa/SPATIAL_INTERACTION_SMOKE.json`. The capture audit describes stored evidence
only. It does not replay every stored scene.

Open the review locally with

```sh
python3 -m http.server 8767 --bind 127.0.0.1
```

Then open `http://127.0.0.1:8767/cinematic/production-review.html`. The spatial
study index links source records, model files and live studies through
`studies/index.html`.

## Next executable work

Restore and verify the immutable archive when available. Independently continue
source-specific spatial modeling and shot staging, starting with the unmodeled
action in `w14-s3` and `w61-s1`. Review the actual rendered surfaces and
character continuity against the source before promoting any study. Build the
next screen-specific responsive compositions and verify each declared edge
against actual destination content. Record source, asset, camera and capture
hashes per shot. The founder must review the complete package before sign-off.
