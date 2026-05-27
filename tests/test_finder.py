from deadroute import find_dead_routes, RouteInfo, DeadRouteReport

class FakeApp:
    class _Route:
        def __init__(self, path, methods): self.path = path; self.methods = methods
    routes = [_Route("/users", {"GET"}), _Route("/admin/debug", {"GET"})]

def test_dead_route_detected():
    logs = ['"GET /users HTTP/1.1" 200']
    report = find_dead_routes(FakeApp(), log_lines=logs, framework="fastapi", print_report=False)
    assert any(r.path == "/admin/debug" for r in report.dead)
    assert any(r.path == "/users" for r in report.alive)

def test_all_alive():
    logs = ['"GET /users HTTP/1.1" 200', '"GET /admin/debug HTTP/1.1" 200']
    report = find_dead_routes(FakeApp(), log_lines=logs, framework="fastapi", print_report=False)
    assert report.dead == []
