## Namak 0.41.0

The optimizer recognizes adjacent counts over the same byte binding. Two different byte values share a scan, while repeated counts reuse one result. The intermediate representation records the decision. The scalar optimizer folds identity operations, and proven indices into immutable byte spans avoid repeated checks.

Extract Namak-0.41.0.zip and run `python3 namak.py --version` with Python 3.11 or newer. Windows users can use `py -3`. Verify the archive with `gh attestation verify Namak-0.41.0.zip --repo novatsingh/Namak`. The VS Code extension and Folio previews are separate downloads. The iOS bundle requires Simulator.
