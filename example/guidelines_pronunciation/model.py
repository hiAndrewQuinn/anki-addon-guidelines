"""Value-level rules for the offline pronunciation demo."""

from dataclasses import dataclass
from typing import Optional


CLIPS = ("terve", "kiitos")
MARKER = "<!-- guidelines-pronunciation:{} -->"
BRIDGE = "anki-guidelines-pronunciation:"


@dataclass(frozen=True)
class Render:
    generation: int
    card_id: int
    clip: str


def clip_in(html):
    return next((clip for clip in CLIPS if MARKER.format(clip) in html), None)


def valid_result(request: Render, active: Optional[Render], card_id, answer_visible):
    return request == active and request.card_id == card_id and answer_visible


def get_capability(version):
    if version != 1:
        return None

    def find_clips(snapshots):
        return tuple(
            (note_id, clip)
            for note_id, fields in snapshots
            for clip in CLIPS
            if any(MARKER.format(clip) in field for field in fields)
        )

    return find_clips
