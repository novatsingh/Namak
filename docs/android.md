# Native Android apps

[Download Folio](https://github.com/novatsingh/Namak/releases/download/v0.24.0/Folio.apk) on a 64-bit ARM or x86 Android device running Android 8.0 or newer. Open the APK to install it. This offline reading tracker requests no permissions. Tap **Add a page**, **Add 5 pages** or **Undo one page**. Close and reopen to resume. Use Session settings to switch between goals of 15, 30 and 50 pages or to reset the count.

## Build your own APK

Use Python 3.11+, JDK 17, Android SDK platform 35, Build Tools 35.0.0 and an Android NDK with LLVM (r27 or newer recommended). Put the JDK on PATH. Set `ANDROID_HOME` to the SDK and `ANDROID_NDK_HOME` to the specific NDK directory. From the project root run the following command. Use `py -3` on Windows.

```sh
python3 namak.py build examples/ui/folio.namak --android --app-id org.example.folio --title Folio -o Folio.apk
```

Choose an unused output path. The compiler lowers typed Namak functions to C++17, builds shared libraries for arm64-v8a and x86_64, connects them to Android Views through JNI, packages the resources and DEX, aligns the APK and verifies a temporary preview signature. The APK needs neither a Python runtime nor a browser.

The testing key is discarded. Rebuilding with the same application ID requires uninstalling the previous preview first, which removes its local data. Published previews use different application IDs per milestone so they can coexist. These are test builds. Store distribution and persistent release signing are outside this workflow.

## Programming model

The [sample](../examples/ui/folio.namak) builds a scrollable screen in `fn main()`. Use `ui_title(text)`, `ui_metric(value, unit)`, `ui_progress(current, goal)` and `ui_text(text)`. Register a primary or secondary action with `ui_action(label, payload, handler)` or `ui_button(label, payload, handler)`. Define the handler first with signature `fn change(payload: str) -> str`. The return value replaces the string read by `ui_state()`. The screen redraws and the host saves that string in app-private preferences.

Native UI programs support u64, bool, str, functions, numeric loops, branches, string concatenation and a subset of text helpers. Files, hosted Python APIs and browser calls are unavailable. Keep handlers short and use a positive progress goal. At most 512 controls can be rendered per screen.

The release workflow runs the native control tests then installs the exact APK on an API 35 x86-64 emulator. It drives the screen using the accessibility tree, checks changes after a forced restart and saves a screenshot. ARM64 compilation is separate from device testing.
