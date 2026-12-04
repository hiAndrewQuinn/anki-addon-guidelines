"""Regression through the real Browser entry point, shared by every checkpoint."""

from unittest.mock import patch

from threading import Event, Lock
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
        # Request A will finish after request B. Exercise the real Qt completion path.
        first_entered, release_first, first_delivered = Event(), Event(), Event()
        started = 0
        lock = Lock()
        original_finish = audit.AuditController.finish

        def reorder_rules(**kwargs):
            nonlocal started
            with lock:
                started += 1
                first = started == 1
            if first:
                first_entered.set()
                if not release_first.wait(10):
                    raise TimeoutError("The first audit was never released")
            return rules.read_text(**kwargs)

        def observe_finish(controller, request, collection, note_ids, count):
            original_finish(controller, request, collection, note_ids, count)
            if len(note_ids) == 5:
                first_delivered.set()

        with patch.object(audit, "show_result") as show, patch.object(
            audit, "RULES", SimpleNamespace(read_text=reorder_rules)
        ), patch.object(audit.AuditController, "finish", observe_finish):
            try:
                actions[0].trigger()
                context.assert_check("The first audit is pending", context.wait_until(first_entered.is_set))
                browser.search_for("tag:guidelines_demo::current")
                browser.table.select_all()
                actions[0].trigger()
                context.assert_check("The newest selection produced its own result",
                                     context.wait_until(lambda: bool(show.call_count))
                                     and show.call_args.args == (1, browser))
                release_first.set()
                context.assert_check("The obsolete completion reached the controller",
                                     context.wait_until(first_delivered.is_set))
                context.assert_check("The obsolete completion did not replace the displayed result",
                                     show.call_count == 1)
            finally:
                release_first.set()

        context.assert_check("The audit left the fixture notes untouched",
                             len(context.mw.col.find_notes("tag:guidelines_demo::legacy")) == 3)
    finally:
        closed = Event()
        browser.closeWithCallback(closed.set)
        context.assert_check("Browser teardown completed", context.wait_until(closed.is_set))
