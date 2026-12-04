"""GitHub Pages release exercise and optional Browser-to-pronunciation integration."""

import sys

import aqt
from aqt.operations import QueryOp
from aqt.qt import QAction, qconnect
from aqt.utils import askUser, openLink, tooltip

from .edition_version import EDITION
from .migration import migrate
from .updates import RELEASE_PAGE, available_release


collection_generation = 0


def migrate_installed_config(*_args):
    manager = aqt.mw.addonManager
    previous = manager.getConfig(__name__) or {}
    updated = migrate(previous)
    if updated != previous:
        manager.writeConfig(__name__, updated)


def check_update(action):
    action.setEnabled(False)

    def found(version):
        action.setEnabled(True)
        if version is None:
            tooltip("Tag Normalizer is up to date.")
        elif askUser(
            f"Tag Normalizer v{version} is available. Open its download and installation instructions?"
        ):
            openLink(RELEASE_PAGE)

    def failed(_error):
        action.setEnabled(True)
        tooltip("Could not check for updates. The current version remains installed.")

    QueryOp(
        parent=aqt.mw, op=lambda _col: available_release(EDITION), success=found,
    ).without_collection().failure(failed).run_in_background()


def invalidate_collection(*_args):
    global collection_generation
    collection_generation += 1


def check_clips(browser):
    provider = sys.modules.get("guidelines_pronunciation")
    negotiate = getattr(provider, "get_capability", None)
    lookup = negotiate(1) if callable(negotiate) else None
    if lookup is None:
        tooltip("The optional Offline Pronunciation add-on is unavailable.", parent=browser)
        return
    selected = tuple(dict.fromkeys(browser.selected_notes()))
    collection = aqt.mw.col
    generation = collection_generation
    if collection is None or not 1 <= len(selected) <= 100:
        tooltip("Select between 1 and 100 notes.", parent=browser)
        return

    def inspect(col):
        if col is not collection:
            return ()
        snapshots = tuple((note_id, tuple(col.get_note(note_id).fields)) for note_id in selected)
        return lookup(snapshots)

    def done(matches):
        if aqt.mw.col is not collection or generation != collection_generation:
            return
        try:
            visible = browser.isVisible()
        except RuntimeError:
            return  # Qt disposed of the Browser while the worker was running.
        if visible:
            tooltip(f"Found {len(matches)} bundled pronunciation clips.", parent=browser)

    QueryOp(parent=aqt.mw, op=inspect, success=done).failure(
        lambda _error: tooltip("Pronunciation lookup could not finish.")
    ).run_in_background()


def add_browser_action(browser):
    menu = browser.form.menuEdit
    name = "anki_guidelines.tag_normalizer.inspect_pronunciation"
    if any(action.objectName() == name for action in menu.actions()):
        return
    action = QAction("Tag Normalizer: Inspect pronunciation clips…", menu)
    action.setObjectName(name)
    qconnect(action.triggered, lambda: check_clips(browser))
    menu.addAction(action)


def add_update_action():
    action = QAction(f"Tag Normalizer v{EDITION}: Check for updates", aqt.mw)
    qconnect(action.triggered, lambda: check_update(action))
    aqt.mw.form.menuTools.addAction(action)
    if EDITION >= 2:
        aqt.mw.addonManager.setConfigUpdatedAction(__name__, migrate_installed_config)


def register_edition():
    hooks = aqt.gui_hooks
    hooks.main_window_did_init.append(add_update_action)
    if EDITION >= 2:
        hooks.profile_did_open.append(migrate_installed_config)
        hooks.profile_will_close.append(invalidate_collection)
        hooks.collection_will_temporarily_close.append(invalidate_collection)
        hooks.browser_menus_did_init.append(add_browser_action)
