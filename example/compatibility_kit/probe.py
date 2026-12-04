"""Run inside the disposable Anki process and report observations to the launcher."""

import json
import os
from pathlib import Path
import platform
from types import SimpleNamespace
import runpy
import sys
from time import monotonic
import traceback

import aqt
from anki.buildinfo import version
from anki.collection import ImportAnkiPackageOptions, ImportAnkiPackageRequest
from aqt.addons import InstallOk
from aqt.qt import QApplication, QEventLoop, QTimer, qVersion


def contains(actual, expected):
    if isinstance(expected, dict):
        return isinstance(actual, dict) and all(
            key in actual and contains(actual[key], value) for key, value in expected.items()
        )
    return type(actual) is type(expected) and actual == expected


def wait_until(predicate, timeout=6):
    loop = QEventLoop()
    deadline = monotonic() + timeout
    timer = QTimer()
    timer.setInterval(25)
    errors = []

    def poll():
        try:
            if predicate() or monotonic() >= deadline:
                loop.quit()
        except Exception as error:
            errors.append(error)
            loop.quit()

    timer.timeout.connect(poll)
    try:
        if not predicate():
            timer.start()
            loop.exec()
        if errors:
            raise errors[0]
        return bool(predicate())
    finally:
        timer.stop()


def run(spec):
    mw = aqt.mw
    manager = mw.addonManager
    package = spec["package"]
    phase = spec["phase"]
    report = {
        "phase": phase, "status": "passed", "checks": [],
        "runtime": {
            "anki": version, "python": platform.python_version(),
            "qt": qVersion(), "os": platform.system(), "arch": platform.machine(),
        },
    }

    def check(label, condition):
        report["checks"].append({"name": label, "passed": bool(condition)})
        if not condition:
            raise AssertionError(label)

    def install(path):
        result = manager.install(path)
        check("Anki accepted the release archive", isinstance(result, InstallOk))
        check("Anki marked the installed release compatible", manager.addon_meta(package).compatible())

    def seed_fixture():
        if spec["fixture"]:
            mw.col.import_anki_package(ImportAnkiPackageRequest(
                package_path=spec["fixture"], options=ImportAnkiPackageOptions(),
            ))
            check("Synthetic fixture imported", True)

    try:
        if phase in ("install_previous", "install_current"):
            seed_fixture()
            install(spec["previous"] if phase == "install_previous" else spec["artifact"])
        else:
            check("The installed add-on was imported at launch", package in sys.modules)
            if phase == "replace_previous":
                user_file = Path(manager.addonsFolder(package)) / "user_files" / spec["sentinel"]
                user_file.parent.mkdir(exist_ok=True)
                check("Fixture filename is available", not user_file.exists())
                user_file.write_text("Compatibility Kit sentinel", encoding="utf-8")
                if spec["overrides"] is not None:
                    config = manager.getConfig(package)
                    check("Previous release exposes editable config", isinstance(config, dict))
                    config.update(spec["overrides"])
                    manager.writeConfig(package, config)
                install(spec["artifact"])
            else:
                if phase == "verify_upgrade":
                    user_file = Path(manager.addonsFolder(package)) / "user_files" / spec["sentinel"]
                    check("Upgrade preserved the user file", user_file.is_file() and
                          user_file.read_text(encoding="utf-8") == "Compatibility Kit sentinel")
                    if spec["expected"] is not None:
                        check("Config matches expected values",
                              contains(manager.getConfig(package), spec["expected"]))
                if spec["check"]:
                    feature = runpy.run_path(spec["check"])["check"]
                    feature(SimpleNamespace(
                        mw=mw, package=package, scenario=phase, assert_check=check,
                        cases=tuple(spec["cases"]), wait_until=wait_until,
                    ))
                    check("Feature probe completed", True)
    except Exception as error:
        report.update(status="failed", error=type(error).__name__)
        traceback.print_exc()

    Path(spec["result_path"]).write_text(json.dumps(report), encoding="utf-8")
    if report["status"] == "passed":
        mw.close()
    else:
        QApplication.instance().exit(1)


started = False


def start():
    global started
    if started:
        return
    started = True
    spec = json.loads(Path(os.environ["ANKI_GUIDELINES_COMPAT_SPEC"]).read_text(encoding="utf-8"))
    QTimer.singleShot(300, lambda: run(spec))


if "ANKI_GUIDELINES_COMPAT_SPEC" in os.environ:
    # Disable Anki's desktop update prompt in the disposable test process.
    try:
        from aqt import update
    except ImportError:
        pass
    else:
        update.check_for_update = lambda: None
    aqt.gui_hooks.profile_did_open.append(start)
