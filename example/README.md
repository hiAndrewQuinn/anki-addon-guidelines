# Tag Normalizer worked example

Start with the [installation and walkthrough](https://hiandrewquinn.github.io/anki-addon-guidelines/guides/worked-example.html). The source is split into a pure planner and workflow, an Anki collection adapter, and a Qt controller. The companion add-on uses the same Browser menu and reviewer filter and can mutate one fixture note to demonstrate stale-preview detection.

## Build the demonstration

Use a Python environment with the Anki 24.06.3 collection package installed. From the repository root:

```sh
python -m pip install 'anki==24.6.3'
python example/build_artifacts.py
PYTHONPATH=example python -m unittest discover -s example/tests -v
PYTHONPATH=example python example/tests/sync_smoke.py
```

The build produces two portable `.ankiaddon` archives and a synthetic deck in `docs/downloads/`. The sync test uses two temporary collections, a temporary account, and a loopback-only server. It does not need an AnkiWeb account.

On Linux with Anki 24.06.3 installed, run the disposable desktop smoke test:

```sh
python example/tests/desktop_smoke.py --anki anki
```

The test seeds a new temporary profile, loads the exact archive contents, opens the Browser, and exercises both integrations together. A test-only add-on drives Qt and suppresses Anki's update check. The production add-ons do not patch Anki.

## Build the optional Rust planner

Install Rust and Maturin in your development environment. From `example/native`:

```sh
cargo test --release --locked
maturin build --release --locked --out dist
```

Unpack the wheel and copy the compiled `_native.abi3.so` on Linux or macOS, or the `_native.pyd` on Windows, into `example/guidelines_tag_normalizer/`. Use the compiled module from the wheel's `_native/` directory, keeping the resulting file name. For a test installation in Anki, place that same file next to the installed add-on's `__init__.py` and restart. The preview reports the planner it used. The module is optional and is loaded only when planning starts.

The verified build is Linux x86-64. Build and smoke-test each other platform separately. The portable `.ankiaddon` archives intentionally contain no native binaries.

From the repository root, with the Anki collection package available:

```sh
python example/benchmark.py --repeats 11
python example/tests/desktop_smoke.py --native-extension example/guidelines_tag_normalizer/_native.abi3.so
```

The benchmark uses a temporary collection, checks planner parity on generated snapshots, and reports the median and range for planning alone and for collection-backed reads, planning, and writes.
