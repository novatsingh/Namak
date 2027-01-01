# Native command-line tools

## 0.32.0

Build the example with `python3 namak.py build --release --strict --allow read examples/stream32.namak -o lines` and run `./lines README.md`. Native programs use the existing C11 code generator and compiler runtime. They need no application host. These APIs target native executables and the reference interpreter. They are outside the browser, mobile, service and isolated subsets.

* `cli_count()` returns the number of arguments. `cli_arg(i)` returns argument bytes, indexed from zero. The Windows native path converts wide arguments to UTF-8, uses wide file APIs and switches standard output to binary mode. Use `abort_with(code, "message")` for a diagnostic on stderr and exit status 1–255.
* `file_open(path)` and `file_create(path)` return handles. Paths are bytes. Creation is exclusive. `file_size(h)` reports a regular file's length. `file_read(h,buffer,offset,count)` fills part of a bytebuf from the current file position and returns the actual count. Zero indicates EOF for a positive request. `file_write(h,bytes)` returns the length written. Always call `file_close(h)` to check the final flush. Errors terminate the process. Up to 64 live handles are shared with walks. Strict programs need read or write permission for the corresponding operation.
* `walk_open(root)`, `walk_next(handle,buffer)` and `walk_close(handle)` enumerate regular files recursively in filesystem order. The returned length identifies the path in the caller's bytebuf. Zero ends the walk. Child links are skipped and traversal is limited to 128 directory levels. Use stable, trusted trees. A walk does not lock paths against concurrent changes.
* `buf_view(buffer,start,length)` creates a live byte view. Consume it before reusing the storage. Programs using this operation must bind byte views with let and cannot explicitly drop byte buffers. `buf_move(buffer,destination,source,length)` supports overlap. `find_byte(data,start,value)` returns the first matching position or len(data).

Use a let binding for the result of a function even if the value is unused. The read-only file mapping returned by `read` remains available for random access.
