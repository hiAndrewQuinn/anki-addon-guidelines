#!/usr/bin/env python3
"""Identify an Anki package root with a bounded, read-only local check."""

import argparse
from collections import deque
import io
from itertools import islice
import json
from pathlib import Path
import tokenize


READ_LIMIT = 8192
ENTRY_LIMIT = 24
MODULE_LIMIT = 6
ANKI_IMPORTS = {
    ("from", "aqt"),
    ("import", "aqt"),
    ("from", "anki", ".", "hooks"),
    ("import", "anki", ".", "hooks"),
    ("from", "anki", "import", "hooks"),
}


def has_anki_import(data):
    tokens = deque(maxlen=4)
    source = io.StringIO(data[:READ_LIMIT].decode("utf-8", errors="replace"))
    try:
        for token in tokenize.generate_tokens(source.readline):
            if token.type in (tokenize.NAME, tokenize.OP):
                tokens.append(token.string)
                if tuple(tokens)[-2:] in ANKI_IMPORTS or tuple(tokens) in ANKI_IMPORTS:
                    return True
            elif token.type not in (tokenize.INDENT, tokenize.DEDENT, tokenize.NL):
                tokens.clear()
    except (tokenize.TokenError, SyntaxError):
        # A long file can end in the middle of a token within the read budget.
        pass
    return False


def read_small(path):
    if path.is_symlink() or not path.is_file():
        return None
    with path.open("rb") as source:
        return source.read(READ_LIMIT + 1)


def has_manifest(root):
    data = read_small(root / "manifest.json")
    if not data or len(data) > READ_LIMIT:
        return False
    try:
        manifest = json.loads(data)
    except (ValueError, UnicodeError):
        return False
    return isinstance(manifest, dict) and all(
        isinstance(manifest.get(key), str) and manifest[key].strip()
        for key in ("package", "name")
    )


def inspect(root):
    if not root.is_dir():
        return False, "Directory does not exist or is inaccessible."
    entrypoint = root / "__init__.py"
    if entrypoint.is_symlink() or not entrypoint.is_file():
        return False, "No regular __init__.py at this directory level."
    if has_manifest(root):
        return True, "Found a root entry point and Anki package metadata."
    modules = (
        path for path in islice(root.iterdir(), ENTRY_LIMIT)
        if path.suffix == ".py" and path != entrypoint
    )
    for source in (entrypoint, *islice(modules, MODULE_LIMIT)):
        data = read_small(source)
        if data and has_anki_import(data):
            return True, f"Found a root entry point and an Anki import in {source.name}."
    return False, "No Anki package metadata or clear Anki imports in the sampled entry modules."


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", nargs="?", type=Path, default=Path.cwd())
    args = parser.parse_args()
    root = args.directory.absolute()
    try:
        root = root.resolve()
        recognized, reason = inspect(root)
    except (OSError, RuntimeError):
        recognized, reason = False, "Could not read the proposed directory."
    print(json.dumps({"directory": str(root), "recognized": recognized, "reason": reason}))


if __name__ == "__main__":
    main()
