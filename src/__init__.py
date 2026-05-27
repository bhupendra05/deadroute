"""deadroute — Find API endpoints nobody calls. Works with FastAPI & Flask."""
from .finder import find_dead_routes, DeadRouteReport
__version__ = "0.1.0"
__all__ = ["find_dead_routes", "DeadRouteReport"]
