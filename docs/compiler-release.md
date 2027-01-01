## Namak 0.38.0

The compiler can export a pure unsigned decision function as a standalone C11 header with `emit --strict --header NAME`. Unsupported functions fail during export. Native arithmetic defaults remain unchanged. Use `--safe` to stop on unsigned overflow.

The compiler modules now have feature names. Update any private imports of the old numbered modules. The full Linux suite builds NamakZip and NamakSearch and checks them against independent implementations.

Extract Namak-0.38.0.zip and run `python3 namak.py --version` with Python 3.11 or newer. Windows users can use `py -3`. Verify the archive with `gh attestation verify Namak-0.38.0.zip --repo novatsingh/Namak`. The VS Code extension and Folio previews are separate downloads. The iOS bundle requires Simulator.
