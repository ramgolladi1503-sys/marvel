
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
