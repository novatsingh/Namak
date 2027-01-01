## Try a browser app built with Namak

Download **Namak-Inkpad.html** and open it in a modern browser. The file contains the WebAssembly and JavaScript needed for offline use. The separate Wasm file is for inspection.

**Namak-0.22.0.zip** contains the compiler, examples, Inkpad and VS Code extension. Use Python 3.11+ with SQLite to build another app or run the API.

```sh
python3 namak.py run examples/notes.namak 8080 Inkpad/index.html
```

Visit http://127.0.0.1:8080/ to save notes in SQLite. The offline and SQLite stores are independent.

[Browser guide and limits](https://github.com/novatsingh/namak/blob/v0.22.0/docs/web.md) · [API guide](https://github.com/novatsingh/namak/blob/v0.22.0/docs/services.md) · [Application guide](https://github.com/novatsingh/namak/blob/v0.22.0/docs/applications.md)
