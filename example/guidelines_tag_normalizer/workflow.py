"""Pure dialog state and its messages, independent of Qt and Anki."""

from dataclasses import dataclass
from typing import Optional, Tuple, Union

from .planner import Snapshot, TagEdit


@dataclass(frozen=True)
class Idle:
    message: str = "Preview the selected notes to see proposed tag changes."


@dataclass(frozen=True)
class Reading:
    request: int


@dataclass(frozen=True)
class Planning:
    request: int
    note_ids: Tuple[int, ...]


@dataclass(frozen=True)
class Ready:
    request: int
    note_ids: Tuple[int, ...]
    edits: Tuple[TagEdit, ...]
    backend: str


@dataclass(frozen=True)
class Applying:
    request: int
    count: int


@dataclass(frozen=True)
class Closed:
    pass


State = Union[Idle, Reading, Planning, Ready, Applying, Closed]


@dataclass(frozen=True)
class PreviewRequested:
    request: int
    note_ids: Tuple[int, ...]


@dataclass(frozen=True)
class SnapshotRead:
    request: int
    snapshots: Tuple[Snapshot, ...]


@dataclass(frozen=True)
class PlanPrepared:
    request: int
    edits: Tuple[TagEdit, ...]
    backend: str


@dataclass(frozen=True)
class ApplyRequested:
    request: int
    note_ids: Tuple[int, ...]


@dataclass(frozen=True)
class WriteFinished:
    request: int
    count: int


@dataclass(frozen=True)
class Failed:
    request: int
    message: str


@dataclass(frozen=True)
class InvalidSelection:
    message: str


@dataclass(frozen=True)
class CloseRequested:
    pass


Message = Union[
    PreviewRequested, SnapshotRead, PlanPrepared, ApplyRequested,
    WriteFinished, Failed, InvalidSelection, CloseRequested,
]


@dataclass(frozen=True)
class ReadNotes:
    request: int
    note_ids: Tuple[int, ...]


@dataclass(frozen=True)
class PreparePlan:
    request: int
    snapshots: Tuple[Snapshot, ...]


@dataclass(frozen=True)
class WriteEdits:
    request: int
    edits: Tuple[TagEdit, ...]


Command = Union[ReadNotes, PreparePlan, WriteEdits]


def transition(state: State, message: Message) -> Tuple[State, Optional[Command]]:
    if isinstance(state, Closed):
        return state, None
    if isinstance(message, CloseRequested):
        return Closed(), None
    if isinstance(message, PreviewRequested):
        if isinstance(state, Applying):
            return state, None
        return Reading(message.request), ReadNotes(message.request, message.note_ids)
    if isinstance(message, InvalidSelection):
        if isinstance(state, (Idle, Ready)):
            return Idle(message.message), None
        return state, None
    if getattr(state, "request", None) != message.request:
        return state, None
    if isinstance(message, SnapshotRead) and isinstance(state, Reading):
        note_ids = tuple(snapshot.note_id for snapshot in message.snapshots)
        return Planning(message.request, note_ids), PreparePlan(message.request, message.snapshots)
    if isinstance(message, PlanPrepared) and isinstance(state, Planning):
        return Ready(message.request, state.note_ids, message.edits, message.backend), None
    if isinstance(message, ApplyRequested) and isinstance(state, Ready) and state.edits:
        if set(message.note_ids) != set(state.note_ids):
            return Idle("The Browser selection changed. Preview the selection again."), None
        return Applying(message.request, len(state.edits)), WriteEdits(message.request, state.edits)
    if isinstance(message, WriteFinished) and isinstance(state, Applying):
        return Idle(f"Updated {message.count} notes. Use Edit > Undo to revert."), None
    if isinstance(message, Failed) and isinstance(state, (Reading, Planning, Applying)):
        return Idle(message.message), None
    return state, None
