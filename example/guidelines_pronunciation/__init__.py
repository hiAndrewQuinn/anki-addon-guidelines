"""Offline pronunciation fixture and optional versioned capability."""

from .model import get_capability

try:
    import aqt
except ModuleNotFoundError as error:
    if error.name != "aqt":
        raise
else:
    from .review import register

    register(aqt.gui_hooks)
