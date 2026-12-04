"""Verify the shipped Tag Normalizer against its small synthetic deck."""

from time import monotonic

import aqt
from aqt.qt import QEventLoop, QTimer

from guidelines_tag_normalizer import ui
from guidelines_tag_normalizer.workflow import Idle, Ready


def wait_for(predicate):
    loop = QEventLoop()
    deadline = monotonic() + 6

    def poll():
        if predicate() or monotonic() >= deadline:
            loop.quit()
        else:
            QTimer.singleShot(25, poll)

    QTimer.singleShot(0, poll)
    loop.exec()
    return predicate()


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
            "Preview plans three edits", wait_for(lambda: isinstance(dialog.state, Ready))
            and len(dialog.state.edits) == 3,
        )
        dialog.apply_button.click()
        context.assert_check("Apply finished", wait_for(lambda: isinstance(dialog.state, Idle)))
        col = context.mw.col
        context.assert_check("Collection received the approved tags", not col.find_notes("tag:guidelines_demo::legacy"))
        col.undo()
        context.assert_check("Undo restored three legacy tags", len(col.find_notes("tag:guidelines_demo::legacy")) == 3)
        dialog.reject()
    finally:
        browser.close()
