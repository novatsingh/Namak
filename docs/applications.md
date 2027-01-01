# Application programs

Use Python 3.11+ and the standard library. Application functions use the hosted interpreter. The C11 backend remains available for native programs and reports a diagnostic if an application function is used.

```sh
python3 namak.py run examples/contacts.namak
python3 namak.py build examples/contacts.namak --app -o contacts.pyz
python3 contacts.pyz contacts.json
```

The archive includes the interpreter and expanded source. It needs no separate Namak installation. It does not include input files or a Python installation. Only run trusted programs. Paths resolve from the current working directory.

## Text and files

| Expression | Meaning |
| --- | --- |
| `"hi " + name`, `upper(s)`, `lower(s)`, `trim(s)` | UTF-8 text operations |
| `contains(s, part)`, `ends_with(s, part)`, `starts_with(s, part)` | Boolean tests |
| `len(s)`, `chars(s)` | Byte length and Unicode code point count |
| `substr(s, start, end)`, `replace(s, old, new)` | Half-open code point slice and literal replacement |
| `split(s, sep)`, `join(xs, sep)` | Split into a list or join a list of strings |
| `is_u64(s)`, `parse_u64(s)`, `decimal(n)` | Validate or parse decimal digits, or convert a number to text |
| `argc()`, `arg(i)` | Number of user arguments and zero-based argument text |
| `exists(path)`, `read_text(path)` | Regular file test and UTF-8 read |
| `write_text(path, s)`, `append_text(path, s)` | Create exclusively or append. Neither truncates existing files. |

## Lists, dictionaries and JSON

The `jsonval` type holds JSON arrays, objects, numbers, booleans, strings and null. Use `json_parse(s)` and `json_stringify(v)` for conversion. `json_kind(v)` returns the JSON type name. Convert scalars with `json_text`, `json_u64`, `json_bool`, `json_real`, `json_null()` and read them with `as_str`, `as_u64`, `as_bool`, `as_real`. Incorrect reads fail with a location.

- Use `dict_new()`, `put(d,key,value)`, `has(d,key)`, `get(d,key)`, `keys(d)` for objects.
- Use `list_new()`, `push(xs,value)` and `item(xs,index)` for lists.
- `size(v)` counts object keys or array items. Passing a container aliases it. Cycles are rejected.

The [contacts example](../examples/contacts.namak) demonstrates typed function parameters, iteration, nested JSON and optional file output.
