"""Change only notes carrying the explicit fixture tag."""

import aqt
from anki.errors import NotFoundError
from aqt.operations import CollectionOp
from aqt.qt import QAction, qconnect
from aqt.utils import tooltip


ACTION_NAME = "anki_guidelines.conflict_fixture.mark"
FIXTURE_TAG = "guidelines_demo::fixture"
SOURCE_TAG = "guidelines_demo::legacy"
CONFLICT_TAG = "guidelines_demo::conflict"
DEMO_MARKER = "<!-- anki-guidelines-fixture -->"


class FixtureUnavailable(Exception):
    pass


def mark_conflict(browser):
    note_ids = tuple(dict.fromkeys(browser.selected_notes()))
    collection = aqt.mw.col
    if collection is None or not note_ids:
        tooltip("Select a note from the fixture deck.", parent=browser)
        return

    def write(col):
        if col is not collection:
            raise FixtureUnavailable
        for note_id in note_ids:
            try:
                note = col.get_note(note_id)
            except NotFoundError:
                continue
            if note.has_tag(FIXTURE_TAG) and note.has_tag(SOURCE_TAG) and not note.has_tag(CONFLICT_TAG):
                note.add_tag(CONFLICT_TAG)
                return col.update_note(note)
        raise FixtureUnavailable

    def failed(error):
        message = (
            "Select a fixture note with the legacy tag and without the conflict tag."
            if isinstance(error, FixtureUnavailable)
            else f"Fixture update failed ({type(error).__name__})."
        )
        tooltip(message, parent=aqt.mw)

    CollectionOp(parent=aqt.mw, op=write).success(
        lambda _changes: tooltip("Added the conflict marker to one fixture note.", parent=aqt.mw)
    ).failure(failed).run_in_background()


def add_browser_action(browser):
    menu = browser.form.menuEdit
    if any(action.objectName() == ACTION_NAME for action in menu.actions()):
        return
    action = QAction("Conflict Fixture: Change one selected tag", menu)
    action.setObjectName(ACTION_NAME)
    qconnect(action.triggered, lambda: mark_conflict(browser))
    menu.addAction(action)


def review_badge(html, card, kind):
    if kind == "reviewAnswer" and DEMO_MARKER in html:
        return html + '<small class="anki-guidelines-conflict-badge">Conflict fixture</small>'
    return html
