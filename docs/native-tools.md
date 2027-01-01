# Native command-line tools

## 0.32.0

Build the example with `python3 namak.py build --release --strict --allow read examples/stream32.namak -o lines` and run `./lines README.md`. Native programs use the existing C11 code generator and compiler runtime. They need no application host. These APIs target native executables and the reference interpreter. They are outside the browser, mobile, service and isolated subsets.

* `cli_count()` returns the number of arguments. `cli_arg(i)` returns argument bytes, indexed from zero. The Windows native path converts wide arguments to UTF-8, uses wide file APIs and switches standard output to binary mode. Use `abort_with(code, "message")` for a diagnostic on stderr and exit status 1–255.
* `file_open(path)` and `file_create(path)` return handles. Paths are bytes. Creation is exclusive. `file_size(h)` reports a regular file's length. `file_read(h,buffer,offset,count)` fills part of a bytebuf from the current file position and returns the actual count. Zero indicates EOF for a positive request. `file_write(h,bytes)` returns the length written. Always call `file_close(h)` to check the final flush. Errors terminate the process. Up to 64 live handles are shared with walks. Strict programs need read or write permission for the corresponding operation.
* `walk_open(root)`, `walk_next(handle,buffer)` and `walk_close(handle)` enumerate regular files recursively in filesystem order. The returned length identifies the path in the caller's bytebuf. Zero ends the walk. Child links are skipped and traversal is limited to 128 directory levels. Use stable, trusted trees. A walk does not lock paths against concurrent changes.
* `buf_view(buffer,start,length)` creates a live byte view. Consume it before reusing the storage. Programs using this operation must bind byte views with let and cannot explicitly drop byte buffers. `buf_move(buffer,destination,source,length)` supports overlap. `find_byte(data,start,value)` returns the first matching position or len(data).

Use a let binding for the result of a function even if the value is unused. The read-only file mapping returned by `read` remains available for random access.

## 0.33.0

See [numbers33.namak](../examples/numbers33.namak). Use explicit casts between integers (`u8`, `u16`, `u32`, `u64`, `i8`, `i16`, `i32`, `i64`) or between `f32` and `f64`. Casts keep the low bits on the supported two's complement GCC and Clang targets. Arithmetic requires identical operand types. Strict or checked integer addition, subtraction, multiplication and negation trap on overflow. Otherwise these operations wrap. Integer division truncates toward zero. Zero division and signed minimum divided by minus one fail. Single precision operations round to binary32 and reject nonfinite results.

`shl`, `shr`, `rotl` and `rotr` take an unsigned value and a u64 count smaller than its width. `packed struct` preserves field order without padding for fixed-size scalar fields. `packed_size(Type)` gives its byte size, checked by a native static assertion. Layout uses host byte order. Continue using explicit byte reads and writes for portable file formats.

## 0.34.0

[parallel34.namak](../examples/parallel34.namak) uses `parallel_sum(data,key,context,jobs,workers,callback)`. Define the callback first. It receives two read-only byte sequences followed by three u64 values for context, job index and job count. It returns a u64. Each job executes once. The caller waits for all jobs and gets the sum, with checked overflow in strict mode. Zero jobs yield zero. Choose 1–64 workers. `cpu_count()` reports the scheduler limit including affinity and NAMAK_THREADS. The POSIX scheduler can reuse its pool. Windows uses the existing native scheduler. The interpreter executes in index order.

Workers can use local scalars, byte indexing and approved helpers. Nested dispatch, allocation, I/O and array mutation are rejected transitively. Each process has 64 sequentially consistent u64 counters, initially zero. `atomic_load(i)`, `atomic_swap(i,value)` and `atomic_add(i,delta)` return the previous value. Atomic addition wraps. Concurrent execution order is unspecified. Avoid making deterministic output depend on which job sees a counter first. This API implements structured parallel reduction, without exposing detached threads.

The 0.34 CLI also adds `bytes_equal(a,b)`, `exit_with(status)` for a silent exit, `write_bytes(data)` for byte views and `path_kind(path)`. The last requires read permission under strict checking. It returns 1 for a regular file, 2 for a directory, 3 for a link or other special entry and 0 for an unavailable path.

## 0.35.0

The [byte scan](../examples/bytes35.namak) counts up to 64 positions at a time. `byte_mask(data,start,value)` returns a u64 whose bit i means the byte at start+i equals value. Missing lanes are zero, including at EOF. `trailing_zeros(0)` is 64. `popcount64(x)` counts set bits. `prefix_len(a,i,b,j,n)` compares two complete n-byte spans and returns their shared prefix length. `load32le` and `load64le` read unaligned integers with explicit byte order. All inputs are bounds checked. These operations can be called in parallel workers.

Native code selects SSE2, AVX2 or AVX-512BW masks according to the build target. Prefix comparison uses SSE2 or AVX2 where enabled. Other targets use portable code. Use the portable CPU target for distribution. Native tuning may require instructions unavailable on another machine.

