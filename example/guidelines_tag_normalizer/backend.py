"""Choose the optional native planner on first use in a worker."""

from functools import lru_cache
import importlib

from .planner import TagEdit, plan_tags


@lru_cache(maxsize=1)
def native_planner():
    try:
        native = importlib.import_module("._native", __package__)
    except (ImportError, OSError):
        return None

    def plan(snapshots):
        return tuple(
            TagEdit(note_id, tuple(before), tuple(after))
            for note_id, before, after in native.plan_tags(snapshots)
        )

    return plan


def plan_preview(snapshots):
    native = native_planner()
    if native is None:
        return plan_tags(snapshots), "Python"
    return native(snapshots), "Rust"
