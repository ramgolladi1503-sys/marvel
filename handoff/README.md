# Supplied handoff

These files preserve the supplied briefs, work orders and input hash manifest.
The original input ZIP archives are kept outside this repository. To verify and
extract the original reference packages, place the exact archives named in
`INPUTS.json` under `handoff/inputs/`, then run from the repository root.

```sh
python3 handoff/prepare_inputs.py --verify-only
python3 handoff/prepare_inputs.py
```

Extraction writes to `handoff/reference/` and refuses to overwrite differing
files. The active review application uses the versioned data under `data/`.
The source archives and any third-party rights remain subject to the owner's
original access and licensing terms.
