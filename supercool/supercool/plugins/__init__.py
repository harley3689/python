"""Plugin package for SuperCool.

Importing this package registers built-in plugins into the global registry.
"""

# Import built-in plugins to register them
from . import calc  # noqa: F401
from . import sysinfo  # noqa: F401
from . import files  # noqa: F401
from . import wiki  # noqa: F401
from . import weather  # noqa: F401
from . import jokes  # noqa: F401

