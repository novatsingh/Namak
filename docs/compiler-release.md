## Namak 0.40.0

Native builds can collect Clang profiles as well as GCC profiles. For a trusted, deterministic program, use `--cc best --train FILE` to compare both trained builds. The selector checks outputs and reports candidate timings. Default builds never run user programs for tuning.

Extract Namak-0.40.0.zip and run `python3 namak.py --version` with Python 3.11 or newer. Windows users can use `py -3`. Verify the archive with `gh attestation verify Namak-0.40.0.zip --repo novatsingh/Namak`. The VS Code extension and Folio previews are separate downloads. The iOS bundle requires Simulator.
