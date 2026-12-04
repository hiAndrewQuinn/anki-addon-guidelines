"""Exercise the reviewer and both upgrade directions with Anki itself."""

import os
from pathlib import Path


def register_smoke():
    from time import monotonic
    import traceback
    from types import SimpleNamespace

    import aqt
    from anki.collection import ImportAnkiPackageOptions, ImportAnkiPackageRequest
    from aqt import update
    from aqt.addons import InstallOk
    from aqt.qt import QApplication, QTimer

    update.check_for_update = lambda: None
    package = "guidelines_tag_normalizer"
    downloads = Path(os.environ["GUIDELINES_DOWNLOADS"])
    phase = int(os.environ["GUIDELINES_PHASE"])
    if phase < 4:
        from guidelines_pronunciation import review
        from guidelines_tag_normalizer import edition

    def exercise():
        col = aqt.mw.col
        manager = aqt.mw.addonManager
        personal = Path(manager.addonsFolder(package)) / "user_files" / "personal.txt"
        marker = "A customized file survives."
        if phase < 4:
            assert edition.EDITION == (2 if phase == 2 else 1)

        def install(version):
            result = manager.install(str(downloads / f"tag_normalizer_v{version}.ankiaddon"))
            assert isinstance(result, InstallOk) and result.compatible, result

        if phase == 1:
            manager.writeConfig(package, {"preview_limit": 7, "fixture_override": "keep"})
            personal.write_text(marker, encoding="utf-8")
            messages = []

            def failed_check(_version):
                raise ValueError("Malformed metadata fixture")

            edition.available_release = failed_check
            edition.tooltip = lambda message: messages.append(message)
            update_action = next(action for action in aqt.mw.form.menuTools.actions()
                                 if action.text() == "Tag Normalizer v1: Check for updates")
            update_action.trigger()
            assert not update_action.isEnabled()
            yield lambda: bool(messages)
            assert update_action.isEnabled()
            assert "current version remains installed" in messages[0]

            install(2)
            assert edition.EDITION == 1 and personal.read_text() == marker
            assert manager.getConfig(package)["preview_limit"] == 7
        elif phase == 2:
            config = manager.getConfig(package)
            assert config["preview"]["limit"] == config["preview_limit"] == 7, config
            assert config["fixture_override"] == "keep"
            config["preview"]["limit"] = 9
            manager.writeConfig(package, config)
            manager.configUpdatedAction(package)(config)
            assert manager.getConfig(package)["preview_limit"] == 9
            assert personal.read_text() == marker
            col.import_anki_package(ImportAnkiPackageRequest(
                package_path=str(downloads / "guidelines_pronunciation.apkg"),
                options=ImportAnkiPackageOptions(),
            ))
            deck = col.decks.by_name("Guidelines Pronunciation Demo")
            browser = aqt.dialogs.open("Browser", aqt.mw)
            browser.search_for("tag:guidelines_demo::pronunciation")
            browser.table.select_all()
            messages = []
            edition.tooltip = lambda message, **_kwargs: messages.append(message)
            element = next(action for action in browser.form.menuEdit.actions()
                           if action.objectName() == "anki_guidelines.tag_normalizer.inspect_pronunciation")
            element.trigger()
            yield lambda: bool(messages)
            assert messages == ["Found 2 bundled pronunciation clips."]

            # Test the normal absence path without activating a disabled add-on.
            import sys
            provider = sys.modules.pop("guidelines_pronunciation")
            try:
                element.trigger()
                assert "unavailable" in messages[-1]
            finally:
                sys.modules["guidelines_pronunciation"] = provider
            browser.close()

            col.decks.select(deck["id"])
            aqt.mw.moveToState("review")
            reviewer = aqt.mw.reviewer
            reviewer._showAnswer()
            controller = review.controller
            request = controller.active
            assert request is not None
            before = col.get_card(request.card_id)
            queued = []
            review.av_player = SimpleNamespace(
                current_player=None, queue_is_empty=lambda: True, append_tags=queued.extend,
            )
            message = f"{review.BRIDGE}{request.generation}"
            assert controller.receive((False, None), message, reviewer) == (True, None)
            yield lambda: not controller.pending
            assert len(queued) == 1 and Path(queued[0].filename).exists()
            after = col.get_card(request.card_id)
            assert (after.reps, after.due, after.queue, after.ivl) == (before.reps, before.due, before.queue, before.ivl)

            controller.receive((False, None), message, reviewer)
            aqt.mw.moveToState("deckBrowser")
            yield lambda: not controller.pending
            assert len(queued) == 1 and "discarded_stale_render" in controller.history[-1]
            install(1)
            assert edition.EDITION == 2
        elif phase == 3:
            assert manager.getConfig(package)["preview_limit"] == 9
            assert personal.read_text() == marker
            note = col.get_note(col.find_notes("Front:kiitos")[0])
            note.add_tag("guidelines_demo::kept_after_uninstall")
            col.update_note(note)
            manager.deleteAddon(package)
            manager.deleteAddon("guidelines_pronunciation")
        else:
            import sys
            assert package not in sys.modules and "guidelines_pronunciation" not in sys.modules
            note_id = col.find_notes("tag:guidelines_demo::kept_after_uninstall")[0]
            card = col.get_card(col.find_cards(f"nid:{note_id}")[0])
            assert card.answer_av_tags()[0].filename == "guidelines-kiitos.wav"
            assert (Path(col.media.dir()) / "guidelines-kiitos.wav").is_file()

    def start():
        steps = exercise()

        def advance(predicate=lambda: True, deadline=None):
            try:
                if not predicate():
                    if monotonic() >= deadline:
                        raise TimeoutError("Timed out waiting for follow-up operation")
                    QTimer.singleShot(30, lambda: advance(predicate, deadline))
                    return
                next_predicate = next(steps)
                QTimer.singleShot(30, lambda: advance(next_predicate, monotonic() + 8))
            except StopIteration:
                print(f"Verified follow-up phase {phase}", flush=True)
                aqt.mw.close()
            except Exception:
                traceback.print_exc()
                QApplication.instance().exit(1)

        advance()

    aqt.gui_hooks.profile_did_open.append(lambda: QTimer.singleShot(250, start))


