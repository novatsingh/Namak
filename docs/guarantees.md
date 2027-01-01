# Ownership and lifetime rules

Use `--strict` for check, run, emit and build. The online compiler enables strict checks. Previously valid compatibility-mode programs can still use aliasing. A successful strict check covers the typed Namak source. It does not verify native libraries, application policies, external code or the compiler implementation.

## Transfers and scoped views · 0.29

```rust
fn main() {
    let samples = bytebuf(4, 1);
    move samples as data;
    borrow_mut(data, middle, 1, 2) {
        middle[0] = 7;
    }
    print(data[1]);
    drop(data);
}
```

- `move old as new` renames a local array, byte buffer or floating array owner within its declaring block. The old name goes out of scope. No allocation or runtime copy is required.
- `borrow` gives a read-only view. `borrow_mut` gives exclusive access. Neither view can escape its block. Bounded views check the requested start and length at runtime. A loop reading a managed array freezes the input until the loop ends.
- Direct mutable handle copies and duplicate mutable arguments to helper calls are rejected in strict mode. A function cannot return array handles or store them in records. Immutable strings and byte views have no mutable ownership transfer.

## JSON values

A new binding, assignment, return, user-defined function parameter, `push` or `put` takes ownership of a JSON value. A moved name cannot be read until a mutable variable is reinitialized. The checker merges moved bindings after an if and rejects transfers of outer values inside repeated blocks.

An `item` or `get` result is a read-only loan. Bind it with `let`. Its source stays frozen until the block ends. Use `json_clone(value)` to create an independently owned value when you need to edit or return a borrowed subtree. Cloning takes time and space proportional to the serialized JSON. Browser numbers remain subject to JavaScript precision limits.

## Arena lifetimes

Bind `pair` and `mark` directly with `let`. A pair is usable through `first` and `second`. A rewind must reference a live checkpoint from the same block. Rewinding ends the checkpoint and the lifetimes of handles created after it. Strict programs cannot pass handles off as ordinary integers, return them or keep them in a container.

These checks are conservative. They do not support arbitrary lifetimes, shared mutable references or recursive helpers. Runtime bounds checks and the native runtime remain part of the trusted implementation. No equivalence to Rust's full type system has been established.

## Repeat the checks

```sh
python3 namak.py run --strict examples/ownership.namak
python3 tests/test29.py
```

The example prints 7 and 42. The suite includes accepted and rejected programs and compares generated outputs. See [safety policies](safety.md) for arithmetic, permissions and module locks.

## Thread safety and task lifetimes · 0.30

Strict programs use structured tasks with immutable string inputs and outputs. See [the runnable example](../examples/tasks.namak).

```rust
fn label(input: str) -> str { return upper(input); }
fn main() {
    let left = spawn(label, "north");
    let right = spawn(label, "south");
    let result = await_task(right);
    print(await_task(left));
    print(result);
}
```

Declare each task directly with `let` in main. Join it exactly once in its scope. Task handles cannot be copied, used as numbers, sent to helpers or skipped on one branch. Loops may create local tasks and must join them on each trip. A parent can have up to 64 pending tasks. The pool has four workers.

Each callback gets a fresh interpreter, a tuple of arguments and its own local values. The parsed program is shared read-only. The strict checker follows helpers called by spawned tasks and route handlers. It rejects nested spawning, handler registration, console output, file writes, HTTP POST and shared UI or browser state in workers. Join pending tasks before a parent writes a file or starts a server.

Strict mode still requires permission for database queries and network requests. SQLite operations use separate connections and individual transactions. Whole sequences of queries, remote requests and external processes do not have a guaranteed order. Nothing here proves race freedom in foreign libraries, native compiler-generated code or user-supplied external resources.

Run `python3 tests/test30.py` to exercise accepted and rejected joins, transitive effects and 512 worker results. The Linux test repeats a native line count with requested thread limits of 1, 2, 4 and 8. The scheduler may select fewer workers.
