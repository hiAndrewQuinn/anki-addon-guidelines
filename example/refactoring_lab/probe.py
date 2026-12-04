"""Regression through the real Browser entry point, shared by every checkpoint."""

from unittest.mock import patch

from threading import Event
from types import SimpleNamespace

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
        entered, release = Event(), Event()
        rules = audit.RULES

        def delayed_rules(**kwargs):
            entered.set()
            if not release.wait(10):
                raise TimeoutError("Rules were never released")
            return rules.read_text(**kwargs)

        with patch.object(audit, "show_result") as show, patch.object(
            audit, "RULES", SimpleNamespace(read_text=delayed_rules)
        ):
            try:
                actions[0].trigger()
                context.assert_check("Rules load inside a worker", context.wait_until(entered.is_set))
                context.assert_check("The result waits for the rules", show.call_count == 0)
                release.set()
                context.assert_check("Audit emitted a result", context.wait_until(lambda: bool(show.call_count)))
                context.assert_check("Three selected fixture notes match", show.call_args.args == (3, browser))
            finally:
                release.set()
        tags = (("LEGACY", "legacy"), ("reading",), ("legacy",))
        context.assert_check("The pure count compares cases and counts each note once",
                             audit.count_matching(tags, "legacy") == 2)
        context.assert_check("The audit left the fixture notes untouched",
                             len(context.mw.col.find_notes("tag:guidelines_demo::legacy")) == 3)
    finally:
        closed = Event()
        browser.closeWithCallback(closed.set)
        context.assert_check("Browser teardown completed", context.wait_until(closed.is_set))
