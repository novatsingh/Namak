# Package a shared UI

Start with [Folio](../examples/ui/folio.namak) or the [counter tutorial](ui.md). The compiler emits C++17 and links the platform host. Apps use platform widgets. Each host stores its own state. No Python installation is required to run the compiled apps.

Use Python 3.11+ to build. Set a unique dotted `--app-id` and `--title` for your own apps. The default is based on the source filename. Each output must be new.

## Android

[Install the preview APK or build your own](android.md). It includes ARM64 and x86-64. This is the recommended way to test on a phone.

## Windows

Use the Visual Studio x64 Native Tools command prompt with MSVC, the C++ desktop workload and Windows SDK installed.

```bat
py -3 namak.py build examples/ui/folio.namak --windows -o Folio.exe
```

The release ZIP contains a portable, unsigned x64 executable. Extract it before opening. The host uses Win32 controls and writes state under the application ID in local application data.

## macOS

Use a Mac with Xcode selected.

```sh
python3 namak.py build examples/ui/folio.namak --macos -o Folio.app
```

The macOS 12+ AppKit bundle contains arm64 and x86_64 slices. Its ad hoc signature is for local testing. The download has no Developer ID or notarization and macOS may block it. Build locally if needed.

## iOS and iPadOS

Build on macOS with Xcode and an installed iOS Simulator runtime. Boot a simulator before installing. The simulator build matches the CPU of the build host.

```sh
python3 namak.py build examples/ui/folio.namak --ios -o Folio.app
xcrun simctl install booted Folio.app
xcrun simctl launch booted org.namak.folio
```

Use `--ios-device -o device/Folio.app` to compile an ARM64 device bundle for iOS 16+. This is an unprovisioned development output. A physical iPhone or iPad needs Apple signing and a valid provisioning profile. The public ZIP runs only in Simulator. There is no signed IPA, TestFlight upload or App Store distribution.

## Scope

These first targets support the small [Namak UI](ui.md) subset. Layout, fonts and accessibility depend on the platform. The supplied host uses a fixed theme. The Windows and Apple checks launch the packaged application and trigger the first button in a test session isolated from saved progress. Android tests cover additional actions and persistence. No store submission is part of these builds.
