"""Collection operations used by both the add-on and its benchmark."""

from threading import Event

from anki.errors import NotFoundError

from .planner import Snapshot


MAX_TAG_TEXT = 125_000


class PreviewStale(Exception):
    pass


class PreviewTooLarge(Exception):
    pass


class CollectionScope:
    def __init__(self, collection):
        self.collection = collection
        self.invalidated = Event()

    def invalidate(self):
        self.invalidated.set()

    def check(self, collection):
        if self.invalidated.is_set() or collection is not self.collection:
            raise PreviewStale("The collection changed.")


def get_note(collection, note_id):
    try:
        return collection.get_note(note_id)
    except NotFoundError as error:
        raise PreviewStale("A selected note no longer exists.") from error


def read_snapshots(collection, note_ids, scope):
    scope.check(collection)
    snapshots = []
    tag_text_size = 0
    for note_id in note_ids:
        tags = tuple(get_note(collection, note_id).tags)
        tag_text_size += sum(len(tag) + 1 for tag in tags)
        if tag_text_size > MAX_TAG_TEXT:
            raise PreviewTooLarge
        snapshots.append(Snapshot(note_id, tags))
    scope.check(collection)
    return tuple(snapshots)


def apply_edits(collection, edits, scope):
    scope.check(collection)
    fresh_notes = []
    for edit in edits:
        note = get_note(collection, edit.note_id)
        if tuple(note.tags) != edit.before:
            raise PreviewStale("The tags changed after preview.")
        note.tags = list(edit.after)
        fresh_notes.append(note)

    scope.check(collection)
    return collection.update_notes(fresh_notes)
