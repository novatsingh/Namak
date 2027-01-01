# Namak roadmap

[Current release · 0.31.0](https://github.com/novatsingh/Namak/releases/tag/v0.31.0) · [Open issues](https://github.com/novatsingh/Namak/issues)

These are proposed next steps. Dates and release numbers are open.

- [x] Add checked arithmetic and structured diagnostics.
- [x] Restrict mutable array aliases, host capabilities and imported modules in strict mode.
- [x] Compare unsigned arithmetic with Rust and benchmark standard and strict builds.
- [x] Extend ownership analysis to mutable JSON containers.
- [ ] Obtain an independent review of the compiler and restricted worker.
- [x] Check strict task ownership and worker effects across helpers.
- [x] Add a portable WebAssembly console worker with explicit imports and execution budgets.
- [ ] Extend lifetime analysis beyond lexical scopes and formally specify the supported subset.
- [ ] Investigate ASCII word counting and benchmark varied inputs.
- [ ] Measure a streaming line counter alongside the mapped implementation.
- [ ] Verify Folio persistence on physical ARM64 Android devices.

To help, [open a proposal](https://github.com/novatsingh/Namak/issues/new/choose) with one example, a target device and a way to verify the result. See [contributing](../CONTRIBUTING.md).
