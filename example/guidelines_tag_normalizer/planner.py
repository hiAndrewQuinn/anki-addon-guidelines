"""Pure tag normalization over immutable snapshots."""

from typing import NamedTuple, Tuple


SOURCE_TAG = "guidelines_demo::legacy"
TARGET_TAG = "guidelines_demo::current"


class Snapshot(NamedTuple):
    note_id: int
    tags: Tuple[str, ...]


class TagEdit(NamedTuple):
    note_id: int
    before: Tuple[str, ...]
    after: Tuple[str, ...]


def same_demo_tag(value: str, expected: str) -> bool:
    return value.isascii() and value.lower() == expected


def plan_tags(snapshots: Tuple[Snapshot, ...]) -> Tuple[TagEdit, ...]:
    edits = []
    for note_id, tags in snapshots:
        if not any(same_demo_tag(tag, SOURCE_TAG) for tag in tags):
            continue
        after = tuple(tag for tag in tags if not same_demo_tag(tag, SOURCE_TAG))
        if not any(same_demo_tag(tag, TARGET_TAG) for tag in after):
            after += (TARGET_TAG,)
        edits.append(TagEdit(note_id, tags, after))
    return tuple(edits)
