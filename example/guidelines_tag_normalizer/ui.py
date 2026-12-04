"""Qt controller and effects for the tag-normalization workflow."""

from weakref import WeakSet

import aqt
from aqt.operations import CollectionOp, QueryOp
from aqt.qt import (
    QAction, QDialog, QLabel, QPlainTextEdit, QPushButton, Qt, QVBoxLayout, qconnect, sip,
)
from aqt.utils import tooltip

from .backend import plan_preview
from .collection import CollectionScope, PreviewStale, PreviewTooLarge, apply_edits, read_snapshots
from .planner import SOURCE_TAG, TARGET_TAG
from .workflow import (
    Applying, ApplyRequested, Closed, CloseRequested, Failed, Idle, InvalidSelection,
    Planning, PlanPrepared, PreparePlan, PreviewRequested, Reading, ReadNotes, Ready,
    SnapshotRead, WriteEdits, WriteFinished, transition,
)


ACTION_NAME = "anki_guidelines.tag_normalizer.preview"
MAX_NOTES = 1000
DEMO_MARKER = "<!-- anki-guidelines-fixture -->"
dialogs = WeakSet()


class TagDialog(QDialog):
    def __init__(self, browser, collection):
        super().__init__(browser)
        self.browser = browser
        self.scope = CollectionScope(collection)
        self.state = Idle()
        self.request = 0

        self.setWindowTitle("Tag Normalizer")
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.resize(620, 430)

        layout = QVBoxLayout(self)
        rule = QLabel(f"Rename {SOURCE_TAG} to {TARGET_TAG}.")
        rule.setWordWrap(True)
        layout.addWidget(rule)
        self.status = QLabel()
        self.status.setTextFormat(Qt.TextFormat.PlainText)
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        self.details = QPlainTextEdit()
        self.details.setAccessibleName("Proposed tag changes")
        self.details.setReadOnly(True)
        self.details.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        layout.addWidget(self.details)
        self.preview_button = QPushButton("Preview Browser selection")
        self.apply_button = QPushButton("Apply preview")
        close_button = QPushButton("Close")
        for button in (self.preview_button, self.apply_button, close_button):
            layout.addWidget(button)
        qconnect(self.preview_button.clicked, self.preview)
        qconnect(self.apply_button.clicked, self.apply)
        qconnect(close_button.clicked, self.reject)
        qconnect(self.finished, self.retire)
        self.render()

    def retire(self, _result):
        self.dispatch(CloseRequested())

    def preview(self):
        note_ids = tuple(dict.fromkeys(self.browser.selected_notes()))
        config = aqt.mw.addonManager.getConfig(__name__) or {}
        size = config.get("preview_limit")
        limit = size if type(size) is int and 1 <= size <= MAX_NOTES else MAX_NOTES
        if not 1 <= len(note_ids) <= limit:
            self.dispatch(InvalidSelection(
                f"Select between 1 and {limit} notes in the Browser."
            ))
            return
        self.request += 1
        self.dispatch(PreviewRequested(self.request, note_ids))

    def apply(self):
        if isinstance(self.state, Ready):
            self.dispatch(ApplyRequested(self.state.request, tuple(self.browser.selected_notes())))

    def dispatch(self, message):
        if sip.isdeleted(self):
            message = CloseRequested()
        next_state, command = transition(self.state, message)
        if next_state is self.state:
            return

        self.state = next_state
        if not isinstance(next_state, Closed):
            self.render()
        if command is not None:
            self.run(command)

    def render(self):
        state = self.state
        self.preview_button.setEnabled(isinstance(state, (Idle, Ready)))
        self.apply_button.setEnabled(isinstance(state, Ready) and bool(state.edits))
        text = ""
        if isinstance(state, Idle):
            self.status.setText(state.message)
        elif isinstance(state, (Reading, Planning)):
            self.status.setText("Preparing preview…")
        elif isinstance(state, Ready):
            self.status.setText(
                f"{len(state.edits)} notes would change. Planner: {state.backend}."
            )
            text = "\n\n".join(
                f"Note {edit.note_id}\n  Before: {', '.join(edit.before)}"
                f"\n  After:  {', '.join(edit.after)}"
                for edit in state.edits
            )
        elif isinstance(state, Applying):
            self.status.setText(f"Applying changes to {state.count} notes…")
        self.details.setPlainText(text)

    def run(self, command):
        scope = self.scope

        def failed(error):
            if isinstance(error, PreviewTooLarge):
                message = "Too much tag text to preview. Select fewer notes."
            elif isinstance(error, PreviewStale):
                message = f"{error} Preview the selection again."
            else:
                message = f"Operation failed ({type(error).__name__}). Preview the selection again."
            was_closed = isinstance(self.state, Closed)
            self.dispatch(Failed(command.request, message))
            if was_closed and isinstance(command, WriteEdits) and not scope.invalidated.is_set():
                if aqt.mw.col is scope.collection:
                    tooltip(message, parent=aqt.mw)

        if isinstance(command, ReadNotes):
            QueryOp(
                parent=aqt.mw,
                op=lambda col: read_snapshots(col, command.note_ids, scope),
                success=lambda notes: self.dispatch(SnapshotRead(command.request, notes)),
            ).failure(failed).run_in_background()
        elif isinstance(command, PreparePlan):
            def planned(result):
                edits, backend = result
                self.dispatch(PlanPrepared(command.request, edits, backend))

            QueryOp(
                parent=aqt.mw,
                op=lambda _col: plan_preview(command.snapshots),
                success=planned,
            ).without_collection().failure(failed).run_in_background()
        elif isinstance(command, WriteEdits):
            def written(_changes):
                count = len(command.edits)
                self.dispatch(WriteFinished(command.request, count))
                if not scope.invalidated.is_set() and aqt.mw.col is scope.collection:
                    tooltip(f"Updated {count} notes. Use Edit > Undo to revert.", parent=aqt.mw)

            CollectionOp(
                parent=aqt.mw,
                op=lambda col: apply_edits(col, command.edits, scope),
            ).success(written).failure(failed).run_in_background()


def show_dialog(browser):
    for dialog in dialogs:
        if dialog.browser is browser and not sip.isdeleted(dialog) and not isinstance(dialog.state, Closed):
            dialog.raise_()
            dialog.activateWindow()
            return

    if aqt.mw.col is not None:
        dialog = TagDialog(browser, aqt.mw.col)
        dialogs.add(dialog)
        dialog.show()


def add_browser_action(browser):
    menu = browser.form.menuEdit
    if any(action.objectName() == ACTION_NAME for action in menu.actions()):
        return
    action = QAction("Tag Normalizer: Preview selection…", menu)
    action.setObjectName(ACTION_NAME)
    qconnect(action.triggered, lambda: show_dialog(browser))
    menu.addAction(action)


def review_badge(html, card, kind):
    if kind == "reviewAnswer" and DEMO_MARKER in html:
        return html + '<small class="anki-guidelines-normalizer-badge">Tag Normalizer demo</small>'
    return html


def invalidate_collection(*_args):
    for dialog in tuple(dialogs):
        dialog.scope.invalidate()
        if sip.isdeleted(dialog):
            dialog.dispatch(CloseRequested())
        elif not isinstance(dialog.state, Closed):
            dialog.reject()


def register(hooks):
    hooks.browser_menus_did_init.append(add_browser_action)
    hooks.card_will_show.append(review_badge)
    hooks.profile_will_close.append(invalidate_collection)
    hooks.collection_will_temporarily_close.append(invalidate_collection)
