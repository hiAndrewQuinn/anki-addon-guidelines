"""A small tag audit used to demonstrate incremental add-on refactoring."""

import json
from pathlib import Path

from aqt.browser import Browser
from aqt.qt import QAction, qconnect
from aqt.utils import tooltip


ACTION = "anki_guidelines.legacy_audit.inspect"
RULES = Path(__file__).with_name("rules.json")
last_result = None
original_setup_menus = Browser.setupMenus


def show_result(count, browser):
    tooltip(f"{count} selected notes have the legacy tag.", parent=browser)


def inspect_selection(browser):
    global last_result
    legacy_tag = json.loads(RULES.read_text(encoding="utf-8"))["legacy_tag"]
    notes = [browser.col.get_note(note_id) for note_id in browser.selected_notes()]
    last_result = sum(note.has_tag(legacy_tag) for note in notes)
    show_result(last_result, browser)


def setup_menus(browser):
    original_setup_menus(browser)
    menu = browser.form.menuEdit
    action = QAction("Legacy Tag Audit: Inspect selection", menu)
    action.setObjectName(ACTION)
    qconnect(action.triggered, lambda: inspect_selection(browser))
    menu.addAction(action)


Browser.setupMenus = setup_menus
