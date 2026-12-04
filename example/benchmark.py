"""Compare planners with and without Anki collection reads and writes."""

import argparse
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter

from anki.collection import Collection

from guidelines_tag_normalizer.backend import native_planner
from guidelines_tag_normalizer.collection import CollectionScope, apply_edits, read_snapshots
from guidelines_tag_normalizer.planner import SOURCE_TAG, TARGET_TAG, Snapshot, plan_tags


def timed(call):
    start = perf_counter()
    result = call()
    return result, (perf_counter() - start) * 1000


def measure(col, ids, planner):
    scope = CollectionScope(col)
    snapshot, read_ms = timed(lambda: read_snapshots(col, ids, scope))
    edits, plan_ms = timed(lambda: planner(snapshot))
    _, write_ms = timed(lambda: apply_edits(col, edits, scope))
    col.undo()
    return read_ms, plan_ms, write_ms, read_ms + plan_ms + write_ms


def benchmark_collection(size, repeats, native):
    with TemporaryDirectory(prefix="anki-guidelines-benchmark-") as folder:
        col = Collection(str(Path(folder) / "setup.anki2"))
        try:
            model = col.models.by_name("Basic")
            deck = col.decks.id("Default")
            ids = []
            for index in range(size):
                note = col.new_note(model)
                note["Front"] = str(index)
                note.tags = [SOURCE_TAG if index % 2 == 0 else TARGET_TAG, "reading"]
                col.add_note(note, deck)
                ids.append(note.id)
            ids = tuple(ids)
            measure(col, ids, plan_tags)
            measure(col, ids, native)
            samples = {"Python": [], "Rust": []}
            for repeat in range(repeats):
                batch = [("Python", plan_tags), ("Rust", native)]
                for name, planner in batch if repeat % 2 == 0 else reversed(batch):
                    samples[name].append(measure(col, ids, planner))
            for name, timings in samples.items():
                print(name, " · ".join(
                    describe(stage, values)
                    for stage, values in zip(("read", "plan", "write", "total"), zip(*timings))
                ))
        finally:
            col.close()


def describe(label, samples):
    return f"{label} {median(samples):.2f} ms [{min(samples):.2f}–{max(samples):.2f}]"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--planner-size", type=int, default=20_000)
    parser.add_argument("--collection-size", type=int, default=1_000)
    parser.add_argument("--repeats", type=int, default=7)
    args = parser.parse_args()
    native = native_planner()
    if native is None:
        parser.error("build and place the optional extension inside guidelines_tag_normalizer first")
    if min(args.planner_size, args.collection_size, args.repeats) < 1:
        parser.error("sizes and repetitions must be positive")

    snapshots = tuple(
        Snapshot(index, (SOURCE_TAG if index % 2 == 0 else TARGET_TAG, "reading"))
        for index in range(args.planner_size)
    )
    assert native(snapshots) == plan_tags(snapshots)
    print(f"Planner only, {args.planner_size} notes (median [range])")
    for name, planner in (("Python", plan_tags), ("Rust", native)):
        print(name, describe("plan", [timed(lambda: planner(snapshots))[1] for _ in range(args.repeats)]))
    print(f"Collection-backed, {args.collection_size} notes (median [range])")
    benchmark_collection(args.collection_size, args.repeats, native)


if __name__ == "__main__":
    main()
