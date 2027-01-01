# Namak Lab

[Compiler](https://novatsingh.github.io/Namak/#code) · [Speech synthesis](https://novatsingh.github.io/Namak/#voice) · [Transcription](https://novatsingh.github.io/Namak/#listen) · [Folio](https://novatsingh.github.io/Namak/folio/)

The page runs the Namak parser and WebAssembly emitter inside a dedicated browser worker with Pyodide 0.27.7. Each run gets a fresh worker using strict checks and no host capability grants. Console examples can use integers, strings and JSON. The editor allows 8,000 characters, the console limits output and computation stops after four seconds once the compiler is ready. Use the local toolchain for filesystem, UI and service projects.

## Build a local copy

Start in the Namak repository with Python 3.12, curl and sibling checkouts named `namaktts` and `namakssr`. If needed, set `NAMAKTTS_DIR` and `NAMAKSSR_DIR` to their absolute paths.

```sh
python3 lab/build.py
python3 -m http.server --directory dist/lab 8000 --bind 127.0.0.1
```

Open [the local server](http://127.0.0.1:8000/). The build verifies the Pyodide distribution by SHA-256. The hosted workflow adds release screenshots to the output directory. See [the deployment steps](../.github/workflows/pages.yml) for the pinned speech inputs and screenshot URLs.

## Check changes

With Google Chrome available as `google-chrome`, install `playwright==1.55.0` in a virtual environment and run `python3 lab/check.py`. This starts a temporary static server, exercises the four programs, compares styles, uses a simulated microphone, checks small-screen layout and loads Folio. Add `--live` to send the public sample and a short text to the hosted service. A physical phone still needs separate testing.

## Speech service and privacy

[The Space](https://huggingface.co/spaces/novatsingh9/namak-lab) runs the CPU engines. [Service source](space/app.py) pins the dependencies from both projects by commit and verifies engine and model hashes. The optional spectrum viewer on the Space uses a GPU. Service changes are deployed separately from Pages.

The page sends text only after **Generate WAV** and audio only after **Transcribe**. The microphone stops at 29.5 seconds or when you leave the recording panel. Supported files depend on the browser decoder and must be at most 12 MiB and 30 seconds. Audio is converted to mono 16 kHz signed 16-bit PCM before sending. Avoid confidential content on this public service. The [offline TTS](https://github.com/novatsingh/NamakTTS/releases) and [offline SSR](https://github.com/novatsingh/NamakSSR/releases) apps process input locally.

If the free server is waking up, try again in a minute. The compiler, Folio and prepared WAV samples work independently of the speech service.
