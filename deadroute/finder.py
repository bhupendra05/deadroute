from __future__ import annotations
import re
from dataclasses import dataclass, field
from pathlib import Path
from collections import defaultdict

@dataclass
class RouteInfo:
    method: str
    path: str
    call_count: int = 0
    last_called: str = ""

@dataclass
class DeadRouteReport:
    dead: list[RouteInfo] = field(default_factory=list)
    alive: list[RouteInfo] = field(default_factory=list)
    total: int = 0

    def __str__(self):
        lines = [f"deadroute: {len(self.dead)}/{self.total} routes appear unused"]
        if self.dead:
            lines.append("  Dead routes (never seen in logs):")
            for r in self.dead:
                lines.append(f"    • {r.method:6} {r.path}")
        if not self.dead:
            lines.append("  ✓ All routes found in access logs")
        return "\n".join(lines)

def _extract_fastapi_routes(app) -> list[RouteInfo]:
    routes = []
    for route in getattr(app, "routes", []):
        methods = getattr(route, "methods", None) or {"GET"}
        for method in methods:
            routes.append(RouteInfo(method=method, path=getattr(route, "path", "?")))
    return routes

def _extract_flask_routes(app) -> list[RouteInfo]:
    routes = []
    for rule in app.url_map.iter_rules():
        for method in rule.methods or ["GET"]:
            if method not in ("HEAD", "OPTIONS"):
                routes.append(RouteInfo(method=method, path=rule.rule))
    return routes

def _parse_access_log(log_path: str | Path) -> dict[tuple[str, str], int]:
    """Parse nginx/apache/uvicorn access logs and count method+path hits."""
    pattern = re.compile(r'"(GET|POST|PUT|DELETE|PATCH)\s+(/[^\s?"]*)', re.I)
    counts: dict[tuple[str, str], int] = defaultdict(int)
    for line in Path(log_path).read_text().splitlines():
        m = pattern.search(line)
        if m:
            counts[(m.group(1).upper(), m.group(2))] += 1
    return counts

def find_dead_routes(
    app,
    log_path: str | Path | None = None,
    log_lines: list[str] | None = None,
    framework: str = "auto",
    print_report: bool = True,
) -> DeadRouteReport:
    """
    Find API routes that appear unused based on access logs.

    ::

        from fastapi import FastAPI
        from deadroute import find_dead_routes

        app = FastAPI()

        @app.get("/users")
        def list_users(): ...

        @app.get("/admin/debug")  # nobody calls this
        def debug(): ...

        report = find_dead_routes(app, log_path="access.log")
        # deadroute: 1/2 routes appear unused
        #   Dead routes:
        #     • GET    /admin/debug
    """
    # Detect framework
    cls = type(app).__name__
    if framework == "auto":
        framework = "fastapi" if "FastAPI" in cls else "flask"

    if framework == "fastapi":
        routes = _extract_fastapi_routes(app)
    else:
        routes = _extract_flask_routes(app)

    # Parse logs
    hit_counts: dict[tuple[str, str], int] = defaultdict(int)
    if log_path:
        hit_counts.update(_parse_access_log(log_path))
    if log_lines:
        pattern = re.compile(r'"(GET|POST|PUT|DELETE|PATCH)\s+(/[^\s?"]*)', re.I)
        for line in log_lines:
            m = pattern.search(line)
            if m:
                hit_counts[(m.group(1).upper(), m.group(2))] += 1

    report = DeadRouteReport(total=len(routes))
    for r in routes:
        hits = hit_counts.get((r.method, r.path), 0)
        r.call_count = hits
        if hits == 0:
            report.dead.append(r)
        else:
            report.alive.append(r)

    if print_report:
        print(report)
    return report
