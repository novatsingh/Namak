# Contributing to Namak

Try the [interactive demo](https://novatsingh.github.io/Namak/#code) or [install the current preview](https://github.com/novatsingh/Namak/releases/latest). Choose a [roadmap item](docs/ROADMAP.md) or [report a problem](https://github.com/novatsingh/Namak/issues/new/choose). Include the version, operating system, CPU or phone model, steps, expected result and what happened.

## Before a pull request

1. Fork this project and branch from `main`. Keep each patch focused on one behavior.
2. [Set up the isolation dependency](docs/isolation.md), run `make test` and add an example under `tests/`. For a compiler change, compare interpreter output and the compiled result. For browser work follow the [lab guide](lab/README.md). For native interfaces include the target SDK, device and a screenshot of Folio.
3. Explain how to reproduce the old behavior and verify the fix. List platforms you could check and any you could not. Update the relevant guide with user-facing changes.

For performance work include the command, input, CPU, compiler, thread count, warm-up policy and repeated measurements. Keep cold starts, single requests and batch throughput separate. Confirm output quality on the same input.

Use public or synthetic fixtures. Remove personal recordings, secrets, generated builds and local paths. Identify the license and origin of any new dependency. Preserve upstream notices. Follow the [security policy](SECURITY.md) for private reports.
