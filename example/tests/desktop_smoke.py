"""Exercise the published archives in an isolated Anki 24.06.3 Qt process."""

import os
from pathlib import Path


def register_smoke_test():
    from time import monotonic
    from types import SimpleNamespace
    import traceback

    import aqt
    from aqt import update
    from anki.collection import ImportAnkiPackageOptions, ImportAnkiPackageRequest
    from aqt.qt import QApplication, QMenu, QTimer
    from guidelines_conflict_fixture import fixture
    from guidelines_tag_normalizer import ui
    from guidelines_tag_normalizer.planner import SOURCE_TAG, TARGET_TAG
    from guidelines_tag_normalizer.workflow import Closed, Idle, Ready

    def exercise():
        col = aqt.mw.col
        col.import_anki_package(ImportAnkiPackageRequest(
            package_path=os.environ["ANKI_GUIDELINES_DECK"],
            options=ImportAnkiPackageOptions(),
        ))

        card = col.get_card(col.find_cards("tag:guidelines_demo::fixture")[0])
        assert ui.DEMO_MARKER in card.answer()
        filtered = aqt.gui_hooks.card_will_show(card.answer(), card, "reviewAnswer")
        assert "Tag Normalizer demo" in filtered and "Conflict fixture" in filtered
        for first, second in (
            (ui.review_badge, fixture.review_badge), (fixture.review_badge, ui.review_badge),
        ):
            html = second(first(card.answer(), card, "reviewAnswer"), card, "reviewAnswer")
            assert html.count("Tag Normalizer demo") == html.count("Conflict fixture") == 1
            assert second(first("unrelated", None, "reviewAnswer"), None, "reviewAnswer") == "unrelated"

        browser = aqt.dialogs.open("Browser", aqt.mw)
        browser.search_for("tag:guidelines_demo::fixture")
        browser.table.select_all()
        assert len(browser.selected_notes()) == 5
        for first, second in (
            (ui.add_browser_action, fixture.add_browser_action),
            (fixture.add_browser_action, ui.add_browser_action),
        ):
            menu = QMenu(browser)
            slot = SimpleNamespace(form=SimpleNamespace(menuEdit=menu))
            first(slot)
            second(slot)
            first(slot)
            second(slot)
            assert {action.objectName() for action in menu.actions()} == {ui.ACTION_NAME, fixture.ACTION_NAME}
            assert len(menu.actions()) == 2
            menu.deleteLater()
        actions = browser.form.menuEdit.actions()
        assert [action.objectName() for action in actions].count(ui.ACTION_NAME) == 1
        assert [action.objectName() for action in actions].count(fixture.ACTION_NAME) == 1
        normalizer = next(action for action in actions if action.objectName() == ui.ACTION_NAME)
        conflict = next(action for action in actions if action.objectName() == fixture.ACTION_NAME)

        normalizer.trigger()
        dialog = next(iter(ui.dialogs))
        dialog.preview_button.click()
        yield lambda: isinstance(dialog.state, Ready)
        assert len(dialog.state.edits) == 3
        assert dialog.state.backend == os.environ["ANKI_GUIDELINES_BACKEND"]

        conflict.trigger()
        yield lambda: bool(col.find_notes(f"tag:{fixture.CONFLICT_TAG}"))
        dialog.apply_button.click()
        yield lambda: isinstance(dialog.state, Idle)
        assert "tags changed" in dialog.state.message
        assert len(col.find_notes(f"tag:{SOURCE_TAG}")) == 3

        col.undo()
        dialog.preview_button.click()
        yield lambda: isinstance(dialog.state, Ready)
        dialog.apply_button.click()
        yield lambda: isinstance(dialog.state, Idle)
        assert "Updated 3 notes" in dialog.state.message
        assert not col.find_notes(f"tag:{SOURCE_TAG}")
        assert len(col.find_notes(f"tag:{TARGET_TAG}")) == 4
        col.undo()
        assert len(col.find_notes(f"tag:{SOURCE_TAG}")) == 3

        dialog.preview_button.click()
        dialog.reject()
        normalizer.trigger()
        replacement = next(item for item in ui.dialogs if item is not dialog)
        yield lambda: not aqt.mw._background_op_count
        assert isinstance(dialog.state, Closed)
        assert isinstance(replacement.state, Idle)
        replacement.preview_button.click()
        ui.invalidate_collection(col)
        yield lambda: not aqt.mw._background_op_count
        assert replacement.scope.invalidated.is_set()
        assert isinstance(replacement.state, Closed)

    def start():
        steps = exercise()

        def advance(predicate=lambda: True, deadline=None):
            try:
                if not predicate():
                    if monotonic() >= deadline:
                        raise TimeoutError("Timed out waiting for an Anki operation")
                    QTimer.singleShot(30, lambda: advance(predicate, deadline))
                    return
                next_predicate = next(steps)
                QTimer.singleShot(30, lambda: advance(next_predicate, monotonic() + 8))
            except StopIteration:
                print("Verified both Browser menus and filters, preview, conflict, apply, Undo, and late results", flush=True)
                aqt.mw.close()
            except Exception:
                traceback.print_exc()
                QApplication.instance().exit(1)

        advance()

    # Keep the disposable test profile offline after startup.
    update.check_for_update = lambda: None
    gui_hooks = aqt.gui_hooks
    gui_hooks.profile_did_open.append(lambda: QTimer.singleShot(250, start))


