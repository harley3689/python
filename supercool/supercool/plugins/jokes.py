import requests
from ..core.plugins import register


@register("joke")
def joke_plugin(params):
    """Get a random programming joke."""
    try:
        resp = requests.get("https://v2.jokeapi.dev/joke/Programming?type=single", timeout=15)
        resp.raise_for_status()
        data = resp.json()
        return data.get("joke", data)
    except Exception as exc:
        return f"joke error: {exc}"

