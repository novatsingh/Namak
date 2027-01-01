# Build a browser app

The web target compiles control flow, calls and integer arithmetic from Namak directly into WebAssembly. A JavaScript host handles strings, JSON, browser events, storage and HTTP. You need Python 3.11+ to build. The HTML runs without Python, Node or a server. On Windows, use `py -3` in place of `python3`.

## Start small

```sh
python3 namak.py build examples/hello.namak --web -o hello-web
```

Open `hello-web/index.html` in a modern browser. The greeting and Fibonacci result **6765** come from the compiled code. The HTML embeds the module and its literal table. The separate `app.wasm` is for inspection and needs the corresponding host imports and literals. Each build requires a fresh output directory.

## Run Inkpad

```sh
python3 namak.py build examples/web/notes.namak --web --template examples/web/index.html -o inkpad-web
```

Open `inkpad-web/index.html` directly to try offline mode. It keeps up to 50 notes in this browser. File URL storage varies by browser. If local storage is blocked, notes last only for the current page session.

To use SQLite instead, run this from the repository and visit [the local server](http://127.0.0.1:8080/).

```sh
python3 namak.py run examples/notes.namak 8080 inkpad-web/index.html
```

The [frontend](../examples/web/notes.namak) now calls the [notes API](../examples/notes.namak). The service stores notes in `notes.db` and shows the most recent 50. The two stores are independent. Serving the example over HTTP requires the API on the same origin. The development server has no authentication and binds only to loopback.

## Build your own

A trusted [HTML template](../examples/web/index.html) supplies the layout and element IDs. End the document with a lowercase `</body>` tag. Use the default template for `print` output. The compiler embeds the script at the end of the body.

```rust
fn greet(name: str) -> str {
    set_text("message", "Hello " + trim(name));
    return "";
}

fn main() {
    on_input("name", greet);
}
```

Use an input with ID `name` and a paragraph with ID `message`. Define each callback before registering it. The browser ignores its return value.

| API | Behavior |
| --- | --- |
| `on_click(id, fn)`, `on_input(id, fn)` | Receive the element value as a string |
| `value(id)`, `set_value(id, s)`, `enabled(id, bool)` | Read, write or enable a form field |
| `set_text(id, s)`, `set_list(id, strings)` | Replace text or create list items as plain text |
| `recall(key)`, `remember(key, value)` | Read or store a string. Missing keys return empty text |
| `connected()` | True when served over HTTP(S). This does not probe the server |
| `web_get(path, fn)`, `web_post(path, body, fn)` | Send a same-origin request. Callback receives response text or empty text on failure |

## Current limits

The first web target supports functions, `u64`, booleans, strings, JSON, branches, numeric ranges and while loops. JSON integers must be within JavaScript's safe integer range. Namak arithmetic uses full 64-bit wrapping values. Browser text operations follow JavaScript Unicode rules. Use bounded computations since handlers run synchronously and temporary values live until each callback returns.

Floating-point programs, structs, native arrays, files, SQLite and worker tasks are outside this target. Use the hosted backend for services. Use only trusted source and templates.

## Tests

Run `python3 tests/test22.py` to compile fixtures and execute them when Node is installed. To test the UI, install Playwright in a virtual environment, run `python3 -m playwright install chromium` and then `python3 tests/browser.py`. Set `CHROME_BIN` to use an existing Chrome executable.
