"""A small tag audit used to demonstrate incremental add-on refactoring."""

from dataclasses import dataclass
import json
from pathlib import Path
from weakref import WeakSet

import aqt

from aqt import gui_hooks
from aqt.operations import QueryOp
from aqt.qt import QAction, qconnect, sip
from aqt.utils import tooltip


ACTION = "anki_guidelines.legacy_audit.inspect"
RULES = Path(__file__).with_name("rules.json")
controllers = WeakSet()


def show_result(count, browser):
    tooltip(f"{count} selected notes have the legacy tag.", parent=browser)


def count_matching(note_tags, legacy_tag):
    target = legacy_tag.lower()
    return sum(any(tag.lower() == target for tag in tags) for tags in note_tags)


@dataclass(frozen=True)
class Idle:
    pass


@dataclass(frozen=True)
class Pending:
    request: int


@dataclass(frozen=True)
class Closed:
    pass


def complete(state, request):
    if state == Pending(request):
        return Idle(), True
    return state, False


class AuditController:
    def __init__(self, browser):
        self.browser = browser
        self.state = Idle()
        self.sequence = 0

    def current(self):
        if sip.isdeleted(self.browser):
            self.state = Closed()
        return self.state

    def start(self):
        if isinstance(self.current(), Closed):
            return
        collection = aqt.mw.col
        if collection is None:
            return

        self.sequence += 1
        request = self.sequence
        self.state = Pending(request)
        note_ids = tuple(sorted(set(self.browser.selected_notes())))

        def read_notes(col):
            if col is not collection:
                raise RuntimeError("Collection changed")
            return tuple(tuple(col.get_note(note_id).tags) for note_id in note_ids)

        def failed(_error):
            self.finish(request, collection, note_ids, None)

        def plan(tags):
            if self.current() != Pending(request) or aqt.mw.col is not collection:
                return

            def calculate(_col):
                legacy_tag = json.loads(RULES.read_text(encoding="utf-8"))["legacy_tag"]
                return count_matching(tags, legacy_tag)

            QueryOp(
                parent=aqt.mw, op=calculate,
                success=lambda count: self.finish(request, collection, note_ids, count),
            ).without_collection().failure(failed).run_in_background()

        QueryOp(parent=aqt.mw, op=read_notes, success=plan).failure(failed).run_in_background()

    def finish(self, request, collection, note_ids, count):
        self.state, approved = complete(self.current(), request)
        if not approved or aqt.mw.col is not collection or not self.browser.isVisible():
            return
        if tuple(sorted(set(self.browser.selected_notes()))) != note_ids:
            return
        if count is None:
            tooltip("Audit failed. Try inspecting the selection again.", parent=self.browser)
        else:
            show_result(count, self.browser)


def invalidate_collection(*_args):
    for controller in controllers:
        if not isinstance(controller.current(), Closed):
            controller.state = Idle()


def add_menu(browser):
    menu = browser.form.menuEdit
    if any(item.objectName() == ACTION for item in menu.actions()):
        return
    action = QAction("Legacy Tag Audit: Inspect selection", menu)
    action.setObjectName(ACTION)
    controller = AuditController(browser)
    controllers.add(controller)
    qconnect(action.triggered, lambda: controller.start())
    menu.addAction(action)


gui_hooks.browser_menus_did_init.append(add_menu)
gui_hooks.profile_will_close.append(invalidate_collection)
gui_hooks.collection_will_temporarily_close.append(invalidate_collection)