def run_desktop():
    import argparse
    import pickle
    import shutil
    import sqlite3
    import subprocess
    from tempfile import TemporaryDirectory
    from zipfile import ZipFile

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--anki", default="anki")
    parser.add_argument("--native-extension", type=Path)
    args = parser.parse_args()
    downloads = Path(__file__).resolve().parents[2] / "docs" / "downloads"

    with TemporaryDirectory(prefix="anki-guidelines-qt-") as directory:
        root = Path(directory)
        base = root / "base"
        addons = base / "addons21"
        runtime = root / "runtime"
        runtime.mkdir(mode=0o700)
        addons.mkdir(parents=True)
        for package in ("guidelines_tag_normalizer", "guidelines_conflict_fixture"):
            with ZipFile(downloads / f"{package}.ankiaddon") as archive:
                archive.extractall(addons / package)
        if args.native_extension:
            shutil.copyfile(args.native_extension, addons / "guidelines_tag_normalizer" / args.native_extension.name)

        harness = addons / "guidelines_desktop_smoke"
        harness.mkdir()
        shutil.copyfile(__file__, harness / "__init__.py")

        with sqlite3.connect(base / "prefs21.db") as prefs:
            prefs.execute("create table profiles (name text primary key, data blob not null)")
            prefs.executemany("insert into profiles values (?, ?)", [
                ("_global", pickle.dumps(dict(
                    ver=0, updates=False, created=0, id=1, lastMsg=0, suppressUpdate=True,
                    firstRun=False, defaultLang="en_US", last_run_version=240603,
                ), protocol=4)),
                ("Smoke Test", pickle.dumps(dict(
                    mainWindowGeom=None, mainWindowState=None, numBackups=0, lastOptimize=0,
                    searchHistory=[], syncKey=None, syncMedia=False, autoSync=False,
                    allowHTML=False, importMode=1, lastColour="#00f", stripHTML=True,
                    deleteMedia=False,
                ), protocol=4)),
            ])
        (base / "gldriver6").write_text("software", encoding="utf-8")
        env = {
            **os.environ,
            "QT_QPA_PLATFORM": "offscreen",
            "XDG_RUNTIME_DIR": str(runtime),
            "TMPDIR": str(runtime),
            "ANKI_GUIDELINES_DECK": str(downloads / "guidelines_demo.apkg"),
            "ANKI_GUIDELINES_BACKEND": "Rust" if args.native_extension else "Python",
        }
        env.pop("WAYLAND_DISPLAY", None)
        subprocess.run(
            [args.anki, "-b", str(base), "-p", "Smoke Test"], env=env, check=True, timeout=30
        )


if __name__ == "__main__":
    run_desktop()
elif "ANKI_GUIDELINES_DECK" in os.environ:
    register_smoke_test()
