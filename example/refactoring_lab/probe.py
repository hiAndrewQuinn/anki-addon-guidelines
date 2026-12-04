"""Regression through the real Browser entry point, shared by every checkpoint."""

from unittest.mock import patch

import aqt

import guidelines_legacy_audit as audit


def check(context):
    browser = aqt.dialogs.open("Browser", context.mw)
    try:
        browser.search_for("tag:guidelines_demo::fixture")
        browser.table.select_all()
        menu = browser.form.menuEdit
        audit.add_menu(browser)
        actions = [item for item in menu.actions() if item.objectName() == audit.ACTION]
        context.assert_check("Browser hook adds one command even after repeat registration", len(actions) == 1)
        with patch.object(audit, "show_result") as show:
            actions[0].trigger()
            context.assert_check("Audit emitted a result", context.wait_until(lambda: bool(show.call_count)))
            context.assert_check("Three selected fixture notes match", show.call_args.args == (3, browser))
        context.assert_check("The audit left the fixture notes untouched",
                             len(context.mw.col.find_notes("tag:guidelines_demo::legacy")) == 3)
    finally:
        browser.close()
