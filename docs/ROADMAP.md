# Namak roadmap

[Packaged compiler](https://github.com/novatsingh/Namak/releases/latest) · [Open issues](https://github.com/novatsingh/Namak/issues)

The next portability checks need real devices. Include CPU, OS and compiler flags when reporting results.

- [x] Add checked arithmetic and structured diagnostics.
- [x] Restrict mutable array aliases, host capabilities and imported modules in strict mode.
- [x] Compare unsigned arithmetic with Rust and benchmark standard and strict builds.
- [x] Extend ownership analysis to mutable JSON containers.
- [ ] Obtain an independent review of the compiler and restricted worker.
- [x] Check strict task ownership and worker effects across helpers.
- [x] Add a portable WebAssembly console worker with explicit imports and execution budgets.
- [ ] Extend lifetime analysis beyond lexical scopes and formally specify the supported subset.
- [x] Compare [word counting on repeated and varied inputs](../bench/cpu41/README.md) in portable and x86-64-v3 builds.
- [x] Measure a [streaming line counter alongside the mapped implementation](../bench/native34/README.md).
- [x] Add native CLI tools, explicit-width scalars and structured parallel reductions to the source preview.
- [ ] Test native tools on physical Windows and ARM64 systems and extend large-file streaming to more modes.
- [ ] Verify Folio persistence on physical ARM64 Android devices.

To help, [open a proposal](https://github.com/novatsingh/Namak/issues/new/choose) with one example, a target device and a way to verify the result. See [contributing](../CONTRIBUTING.md).
