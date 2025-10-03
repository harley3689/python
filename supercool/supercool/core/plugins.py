from importlib import import_module
from typing import Any, Dict, Callable

PluginFunc = Callable[[Dict[str, Any]], Any]

REGISTRY: Dict[str, PluginFunc] = {}

def register(name: str):
    def decorator(func: PluginFunc) -> PluginFunc:
        REGISTRY[name] = func
        return func
    return decorator

def load_plugin(path: str) -> None:
    import_module(path)

def call(name: str, params: Dict[str, Any]) -> Any:
    if name not in REGISTRY:
        raise KeyError(f"Plugin {name} not found")
    return REGISTRY[name](params)
