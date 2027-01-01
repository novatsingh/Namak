## Namak 0.39.0

Portable Linux x86-64 builds now select AVX2 or AVX-512BW for byte counts and word boundaries when the CPU supports them. Older processors use the baseline loop. AArch64 builds with NEON use 16-byte vectors. See [CPU selection](docs/native-tools.md#cpu-selection) for controls and supported targets.

Extract Namak-0.39.0.zip and run `python3 namak.py --version` with Python 3.11 or newer. Windows users can use `py -3`. Verify the archive with `gh attestation verify Namak-0.39.0.zip --repo novatsingh/Namak`. The VS Code extension and Folio previews are separate downloads. The iOS bundle requires Simulator.
