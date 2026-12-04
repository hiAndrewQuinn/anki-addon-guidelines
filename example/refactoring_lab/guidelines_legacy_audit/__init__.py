"""A small tag audit used to demonstrate incremental add-on refactoring."""

import json
from pathlib import Path

from aqt import gui_hooks
from aqt.qt import QAction, qconnect
from aqt.utils import tooltip


ACTION = "anki_guidelines.legacy_audit.inspect"
RULES = Path(__file__).with_name("rules.json")
last_result = None


def show_result(count, browser):
    tooltip(f"{count} selected notes have the legacy tag.", parent=browser)


def inspect_selection(browser):
    global last_result
    legacy_tag = json.loads(RULES.read_text(encoding="utf-8"))["legacy_tag"]
    notes = [browser.col.get_note(note_id) for note_id in browser.selected_notes()]
    last_result = sum(note.has_tag(legacy_tag) for note in notes)
    show_result(last_result, browser)


def add_menu(browser):
    menu = browser.form.menuEdit
    if any(item.objectName() == ACTION for item in menu.actions()):
        return
    action = QAction("Legacy Tag Audit: Inspect selection", menu)
    action.setObjectName(ACTION)
    qconnect(action.triggered, lambda: inspect_selection(browser))
    menu.addAction(action)


gui_hooks.browser_menus_did_init.append(add_menu)
