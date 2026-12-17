# Workspace storage report

Updated 2026-12-18. The local Data volume had approximately 15 GiB free at the start of this cleanup.

## Verified inventory

- Loreverse working checkout: about 14 GiB.
- Loreverse persistent checkpoints: about 183 MiB.
- Codex generated-image cache: 2,240 PNGs, 5,554,375,762 bytes (about 5.17 GiB).
- Exact SHA-256 duplicates of images already tracked in Git: 1,615 files, 4,009,173,407 bytes (about 3.73 GiB). Each source-cache path maps to a committed Git path in [the cleanup manifest](cleanup/generated-image-cache-dedup-20261218.json).
- Unique generated PNGs without a tracked Git match: 625 files, 1,545,202,355 bytes (about 1.44 GiB). These are preserved because they may contain unreviewed work.

## Cleanup boundary

The duplicate-cache removal is pending the cleanup manifest being committed and pushed. After that, only files whose SHA-256 matches a Git-tracked project image will be removed from the generated-image cache. The project checkout, checkpoint copies, unique generated images, source data, and session history remain untouched. Conda dry-runs found no unused packages, tarballs, or index caches. The Codex temp directory contains staging lock files, so it was not cleared. Library caches were left intact because active application use was not established.

This is a local storage maintenance report, not a production readiness signal.