def run():
    from desktop_smoke import seed_profile
    import shutil
    import subprocess
    from tempfile import TemporaryDirectory
    from zipfile import ZipFile

    downloads = Path(__file__).resolve().parents[2] / "docs" / "downloads"
    with TemporaryDirectory(prefix="guidelines-followup-") as directory:
        root = Path(directory)
        base = root / "base"
        addons = base / "addons21"
        runtime = root / "runtime"
        runtime.mkdir(mode=0o700)
        addons.mkdir(parents=True)
        for package, archive in (
            ("guidelines_tag_normalizer", "tag_normalizer_v1.ankiaddon"),
            ("guidelines_pronunciation", "guidelines_pronunciation.ankiaddon"),
        ):
            with ZipFile(downloads / archive) as file:
                file.extractall(addons / package)
        harness = addons / "guidelines_followup_test"
        harness.mkdir()
        shutil.copyfile(__file__, harness / "__init__.py")
        seed_profile(base)
        env = {
            **os.environ,
            "QT_QPA_PLATFORM": "offscreen",
            "XDG_RUNTIME_DIR": str(runtime),
            "XDG_DATA_HOME": str(root / "xdg-data"),
            "XDG_CACHE_HOME": str(root / "xdg-cache"),
            "TMPDIR": str(runtime),
            "GUIDELINES_DOWNLOADS": str(downloads),
        }
        env.pop("WAYLAND_DISPLAY", None)
        for phase in (1, 2, 3, 4):
            env["GUIDELINES_PHASE"] = str(phase)
            subprocess.run(
                ["anki", "-b", str(base), "-p", "Smoke Test"], env=env, check=True, timeout=30
            )


if __name__ == "__main__":
    run()
elif "GUIDELINES_DOWNLOADS" in os.environ:
    register_smoke()
