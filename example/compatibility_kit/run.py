"""Smoke-test known .ankiaddon release archives in disposable Anki desktop profiles."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import BadZipFile, ZipFile

if __package__:
    from .kit_profile import seed_profile
else:
    from kit_profile import seed_profile

ROOT = Path(__file__).resolve().parent
SENTINEL = "anki-guidelines-compatibility-probe.txt"
HARNESS = "guidelines_compatibility_probe"


def version_tuple(version):
    if not re.fullmatch(r"[0-9]+\.[0-9]+(?:\.[0-9]+)?", version):
        raise ValueError(f"Expected a stable Anki version, got {version!r}")
    parts = tuple(map(int, version.split(".")))
    return parts + (0,) if len(parts) == 2 else parts


def archive_info(path):
    with ZipFile(path) as archive:
        manifest = json.loads(archive.read("manifest.json"))
        if "__init__.py" not in archive.namelist():
            raise ValueError(f"{path.name} has no top-level __init__.py")
    package = manifest["package"]
    if not isinstance(package, str) or not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]*", package):
        raise ValueError(f"{path.name} has an invalid package name")
    if package == HARNESS:
        raise ValueError("This package name is reserved for the test harness")
    return {"package": package, "archive": path.name, "sha256": digest_file(path)}


def digest_file(path):
    digest = sha256()
    with path.open("rb") as file:
        for block in iter(lambda: file.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


def stage_input(source, directory):
    directory.mkdir()
    return Path(shutil.copyfile(source, directory / source.name)).resolve()


def runtime_argument(value):
    expected, separator, launcher = value.partition("=")
    if not separator or not launcher:
        raise argparse.ArgumentTypeError("Use VERSION=EXECUTABLE, for example 24.06.3=anki")
    try:
        version_tuple(expected)
    except ValueError as error:
        raise argparse.ArgumentTypeError(str(error)) from error
    resolved = shutil.which(launcher)
    if resolved is None:
        raise argparse.ArgumentTypeError(f"Cannot execute {launcher}")
    return expected, os.path.abspath(resolved)


def config_argument(path):
    with Path(path).open(encoding="utf-8") as file:
        value = json.load(file)
    if not isinstance(value, dict) or not value:
        raise ValueError(f"{path} must contain a nonempty JSON object")
    return value


def new_profile(root):
    base = root / "base"
    harness = base / "addons21" / HARNESS
    harness.mkdir(parents=True)
    shutil.copyfile(ROOT / "probe.py", harness / "__init__.py")
    (root / "home").mkdir()
    (root / "runtime").mkdir(mode=0o700)
    seed_profile(base)
    return base


def launch(binary, environment, args, index, mode, root, base, phase, **spec):
    spec_path = root / "spec.json"
    result_path = root / "result.json"
    if result_path.exists():
        result_path.unlink()
    spec_path.write_text(json.dumps({
        **spec, "phase": phase, "result_path": str(result_path), "sentinel": SENTINEL,
    }), encoding="utf-8")

    log_path = args.logs / f"matrix-{index}-{mode}-{phase}.log" if args.logs else os.devnull
    try:
        with open(log_path, "w", encoding="utf-8") as log:
            completed = subprocess.run(
                [binary, "-b", str(base), "-p", "Smoke Test"], cwd=root,
                env={**environment, "ANKI_GUIDELINES_COMPAT_SPEC": str(spec_path)},
                stdout=log, stderr=subprocess.STDOUT, timeout=args.timeout,
            )
    except subprocess.TimeoutExpired:
        return {"phase": phase, "status": "failed", "error": "Anki launch or check timed out"}
    except OSError as error:
        return {"phase": phase, "status": "failed", "error": type(error).__name__}

    if not result_path.exists():
        return {"phase": phase, "status": "failed", "error": f"No report from Anki (exit {completed.returncode})"}
    result = json.loads(result_path.read_text(encoding="utf-8"))
    if completed.returncode and result["status"] == "passed":
        result.update(status="failed", error=f"Anki exited with status {completed.returncode}")
    return result


def run_scenario(runtime, args, index, mode, spec):
    expected, binary = runtime
    with TemporaryDirectory(prefix="anki-compatibility-kit-") as directory:
        root = Path(directory)
        base = new_profile(root)
        # Borrow the Anki installation, while keeping caches and profile data disposable.
        environment = {
            "PATH": os.environ.get("PATH", os.defpath),
            "LANG": os.environ.get("LANG", "C.UTF-8"),
            "HOME": str(root / "home"),
            "XDG_DATA_HOME": str(root / "data"),
            "XDG_CONFIG_HOME": str(root / "config"),
            "XDG_CACHE_HOME": str(root / "cache"),
            "XDG_RUNTIME_DIR": str(root / "runtime"),
            "TMPDIR": str(root / "runtime"),
            "QT_QPA_PLATFORM": "offscreen",
        }
        stages = (
            ("install_previous", "replace_previous", "verify_upgrade")
            if mode == "upgrade" else ("install_current", "verify_fresh")
        )
        results = []
        for stage in stages:
            result = launch(binary, environment, args, index, mode, root, base, stage, **spec)
            results.append(result)
            observed = result.get("runtime")
            if observed and version_tuple(observed["anki"]) != version_tuple(expected):
                result.update(status="failed", error=f"Expected Anki {expected}, observed {observed['anki']}")
            if result["status"] != "passed":
                break
        return {
            "requested_anki": expected, "scenario": mode,
            "status": "passed" if len(results) == len(stages) and all(
                result["status"] == "passed" for result in results
            ) else "failed",
            "stages": results,
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--anki", type=runtime_argument, action="append", required=True, metavar="VERSION=EXECUTABLE")
    parser.add_argument("--artifact", type=Path, required=True)
    parser.add_argument("--previous", type=Path, help="Older archive with the same package identity")
    parser.add_argument("--fixture", type=Path, help="Synthetic .apkg imported before the add-on is loaded")
    parser.add_argument("--check", type=Path, help="Trusted Python file exporting check(context)")
    parser.add_argument("--case", action="append", default=[], help="Select a named case in the feature probe")
    parser.add_argument("--config", type=Path, help="JSON overrides to seed under --previous")
    parser.add_argument("--expect-config", type=Path, help="JSON subset to check after the upgrade, defaults to --config")
    parser.add_argument("--logs", type=Path, help="Optionally retain Anki console logs in this directory")
    parser.add_argument("--timeout", type=int, default=45, help="Seconds allowed for each Anki process")
    args = parser.parse_args()
    if platform.system() != "Linux":
        parser.error("this launcher uses headless Linux Qt")
    if args.timeout < 1:
        parser.error("--timeout must be positive")
    if args.case and not args.check:
        parser.error("--case requires --check")
    if not args.previous and (args.config or args.expect_config):
        parser.error("--config and --expect-config require --previous")

    with TemporaryDirectory(prefix="anki-compatibility-inputs-") as directory:
        root = Path(directory)
        try:
            artifact = stage_input(args.artifact, root / "current")
            previous = stage_input(args.previous, root / "previous") if args.previous else None
            fixture = stage_input(args.fixture, root / "fixture") if args.fixture else None
            feature_probe = stage_input(args.check, root / "check") if args.check else None
            artifacts = {"current": archive_info(artifact)}
            if previous:
                artifacts["previous"] = archive_info(previous)
                if artifacts["previous"]["package"] != artifacts["current"]["package"]:
                    parser.error("both archives must use the same package identity")

            overrides = config_argument(args.config) if args.config else None
            expected = config_argument(args.expect_config) if args.expect_config else overrides
            spec = {
                "package": artifacts["current"]["package"],
                "artifact": str(artifact),
                "previous": str(previous) if previous else None,
                "fixture": str(fixture) if fixture else None,
                "check": str(feature_probe) if feature_probe else None,
                "overrides": overrides,
                "expected": expected,
                "cases": args.case,
            }
            if args.logs:
                args.logs.mkdir(parents=True, exist_ok=True)
        except (BadZipFile, OSError, KeyError, ValueError, TypeError) as error:
            parser.error(str(error))

        scenarios = ("fresh", "upgrade") if previous else ("fresh",)
        runs = [
            run_scenario(runtime, args, index, mode, spec)
            for index, runtime in enumerate(args.anki, start=1)
            for mode in scenarios
        ]
        evidence = {}
        for label, file in (("fixture", fixture), ("feature_probe", feature_probe)):
            if file:
                evidence[label] = {"name": file.name, "sha256": digest_file(file)}

    print(json.dumps({
        "schema": 1, "artifacts": artifacts, **evidence, "cases": args.case, "runs": runs,
    }, ensure_ascii=False, indent=2))
    return 0 if all(row["status"] == "passed" for row in runs) else 1


if __name__ == "__main__":
    sys.exit(main())
