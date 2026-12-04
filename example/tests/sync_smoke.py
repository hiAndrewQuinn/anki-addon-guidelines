"""Verify that the tag edit syncs between two disposable collections on loopback."""

import os
from pathlib import Path
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic, sleep

from anki.collection import Collection, ImportAnkiPackageOptions, ImportAnkiPackageRequest

from guidelines_tag_normalizer.collection import CollectionScope, apply_edits, read_snapshots
from guidelines_tag_normalizer.planner import SOURCE_TAG, TARGET_TAG, plan_tags


def server_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def wait_ready(server, port):
    deadline = monotonic() + 10
    while monotonic() < deadline:
        if server.poll() is not None:
            raise RuntimeError("The test sync server exited during startup")
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=.2):
                return
        except ConnectionRefusedError:
            sleep(.05)
    raise TimeoutError("The test sync server never became ready")


def full_sync(collection, auth, *, upload):
    collection.close_for_full_sync()
    collection.full_upload_or_download(auth=auth, server_usn=None, upload=upload)
    collection.reopen(after_full_sync=True)


def exercise(root, endpoint):
    deck = Path(__file__).resolve().parents[2] / "docs" / "downloads" / "guidelines_demo.apkg"
    sender = Collection(str(root / "sender.anki2"))
    recipient = Collection(str(root / "recipient.anki2"))
    try:
        sender.import_anki_package(ImportAnkiPackageRequest(
            package_path=str(deck),
            options=ImportAnkiPackageOptions(),
        ))
        sender_auth = sender.sync_login("fixture", "temporary", endpoint)
        recipient_auth = recipient.sync_login("fixture", "temporary", endpoint)
        full_sync(sender, sender_auth, upload=True)
        full_sync(recipient, recipient_auth, upload=False)

        ids = tuple(sender.find_notes("tag:guidelines_demo::fixture"))
        scope = CollectionScope(sender)
        assert len(recipient.find_notes(f"tag:{SOURCE_TAG}")) == 3
        apply_edits(sender, plan_tags(read_snapshots(sender, ids, scope)), scope)
        sender.sync_collection(sender_auth, sync_media=False)
        recipient.sync_collection(recipient_auth, sync_media=False)
        assert not recipient.find_notes(f"tag:{SOURCE_TAG}")
        assert len(recipient.find_notes(f"tag:{TARGET_TAG}")) == 4
        assert len(recipient.find_notes("tag:guidelines_demo::fixture tag:listening")) == 1
        print("Verified initial full sync and incremental tag sync between disposable collections.")
    finally:
        recipient.close()
        sender.close()


def main():
    with TemporaryDirectory(prefix="anki-guidelines-sync-") as directory:
        root = Path(directory)
        port = server_port()
        env = {
            **os.environ,
            "SYNC_HOST": "127.0.0.1",
            "SYNC_PORT": str(port),
            "SYNC_BASE": str(root / "server"),
            "SYNC_USER1": "fixture:temporary",
        }
        with subprocess.Popen([sys.executable, "-m", "anki.syncserver"], env=env) as server:
            try:
                wait_ready(server, port)
                exercise(root, f"http://127.0.0.1:{port}/")
            finally:
                server.terminate()
                server.wait(timeout=10)


if __name__ == "__main__":
    main()
