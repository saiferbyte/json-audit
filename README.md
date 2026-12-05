# json-audit

A zero-dependency Python CLI linter that recursively validates JSON files, detects silent duplicate keys, and flags null or empty fields in configuration trees.

## Features
- **Zero external dependencies** — runs on the Python 3.8+ standard library.
- **Duplicate key detection** — catches overwritten keys that standard `json.loads` silently drops.
- **Recursive directory scanning** — audits entire configuration directories in a single pass.
- **Strict empty-field checks** — optional `--strict-empty` flag to surface `null`, blank strings, and empty arrays/objects.

## Usage

```bash
# Audit a single file
python json_audit.py config.json

# Recursively audit a directory and flag empty/null fields
python json_audit.py ./configs --strict-empty
```

## Running Tests

```bash
python -m unittest discover -v
```

## License
MIT
