# Changelog

## 0.41.0

The optimizer recognizes adjacent counts over the same byte binding. Two different byte values share a scan, while repeated counts reuse one result. The intermediate representation records the decision. The scalar optimizer folds identity operations, and proven indices into immutable byte spans avoid repeated checks.

## 0.40.0

Native builds can collect Clang profiles as well as GCC profiles. For a trusted, deterministic program, use `--cc best --train FILE` to compare both trained builds. The selector checks outputs and reports candidate timings. Default builds never run user programs for tuning.

## 0.39.0

Portable Linux x86-64 builds now select AVX2 or AVX-512BW for byte counts and word boundaries when the CPU supports them. Older processors use the baseline loop. AArch64 builds with NEON use 16-byte vectors. See [CPU selection](docs/native-tools.md#cpu-selection) for controls and supported targets.

## 0.38.0

- Export standalone unsigned functions with `emit --header`.
- Group compiler internals by feature and update the browser bundle.
- Exercise both native applications in the full test suite and cover release and safe overflow behavior.

## 0.37.0

Add bounded bit lookahead, overlap-safe copies and repeating back-references. NamakZip 0.4 uses prefix comparisons and buffer operations. NamakSearch 0.4 adds streaming literal counts. See [the same-machine measurements](bench/native37/README.md).

## 0.36.0

Specialize explicitly typed generic functions before the normal type and permission checks.

## 0.35.0

Add bounded SIMD byte masks, common-prefix length, bit counting and unaligned little-endian loads.

## 0.34.0

Add parallel_sum, worker effect checks, CPU limits and sequentially consistent atomic counters. Build NamakZip and NamakSearch as pure Namak programs. Include independent verification and [same-machine measurements](bench/native34/README.md).

## 0.33.0

Add explicit integer widths, signed arithmetic, f32, shifts, rotation and packed scalar records.

## 0.32.0

Add native arguments, error status, reusable file buffers, directory traversal, byte search and binary output on Windows. See [native tools](docs/native-tools.md).

## 0.31.0

Add portable, fuel-metered WebAssembly isolation for Linux, Windows and macOS and a matched Rust benchmark.

## 0.30.0

Require exactly one await per task and check worker effects across helper calls in strict mode.

## 0.29.0

Track JSON moves, scoped loans, array transfers and arena handle lifetimes in strict mode.

## 0.28.0

Add a locked build policy for reviewed dependencies, stronger native build settings, and reproducible Rust agreement and performance checks.

## 0.27.0

Add strict ownership checks for managed array bindings and a resource-limited, capability-restricted runner for local console programs.

## 0.26.0

Add checked unsigned arithmetic, explicit wrapping operations and JSON diagnostics. The safe build checks unsigned operations by default.

## 0.25.0

Build shared UI programs as Windows executables, universal macOS bundles and iOS Simulator or unprovisioned ARM64 device bundles.

## 0.24.0

Share UI code across Android and the browser. Folio gains adjustable goals, session settings and a confirmation screen.

## 0.23.0

Generate signed Android preview APKs with ARM64 and x86-64 native libraries. Introduce typed UI actions, persisted state and the Folio reading tracker.

## 0.22.0

Compile a subset of Namak directly to WebAssembly. Build self-contained HTML with typed callbacks, DOM updates, local storage and same-origin requests. Includes Inkpad, a notes app that works offline and with the SQLite API.

## 0.21.0

Add HTTP clients, loopback JSON routes, background tasks and SQLite queries with positional parameters. Include a notes service and packaged client.

## 0.20.0

Added hosted UTF-8 string operations, mutable JSON lists and objects, file handling and portable application archives.

## 0.19.0

- Introduced the Namak CLI, `.namak` sources, import locks, runtime options and editor language ID.
- Preserved the 0.19.0 interpreter, C11 backend and four build modes.
- Added a compact test target and regression instructions.
