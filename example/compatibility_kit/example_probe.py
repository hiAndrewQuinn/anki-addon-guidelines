"""Verify the shipped Tag Normalizer against its small synthetic deck."""

from threading import Event

import aqt

from guidelines_tag_normalizer import ui
from guidelines_tag_normalizer.workflow import Idle, Ready


def check(context):
    browser = aqt.dialogs.open("Browser", context.mw)
    try:
        browser.search_for("tag:guidelines_demo::fixture")
        browser.table.select_all()
        context.assert_check("Browser selected five fixture notes", len(browser.selected_notes()) == 5)
        actions = [action for action in browser.form.menuEdit.actions() if action.objectName() == ui.ACTION_NAME]
        context.assert_check("Browser action registered once", len(actions) == 1)
        actions[0].trigger()
        dialog = next(iter(ui.dialogs))
        dialog.preview_button.click()
        context.assert_check(
            "Preview plans three edits", context.wait_until(lambda: isinstance(dialog.state, Ready))
            and len(dialog.state.edits) == 3,
        )
        dialog.apply_button.click()
        context.assert_check("Apply finished", context.wait_until(lambda: isinstance(dialog.state, Idle)))
        col = context.mw.col
        context.assert_check("Collection received the approved tags", not col.find_notes("tag:guidelines_demo::legacy"))
        col.undo()
        context.assert_check("Undo restored three legacy tags", len(col.find_notes("tag:guidelines_demo::legacy")) == 3)
        dialog.reject()
    finally:
        closed = Event()
        browser.closeWithCallback(closed.set)
        context.assert_check("Browser teardown completed", context.wait_until(closed.is_set))
