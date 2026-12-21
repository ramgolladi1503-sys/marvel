# Loreverse Release 01 private review

From the repository root, start the local viewer.

```sh
python3 -m http.server 8767 --bind 127.0.0.1
```

Visit http://127.0.0.1:8767/LOREVERSE_RELEASE_01/ . Select a story path and open it explicitly. The viewer includes navigation, source references, held artwork, shot briefs and proposed direction. Story details may contain spoilers. Audio is silent until played. Camera previews animate crops of still images. Stop the server with Control-C.

## Review materials

- [Release index](release-index.json) contains ordered paths, event records and panel associations.
- [Artwork provenance](artwork-provenance.json), [new studies](new-artwork.json) and [distinct shots](shot-studies.json) retain hashes, prompts and review limits.
- [Generation holds](generation-holds.json) and [rejected art](rejected-artwork.json) preserve excluded work.
- [Study direction](study-direction.json) contains proposed reveal and sound cues.
- [Blocker register](BLOCKERS.md) records event-level next actions.
- [Contact sheets](contact-sheets/), [distinct-shot sheets](shot-contact-sheets/) and [composition evidence](composition-evidence/) support private review.
- [Progress journal](PROGRESS.md), [executive report](EXECUTIVE_REPORT.md) and [validation results](validation-results.json) record the checkpoint.

## Event anchors

The [anchor index](event-anchor-index.json) and [event queue](event-anchor-queue.json) distinguish locally reviewed central moments from unreviewed associations and holds. The viewer checks the index hash before displaying anchor labels. All anchors remain provisional.

## Reproduce validation

```sh
python3 LOREVERSE_RELEASE_01/validate_event_anchors.py
python3 LOREVERSE_RELEASE_01/validate_release.py
python3 LOREVERSE_RELEASE_01/build_contact_sheets.py --check
python3 LOREVERSE_RELEASE_01/build_shot_sheets.py --check
node LOREVERSE_RELEASE_01/validate_browser.mjs
```

Run `python3 LOREVERSE_RELEASE_01/record_validation.py` to repeat the checks and refresh validation-results.json. Browser checks require Node with WebSocket support and local Google Chrome. Set CHROME_PATH if needed.

After intentional release changes, preserve existing work before rebuilding generated files.

```sh
python3 LOREVERSE_RELEASE_01/build_release.py --write
python3 LOREVERSE_RELEASE_01/build_contact_sheets.py --write
python3 LOREVERSE_RELEASE_01/build_shot_sheets.py --write
python3 LOREVERSE_RELEASE_01/record_validation.py
```

Keep the repository layout intact because the package references existing sources and artwork. The new studies are visible only after enabling the private production study for the event. Held candidates, distinct shots and crops carry no founder approval or rights clearance. Keep this package private.
