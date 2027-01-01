# A local notes API

Use Python 3.11+ with SQLite. On Windows, replace `python3` with `py -3`. Open two terminals in your Namak directory. Start the [server](../examples/notes.namak) first.

```sh
python3 namak.py run examples/notes.namak 8080
```

Run the [client](../examples/client.namak) in the second terminal.

```sh
python3 namak.py run examples/client.namak http://127.0.0.1:8080 "Hello from Namak"
```

You'll see two copies of the latest list. The client saves once and launches two reads in parallel. Open the printed address with `/api/notes` appended. Stop the server with Ctrl+C. Restart in the same directory to read the same `notes.db`. Use port 0 for an automatically selected port.

## API reference

- `sql_exec(path, statement, params)` returns the affected row count. `sql_query(path, statement, params)` returns a JSON array of objects with unique column names. Each call opens a file database, runs one transaction and closes it. Bind scalar values with a JSON array and `?` placeholders. Use trusted SQL and database paths. Binary values and in-memory databases are unsupported.
- `http_get(url)` and `http_post(url, text)` return UTF-8 text. Use trusted HTTP(S) URLs. No redirects, 10-second socket timeout, 1 MiB response limit. HTTP errors stop the operation.
- `spawn(worker, text)` schedules an independent interpreter on a four-thread pool. `await_task(id)` waits and consumes its string result once. Keep at most 64 outstanding tasks. Workers cannot spawn nested jobs or register routes. Use this for overlapping I/O.
- Define callbacks before use with signature `fn worker(input: str) -> str`. Register a JSON endpoint with `route("GET", "/path", worker)` or `route("POST", "/path", worker)`. The argument is the raw GET query or UTF-8 POST body. Return valid JSON text. Use `page("/", "index.html")` for a static HTML file, read once at startup.
- `listen(port)` starts an asynchronous HTTP/1.1 loopback server. Requests allow a 16 KiB header and 1 MiB body, with no chunked uploads. A 10-second request timeout does not cancel worker side effects.

For local development only. Other processes on your machine can access the service. There is no login, TLS listener or production isolation. Use only trusted programs, paths and data.

Use [strict concurrency checks](guarantees.md) for new code. Try `python3 namak.py run --strict examples/tasks.namak`.
