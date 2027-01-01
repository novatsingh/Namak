# Choosing a safety policy

## Arithmetic in 0.26 and later

Namak stores unsigned 64-bit integers. Existing programs use modular arithmetic by default. For stock levels and similar quantities, prefer checked arithmetic.

| Behavior | How to request it |
| --- | --- |
| Stop when an unsigned addition, subtraction or multiplication overflows | `run --checked`, `build --checked`, `emit --checked` or `build --safe` |
| Always check one expression | `checked_add(a,b)`, `checked_sub(a,b)`, `checked_mul(a,b)` |
| Deliberately keep the low 64 bits | `wrapping_add(a,b)`, `wrapping_sub(a,b)`, `wrapping_mul(a,b)` |
| Get a JSON result with a location on parse and type errors | `check --json` |

The named operations require two `u64` inputs. User-defined functions with those names keep their previous meaning. The policy applies to source expressions across the interpreter, native C, app archives, Wasm and generated UI code. It does not change the internal accumulator of a library routine such as `column_stats`. Division by zero still fails. The checker validates types and does not execute a program. Diagnostics for imported code use expanded positions.

```sh
python3 namak.py run --checked examples/inventory_checked.namak
python3 namak.py build examples/inventory_checked.namak --safe -o inventory
```

Expected output is 9 and 1350. Set the sold quantity to 13 to see an underflow error. Place run flags before the filename. Arguments after it belong to the program.

## Verify a release

Install the GitHub CLI and download the compiler archive or VSIX from [releases](https://github.com/novatsingh/Namak/releases). Match the exact filename and version you downloaded.

```sh
gh attestation verify Namak-0.26.0.zip --repo novatsingh/Namak
gh attestation verify Namak-0.26.0.vsix --repo novatsingh/Namak
```

Verify the included checksums as well. Attestations connect an artifact to a build identity. They do not certify the safety of its code. The automatic compiler workflow only publishes from main after tests pass. The 0.25 mobile and desktop previews have a separate release process.

## Trust boundaries

Compile trusted source in a dedicated directory. Treat native tools, their outputs and generated application code as programs with the privileges of the user running them. Never expose the development HTTP server to the internet. See [security reporting](../SECURITY.md) and [local service limits](services.md).
