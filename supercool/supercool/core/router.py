import os
from typing import Optional

DEFAULT_PROMPT = "> "

class Router:
    def __init__(self):
        self.routes = {}

    def add(self, command: str, handler):
        self.routes[command] = handler

    def dispatch(self, command: str, *args, **kwargs):
        if command not in self.routes:
            raise KeyError(f"Unknown command: {command}")
        return self.routes[command](*args, **kwargs)

    def help(self) -> str:
        keys = sorted(self.routes.keys())
        return "Available: " + ", ".join(keys)

router = Router()


def get_env(name: str, default: Optional[str] = None) -> Optional[str]:
    return os.environ.get(name, default)