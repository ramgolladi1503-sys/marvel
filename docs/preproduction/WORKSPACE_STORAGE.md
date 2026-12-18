# Workspace storage report

Updated 2026-12-18 after cleanup. All cache files removed below had an exact SHA-256 match to an image tracked in the pushed Loreverse Git commit.

## Before cleanup

- Loreverse working checkout: about 14 GiB.
- Loreverse persistent checkpoints: about 183 MiB before this candidate wave.
- Codex generated-image cache: 2,240 PNGs, 5,554,375,762 bytes (about 5.17 GiB).
- The hash audit found 1,615 exact copies of images already tracked in the repository, totaling 4,009,173,407 logical bytes. Every source-cache path and matching Git path is listed in the [cleanup manifest](cleanup/generated-image-cache-dedup-20261218.json).
- The remaining 625 generated PNGs had no Git-tracked match. Their 1,545,202,355 bytes (about 1.44 GiB) were preserved.

## Cleanup result

The 1,615 verified duplicate files were removed from `~/.codex/generated_images` after commit `0a1acc63a4d43dfc4bda62840de3a378caf0a7d1` and its cleanup manifest were pushed to the project branch. The generated-image folder now contains 625 PNGs (1,545,202,355 bytes; about 1.44 GiB). A hash check confirms every preserved file matches the pre-cleanup manifest.

`df` reported about 12.3 GiB available before deletion and 13.1 GiB afterward, an increase of about 0.82 GiB. The filesystem-level gain is smaller than the sum of file sizes; logical bytes do not equal reclaimed APFS blocks.

## Protected data and cache checks

The project checkout, pushed image files, unique generated images, source data, and session history were not removed. Conda dry-runs found no unused packages, tarballs, or index caches. The Codex temp directory contained staging lock files and was left intact. Library caches were also left intact because active application use was not established.

This storage report is not a production readiness signal.

## Follow-up cleanup — 2026-12-18

After the storyboard package was committed and verified on GitHub at `25cdc63297af113c6da8fa71d5d96c616a8e7a11`, a fresh SHA-256 comparison found 19 additional generated PNGs that were byte-identical to PNGs in that pushed commit. Their source paths, hashes, committed matches, and byte counts are recorded in [the wave 2 cleanup manifest](cleanup/generated-image-cache-dedup-20261218-wave2.json). Those 19 exact duplicates (43,293,462 logical bytes) were removed. Verification confirmed all 19 committed matches still have the recorded hashes and all 19 cache paths are absent.

The cache now contains 628 PNGs totaling 1,552,382,955 logical bytes (about 1.45 GiB). The earlier scan counted 629 unmatched PNGs before deletion; one file-count discrepancy appeared while the active generation cache was changing. No additional files were removed. Current `df -h` reports about 4.4 GiB available, up from about 4.2 GiB before cleanup. The reclaimed APFS space may differ from logical file sizes.

The storyboard package checkpoint is pushed. This follow-up report and cleanup manifest are pending their own Git checkpoint.
