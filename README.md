# deadroute

> **Find FastAPI/Flask routes nobody calls in your access logs**

[![Python](https://img.shields.io/badge/python-3.10+-blue)](https://www.python.org)
[![PyPI](https://img.shields.io/pypi/v/deadroute)](https://pypi.org/project/deadroute)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

## Install

```bash
pip install deadroute
```

## The problem

Every production API has endpoints that were added, never used, and never removed. They sit there consuming maintenance, documentation, and security surface area. Nobody knows they're dead.

## Usage

```python
from fastapi import FastAPI
from deadroute import find_dead_routes

app = FastAPI()

@app.get("/users")
def list_users(): ...

@app.get("/admin/debug-info")  # added in Jan, never called
def debug_info(): ...

report = find_dead_routes(app, log_path="/var/log/nginx/access.log")

# deadroute: 1/2 routes appear unused
#   Dead routes (never seen in logs):
#     • GET    /admin/debug-info
```

### Flask

```python
from flask import Flask
from deadroute import find_dead_routes

app = Flask(__name__)
report = find_dead_routes(app, log_path="access.log", framework="flask")
```

### Pass log lines directly

```python
logs = open("access.log").readlines()
report = find_dead_routes(app, log_lines=logs)
assert report.dead == [], f"Dead routes: {report}"
```

## Architecture

```
deadroute/
├── deadroute/
│   ├── __init__.py   # public API
│   └── *.py          # core implementation
└── tests/
    └── test_*.py     # 2 passed — no API key needed
```

## License

MIT © [bhupendra05](https://github.com/bhupendra05)

---

*Part of the [bhupendra05 developer tools collection](https://github.com/bhupendra05)*
