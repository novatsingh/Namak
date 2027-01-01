# Namak Lab

[Compiler](https://novatsingh.github.io/Namak/#code) · [Speech synthesis](https://novatsingh.github.io/Namak/#voice) · [Transcription](https://novatsingh.github.io/Namak/#listen) · [Folio](https://novatsingh.github.io/Namak/folio/)

The page runs the Namak parser and WebAssembly emitter inside a dedicated browser worker with Pyodide 0.27.7. Each run gets a fresh worker using strict checks and no host capability grants. Console examples can use integers, strings and JSON. The editor allows 8,000 characters, the console limits output and computation stops after four seconds once the compiler is ready. Use the local toolchain for filesystem, UI and service projects.

The displayed engine version identifies the browser demo or hosted service. The Apps link identifies the separate offline build. A CLI or installer update can ship without changing the web engine.

## Try NamakTTS 0.8.1

Open [the voice demo](https://novatsingh.github.io/Namak/#voice). Choose one of 21 test scripts or enter up to 240 characters. Pick a style and press **Generate WAV**. The player shows the version reported by the service, processing time, total wait and audio duration. Save the result before changing the script or style. **Hear sample** and the blind comparison use the prepared train announcement.

The published throughput numbers describe the warm Linux benchmark. Each interactive request includes startup time. Download the [offline apps](https://github.com/novatsingh/NamakTTS/releases/latest) to run without the hosted server.

## Try NamakASR 2.4 Live

[Live dictation](https://novatsingh.github.io/Namak/#listen) runs locally with WebAssembly SIMD, a worker and an AudioWorklet. If the worklet cannot start, the page uses a local Web Audio callback with the same 16 kHz conversion. Choose **Live sample** to load the 70 MB checkpoint without granting microphone access. **Start live** captures microphone audio until you stop, switch tools or hide the page. **Stop live** commits the last phrase. Underlined words can change. The browser checks the model hash against the pinned release before decoding. The browser selects a SIMD dot-product module when supported and uses the standard SIMD reactor otherwise. The worker warms up on synthetic data before requesting the microphone and resets the stream. It coalesces pending draft requests and stops if more than eight seconds of audio accumulate.

### Recorded clips on NamakASR 2.3 Fast

[Transcribe English speech](https://novatsingh.github.io/Namak/#listen) from the sample, a recording or a file. You can also send a generated WAV up to 30 seconds to the preview with **Try in NamakASR**. Press **Transcribe** to submit the audio. The result includes the verified recognizer version. See the [2.3 comparison](https://github.com/novatsingh/NamakASR/blob/v2.3.0/docs/fast23.md) for the speed and accuracy trade-offs on Linux.

## Build a local copy

Start in the Namak repository with Python 3.12, curl and sibling checkouts named `namaktts` (0.8.1) and `namakasr` (2.4.1). If needed, set `NAMAKTTS_DIR` and `NAMAKASR_DIR` to their absolute paths.

```sh
python3 -m pip install ziglang==0.13.0
python3 lab/build.py
python3 -m http.server --directory dist/lab 8000 --bind 127.0.0.1
```

Open [the local server](http://127.0.0.1:8000/). The build verifies the Pyodide distribution by SHA-256. The hosted workflow adds release screenshots to the output directory. See [the deployment steps](../.github/workflows/pages.yml) for the pinned speech inputs and screenshot URLs.

## Check changes

With `google-chrome` or `chromium` available, install `playwright==1.55.0` in a virtual environment and run `python3 lab/check.py`. This starts a temporary static server, exercises the four programs, compares styles, uses a simulated microphone, checks small-screen layout and loads Folio. Add `--live` to send the public sample, one test script and a short phrase in two styles to the hosted service. A physical phone still needs separate testing.

## Speech service and privacy

[The Space](https://huggingface.co/spaces/novatsingh9/namak-lab) runs the CPU engines. [Service source](space/app.py) pins the dependencies from both projects by commit and verifies engine and model hashes. The optional spectrum viewer on the Space uses a GPU. Service changes are deployed separately from Pages.

The page sends text only after **Generate WAV** and audio only after **Transcribe**. For recorded clips, capture stops at 29.5 seconds or when you leave the recording panel. Supported files depend on the browser decoder and must be at most 12 MiB and 30 seconds. Audio is converted to mono 16 kHz signed 16-bit PCM before sending. Avoid confidential content on this public service. The [offline TTS](https://github.com/novatsingh/NamakTTS/releases) and [offline ASR](https://github.com/novatsingh/NamakASR/releases) apps process input locally.

If the free server is waking up, try again in a minute. The compiler, Folio, live dictation and prepared WAV samples work independently of the speech service.
