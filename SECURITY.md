# Security and support

Use the current preview for testing. Confirm the exact source revision and read [the safety guide](docs/safety.md) before working with sensitive material. No independent security audit or production support guarantee is claimed.

- Run trusted source and build tools in a clean directory. Verify the GitHub attestation on downloaded archives. Use a separate account or VM for untrusted projects.
- Choose `--strict` for new programs. Review each requested host permission, module source and lock change. Default compatibility builds retain unsigned wraparound.
- For limited console examples, [isolation](docs/isolation.md) supports Wasmtime on Windows, macOS and Linux, plus a Linux interpreter with libseccomp2. It has a smaller language surface. The normal interpreter, compiler, build scripts, editor and native binaries run with the caller's privileges.
- The included HTTP listener is for local development only. For a public service, use independently reviewed hosting with authentication, transport security, isolation, request limits and monitoring.
- The playground runs programs in the browser. The optional speech demos send submitted text or audio to a public service. Use offline releases with private information.

## Reporting

Use GitHub private vulnerability reporting for this repository when available. Otherwise open an issue requesting a private contact without sensitive details. Share the affected version, platform, observed behavior and a minimal sanitized example privately. Never attach credentials, real customer data, personal recordings or private signing keys.
