"""Prepare the temporary Anki Qt profile for a headless Linux launch."""

import pickle
import sqlite3


def seed_profile(base):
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
