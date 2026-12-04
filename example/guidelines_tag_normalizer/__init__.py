"""Anki Browser command and review badge."""

try:
    import aqt
except ModuleNotFoundError as error:
    if error.name != "aqt":
        raise
else:
    from .ui import register

    register(aqt.gui_hooks)
