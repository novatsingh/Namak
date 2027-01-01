## Namak 0.28.0

Add a locked build policy for reviewed dependencies, stronger native build settings, and reproducible Rust agreement and performance checks.

Download **Namak-0.28.0.zip**, extract the folder and run `python3 namak.py --version` or `py -3 namak.py --version` on Windows. Python 3.11 or newer is required. The VS Code extension is also available separately.

Check the source archive with `gh attestation verify Namak-0.28.0.zip --repo novatsingh/Namak`. Use the same command with the VSIX filename for the extension.

[Safety guide](https://github.com/novatsingh/Namak/blob/v0.28.0/docs/safety.md) · [Performance and correctness](https://github.com/novatsingh/Namak/blob/v0.28.0/docs/performance.md)

These are compiler previews. Use trusted projects and review changes before deploying. The safety checks cover defined features and do not guarantee memory safety or eliminate application bugs.

## Folio previews

The attached Android APK, Windows x64 and macOS Universal archives, iOS Simulator archive and standalone browser app were built using strict mode with storage enabled. Check the release attestations before use. The APK uses a test certificate and a new application ID. Desktop platform certificates are separate from GitHub build attestations. Windows is unsigned and macOS uses an ad hoc signature.
