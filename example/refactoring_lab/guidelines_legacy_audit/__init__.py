"""A small tag audit used to demonstrate incremental add-on refactoring."""

import json
from pathlib import Path

from aqt import gui_hooks
from aqt.operations import QueryOp
from aqt.qt import QAction, qconnect
from aqt.utils import tooltip


ACTION = "anki_guidelines.legacy_audit.inspect"
RULES = Path(__file__).with_name("rules.json")
last_result = None


def show_result(count, browser):
    tooltip(f"{count} selected notes have the legacy tag.", parent=browser)


def count_matching(note_tags, legacy_tag):
    target = legacy_tag.lower()
    return sum(any(tag.lower() == target for tag in tags) for tags in note_tags)


def inspect_selection(browser):
    note_ids = tuple(browser.selected_notes())

    def read_notes(col):
        return tuple(tuple(col.get_note(note_id).tags) for note_id in note_ids)

    def plan(tags):
        def calculate(_col):
            legacy_tag = json.loads(RULES.read_text(encoding="utf-8"))["legacy_tag"]
            return count_matching(tags, legacy_tag)

        def display(count):
            global last_result
            last_result = count
            show_result(count, browser)

        QueryOp(parent=browser, op=calculate, success=display).without_collection().run_in_background()

    QueryOp(parent=browser, op=read_notes, success=plan).run_in_background()


def add_menu(browser):
    menu = browser.form.menuEdit
    if any(item.objectName() == ACTION for item in menu.actions()):
        return
    action = QAction("Legacy Tag Audit: Inspect selection", menu)
    action.setObjectName(ACTION)
    qconnect(action.triggered, lambda: inspect_selection(browser))
    menu.addAction(action)


gui_hooks.browser_menus_did_init.append(add_menu)
