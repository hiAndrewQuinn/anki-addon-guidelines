"""Inject failures into the bundled Tag Normalizer from the disposable test process."""

from contextlib import contextmanager
from threading import Event
from unittest.mock import patch

import aqt

from guidelines_tag_normalizer import ui
from guidelines_tag_normalizer.workflow import Closed, Idle, PlanPrepared, Ready


@contextmanager
def selected_browser(context):
    browser = aqt.dialogs.open("Browser", context.mw)
    try:
        browser.search_for("tag:guidelines_demo::fixture")
        browser.table.select_all()
        context.assert_check("Five synthetic notes selected", len(browser.selected_notes()) == 5)
        yield browser
    finally:
        try:
            visible = browser.isVisible()
        except RuntimeError:
            # Profile shutdown may already have disposed of its Qt window.
            visible = False
        if visible:
            closed = Event()
            browser.closeWithCallback(closed.set)
            context.assert_check("Browser closed before the next case", context.wait_until(closed.is_set))


def open_preview(browser):
    ui.show_dialog(browser)
    return next(dialog for dialog in ui.dialogs
                if dialog.browser is browser and not isinstance(dialog.state, Closed))


def tag_snapshot(collection):
    ids = collection.find_notes("tag:guidelines_demo::fixture")
    return tuple(sorted((note_id, tuple(collection.get_note(note_id).tags)) for note_id in ids))


@contextmanager
def delayed_plan(context, dialog):
    entered = Event()
    release = Event()
    delivered = Event()
    plan = ui.plan_preview
    dispatch = ui.TagDialog.dispatch

    def delayed(snapshot):
        entered.set()
        if not release.wait(12):
            raise TimeoutError("The test did not release its worker")
        return plan(snapshot)

    def observe(target, message):
        dispatch(target, message)
        if target is dialog and isinstance(message, PlanPrepared):
            delivered.set()

    with patch.object(ui, "plan_preview", delayed), patch.object(ui.TagDialog, "dispatch", observe):
        try:
            dialog.preview_button.click()
            context.assert_check("The planner started and is still pending", context.wait_until(entered.is_set))
            yield release, delivered
        finally:
            release.set()


def late_preview(context):
    with selected_browser(context) as browser:
        old_dialog = open_preview(browser)
        with delayed_plan(context, old_dialog) as (release, delivered):
            old_dialog.reject()
            new_dialog = open_preview(browser)
            release.set()
            context.assert_check("The original result was delivered", context.wait_until(delivered.is_set))
            context.assert_check("The retired dialog stayed closed", isinstance(old_dialog.state, Closed))
            context.assert_check("The replacement stayed idle", isinstance(new_dialog.state, Idle))
            new_dialog.reject()


def failed_write(context):
    collection = context.mw.col
    before = tag_snapshot(collection)
    with selected_browser(context) as browser:
        dialog = open_preview(browser)
        dialog.preview_button.click()
        context.assert_check("Preview prepared an edit", context.wait_until(lambda: isinstance(dialog.state, Ready))
                             and bool(dialog.state.edits))
        with patch.object(collection, "update_notes", side_effect=OSError("Injected pre-save failure")) as save:
            dialog.apply_button.click()
            context.assert_check("The failure reached the controller", context.wait_until(
                lambda: isinstance(dialog.state, Idle) and "Operation failed" in dialog.state.message
            ))
            context.assert_check("Exactly one batch save was attempted", save.call_count == 1)
        context.assert_check("All fixture notes kept their original tags", tag_snapshot(collection) == before)
        dialog.reject()


def closed_browser(context):
    with selected_browser(context) as browser:
        dialog = open_preview(browser)
        with delayed_plan(context, dialog) as (release, delivered):
            destroyed = Event()
            browser.destroyed.connect(lambda _obj=None: destroyed.set())
            browser.closeWithCallback(lambda: None)
            context.assert_check("The Browser window was disposed", context.wait_until(destroyed.is_set))
            release.set()
            context.assert_check("The original result was delivered", context.wait_until(delivered.is_set))
            context.assert_check("The Browser's preview stayed closed", isinstance(dialog.state, Closed))


def closed_profile(context):
    mw = context.mw
    before = tag_snapshot(mw.col)
    with selected_browser(context) as browser:
        dialog = open_preview(browser)
        with delayed_plan(context, dialog) as (release, delivered):
            unloaded = Event()
            mw.unloadProfile(unloaded.set)
            context.assert_check("The collection actually closed", context.wait_until(unloaded.is_set) and mw.col is None)
            release.set()
            context.assert_check("The result arrived after profile closure", context.wait_until(delivered.is_set))
            context.assert_check("The closed workflow rejected its old result",
                                 isinstance(dialog.state, Closed) and dialog.scope.invalidated.is_set())
            mw.loadProfile()
            context.assert_check("The reloaded profile has its original tags",
                                 mw.col is not None and tag_snapshot(mw.col) == before)


CASES = {
    "late-preview": late_preview,
    "failed-write": failed_write,
    "closed-browser": closed_browser,
    "closed-profile": closed_profile,
}


def check(context):
    for name in context.cases or CASES:
        context.assert_check(f"Recognized failure case: {name}", name in CASES)
        CASES[name](context)
