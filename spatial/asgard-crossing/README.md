
## Native 8K render

The CPU renderer can exhaust memory on this host at full frame size. Render
overlapping tiles and assemble them locally with Pillow. Set the checkpoint
path to a directory on the persistent volume.

    ../.venv/bin/python spatial/asgard-crossing/assemble_8k.py \
      --tiles ../checkpoints/asgard-8k-tiles-20261216 --blender blender

Completed tiles are resumable against the saved blend and render-script hashes.
Use `--assemble-only` to verify and assemble existing tiles. The result is a
geometric Cycles render. Tile denoising may leave subtle seams and requires
visual review. The output has no founder approval.

The first checkpoint's five tiles were adopted from a controlled earlier run
using `--adopt-controlled-run` after checking their source pin, coordinates,
dimensions and matching render logs. Their receipts record retrospective
provenance. Use this option only for a checkpoint whose origin you personally
verified. Ordinary resume requires matching tile receipts. Run the synthetic
receipt and grid checks with

    ../.venv/bin/python spatial/asgard-crossing/test_assemble_8k.py

## Render review

The assembled 7680 by 4800 Cycles image passed dimension, tile receipt and
output hash checks. A downsampled visual inspection found no obvious tile
seams. The architecture remains stylized and simplified. The color-managed
world produces a near-black background with dithering, so the exact solid
`#050811` background requirement remains open. Artistic approval is pending.
