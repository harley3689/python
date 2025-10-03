import platform
import psutil
from ..core.plugins import register


@register("sysinfo")
def sysinfo_plugin(params):
    """Return basic system information."""
    cpu_count = psutil.cpu_count(logical=True)
    mem = psutil.virtual_memory()
    info = {
        "python": platform.python_version(),
        "system": platform.system(),
        "release": platform.release(),
        "machine": platform.machine(),
        "cpu_count": cpu_count,
        "memory_total": mem.total,
        "memory_available": mem.available,
        "memory_percent": mem.percent,
    }
    return info

