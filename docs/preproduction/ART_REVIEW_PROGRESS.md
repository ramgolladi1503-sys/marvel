# Held-art review progress

The current cinematic coverage index records 792 events with held artwork, 831 held image files and 1,347 events without indexed artwork. The art map also lists 3 indexed world studies and 22 archived superseded files. Archived files do not add event coverage.

The 2,376 proposed framing slots reuse source stills. Of 6,417 required slots, 4,041 remain unbuilt and zero are approved. Review notes and flag checks do not establish identity, story accuracy, rights or founder approval. Some earlier reviews used contact sheets. The private review notes retain their individual limitations.

From the production directory, run `../.venv/bin/python cinematic/validate_art_reviews.py` to check review-note linkage and count eligible pairs without notes. Add `--list-unreviewed` for the list. Run `../.venv/bin/python cinematic/coverage_audit.py --verify-hash` for source and image integrity. Review the actual images before any release decision.

The review-note validator checked 383 rows and found 371 unique event-image pairs, 831 eligible held pairs, 460 pairs without notes and 12 duplicate rows. These counts describe note linkage only.

The generated-study intake retains prompts, source IDs, hashes and inspection limitations. Tool-blocked scenes remain excluded. No final website production, public release, founder approval or rights clearance has been recorded.
