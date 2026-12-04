"""Exercise the audit's bounded directory check without importing add-on code."""

from pathlib import Path
import runpy
from tempfile import TemporaryDirectory
import unittest


SCRIPT = Path(__file__).resolve().parents[2] / "skills" / "anki-addon-audit" / "scripts" / "preflight.py"
PREFLIGHT = runpy.run_path(str(SCRIPT))["inspect"]


class AuditPreflightTests(unittest.TestCase):
    def test_recognizes_manifestless_old_and_new_addons(self):
        for source in ("from aqt import gui_hooks", "from anki.hooks import addHook", "from anki import hooks"):
            with self.subTest(source=source), TemporaryDirectory() as directory:
                root = Path(directory)
                (root / "__init__.py").write_text("from .entry import register", encoding="utf-8")
                (root / "entry.py").write_text(source, encoding="utf-8")
                self.assertTrue(PREFLIGHT(root)[0])

    def test_manifest_with_entry_point_is_enough(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "manifest.json").write_text('{"package":"demo","name":"Demo"}', encoding="utf-8")
            self.assertFalse(PREFLIGHT(root)[0])
            (root / "__init__.py").touch()
            self.assertTrue(PREFLIGHT(root)[0])

    def test_requires_the_package_root_and_ignores_docstrings(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "__init__.py").write_text('"""Example:\nfrom aqt import mw\n"""\n', encoding="utf-8")
            addon = root / "addon"
            addon.mkdir()
            (addon / "__init__.py").write_text("import aqt", encoding="utf-8")
            self.assertFalse(PREFLIGHT(root)[0])
            self.assertTrue(PREFLIGHT(addon)[0])

    def test_does_not_follow_symlinked_entry_modules(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            addon = root / "addon"
            addon.mkdir()
            (addon / "__init__.py").touch()
            external = root / "external.py"
            external.write_text("import aqt", encoding="utf-8")
            (addon / "alias.py").symlink_to(external)
            self.assertFalse(PREFLIGHT(addon)[0])