## 0.36.0

Define a generic function with a bracketed list of type parameters, as in `fn smaller[T](a:T,b:T) -> T`. Supply the types explicitly at a call, as in `smaller[u32](a,b)`. See [generic36.namak](../examples/generic36.namak). The compiler generates one ordinary function for each used combination of types. Nested calls can pass through type parameters. Each specialization goes through the normal type, ownership and permission checks selected for the program.

Define templates before use. Choose distinct type parameter names and reserve them for types and casts throughout the function body. Generic bodies are checked when instantiated. Primitive types and previously declared records are supported within the existing argument and return restrictions. There is no generic recursion, type inference, generic record declaration or runtime type dispatch. The compiler limits expansion to 512 instances, depth 64 and 500,000 instantiated tokens per program.

## 0.37.0

[Buffer example](../examples/buffers37.namak)

* `peek_bits(data,offset,width)` returns 0–24 low-bit-first bits beginning at a bit offset. Missing high bits are zero. Codecs must validate the consumed bit count independently. A lookahead alone cannot detect truncation.
* `buf_copy(out,dst,bytes,src,n)` copies a checked span and returns n. Even when bytes borrows out, the operation behaves as if it copied the source to temporary storage first.
* `buf_repeat(out,pos,distance,n)` writes n bytes by repeating the preceding distance bytes. Each generated byte may supply a later byte of the same call. Distance must be positive and no greater than pos. The operation returns n.

The two mutating operations cannot modify a buffer under strict iteration or run inside a parallel_sum worker. The read-only lookahead is available in workers.

## Export a C header

A small decision function can be useful in a host program that already owns its event loop. Exporting a standalone function lets the host call it without parsing compiler output or linking a second entry point.

```namak
fn cap(x: u64) -> u64 {
    var y = x;
    if x > 100 { y = 100; }
    return y;
}
fn main() { print(cap(101)); }
```

Save this as `cap.namak` and run `python3 namak.py emit --strict --header cap cap.namak > cap.h`. Include the header and call `namak_cap(101)` from C11. It returns 100.

The export uses static inline linkage and uint64_t for every argument and the return value. It accepts only functions the scalar optimizer can lower to a closed expression graph. Comparisons and conditional assignments work. Loops, runtime calls, checked arithmetic that requires a trap, and the main entry point are rejected. Check the command status before replacing an existing header. Normal executable builds are unaffected.

## CPU selection

On Linux x86-64 the default portable GCC and Clang builds contain a baseline loop and two faster implementations for interval counts and word transitions. For at least 64 bytes the runtime checks processor support for AVX2, POPCNT and AVX-512F/BW. Set `NAMAK_SIMD=avx2` to cap dispatch or `NAMAK_SIMD=scalar` to run the baseline. Neither option enables missing CPU features. Fixed-target builds such as `--cpu x86-64-v3` and `--cpu native` can require newer instructions throughout the executable. AArch64 targets with NEON use a 16-byte kernel. Each parallel partition reads the preceding byte, when present, to handle a word spanning two partitions.

## Profile training

Use representative inputs separate from the evaluation set. These options compile and run your program with your account's permissions. Use trusted, deterministic programs and data only.

~~~sh
python3 namak.py build examples/lines.namak --cc best --train examples/meter.csv -o lines
python3 namak.py build examples/primes.namak --cc clang --train-arg 10000 -o primes
~~~

Each training argument runs as a separate invocation. GCC collects counters and Clang merges instrumentation profiles with llvm-profdata. Clang needs its profiling runtime and a compatible LLVM toolchain. The compiler compares each final program's output with its instrumented run. A failed build leaves the previous executable in place.

The best selector requires GCC and Clang, a POSIX dynamic release build and one or more samples. It rejects differing stdout across candidates, warms both, then alternates order for six rounds. It reports the sum of sample times per round in nanoseconds on stderr as JSON. To avoid switching on small differences, GCC wins unless Clang's median is more than 3% lower. This measures the provided samples, so check new inputs independently. The default auto choice uses static program features and never runs a training workload unless you request it.

## Adjacent byte counts

Run `python3 namak.py ir examples/delimiters.namak` to see the two source lines and byte values behind `fused_byte_counts`. Adjacent let bindings and prints qualify when both counts use the same resolved bytes binding and single-byte equality with a literal. One scan updates two independent counters. Identical predicates become `reuse_count`. A dynamic predicate, a different input or an intervening statement prevents this rewrite. The original order of outputs is preserved.

For immutable byte spans, `bounded_byte_load` identifies reads indexed by a range ending at the length of that span. The check stays in place for mutable spans and extended ranges. Scalar identities such as multiplication by one simplify only in the closed, non-trapping expression graph. Use `emit --plain` to inspect the unspecialized C.
