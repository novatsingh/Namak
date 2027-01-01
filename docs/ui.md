# Namak UI

Write one screen in Namak. See the [platform guide](platforms.md) for Windows, macOS and iOS. The Android backend uses Android Views, and the browser backend emits a WebAssembly module and an HTML layout. Each platform stores its own state locally. The sample needs neither a network connection nor an account.

[Download Android APK](https://github.com/novatsingh/Namak/releases/download/v0.25.0/Folio.apk) · [Download browser app](https://github.com/novatsingh/Namak/releases/download/v0.25.0/Folio.html) · [Folio source](../examples/ui/folio.namak)

## First app

Save the following as `counter.namak`.

```rust
fn increment(step: str) -> str {
    var n = 0;
    if is_u64(ui_state()) { n = parse_u64(ui_state()); }
    return decimal(n + parse_u64(step));
}

fn main() {
    var value = "0";
    if is_u64(ui_state()) { value = ui_state(); }
    ui_title("Counter");
    ui_metric(value, "taps");
    ui_action("Add one", "1", increment);
}
```

Use Python 3.11+ for the web build and also install the [Android tools](android.md) for the APK.

```sh
python3 namak.py build counter.namak --web -o counter-web
python3 namak.py build counter.namak --android --app-id org.example.counter -o Counter.apk
```

Open `counter-web/index.html` or install `Counter.apk`. The UI layout is generated. No HTML template is required.

## Views and state

| Call | Behavior |
| --- | --- |
| `ui_state()` | Read the last saved string. Initially empty |
| `ui_title(text)` | Start a heading |
| `ui_metric(numberText, unit)` | Open a highlighted group with a large value |
| `ui_text(text)` | Show a plain text caption |
| `ui_progress(value, total)` | Show a progress bar up to a positive total |
| `ui_action(label, payload, handler)` | Close the group and insert a primary button |
| `ui_button(label, payload, handler)` | Insert a secondary button |

Define handlers before use. A handler takes a string payload and returns a new state string. After each tap, the host stores the result and rebuilds the view. Use branches in `main` to switch screens. See how Folio preserves the count while changing the goal and asks before clearing it.

Keep the shared subset to strings, booleans, unsigned integers, function calls, arithmetic, conditionals, numeric loops and supported UI functions. Use `decimal`, `is_u64`, `parse_u64`, `len`, `chars`, `min`, `max`, `contains`, `starts_with`, `ends_with` and string concatenation. Browser storage depends on browser settings. No automatic syncing or encryption is provided.
