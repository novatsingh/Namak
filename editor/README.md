# Namak for VS Code

Install the VSIX from the [same release as your compiler](https://github.com/novatsingh/Namak/releases) through **Extensions → Install from VSIX**.
In a trusted folder, set `namak.compiler` to the absolute path of `namak.py`.
If necessary, set `namak.python` to your Python executable. Open a `.namak`
file and save it. Source files are checked on save. The command palette
includes **Namak: Inspect Optimizer**, **Namak: Check Saved Program** and
**Namak: Build Saved Program**. This extension does not bundle a compiler.

Choose **strict** when building a new project. The extension asks which host operations to allow. Leave the selection empty for a pure program. Review and lock imported modules from the CLI first.
