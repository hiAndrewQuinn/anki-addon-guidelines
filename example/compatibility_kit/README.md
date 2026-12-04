# Anki Compatibility Kit

This kit runs a released `.ankiaddon` through the real Anki desktop installer in temporary Linux Qt profiles. The launcher needs Python 3.9 or later and locally installed Anki executables. Use a disposable machine or runner for unfamiliar code. Temporary profiles isolate collection data, and the launcher gives Anki a temporary home. Add-ons and feature probes still execute code under your OS account.

## Run the bundled example

From the downloaded kit directory:

```sh
python3 run.py \
  --anki 24.06.3=anki \
  --artifact fixtures/tag_normalizer_v2.ankiaddon \
  --previous fixtures/tag_normalizer_v1.ankiaddon \
  --fixture fixtures/guidelines_demo.apkg \
  --check example_probe.py \
  --config example-config.json \
  --expect-config example-expected-config.json > report.json
```

A checkout has the same scripts in `example/compatibility_kit/` and the archives under `docs/downloads/`. The example checks the Browser command, previews and applies three changes, undoes them, and checks that v2 retained v1's override and a synthetic user file.

## Use it for your release

- Supply the exact candidate archive, including its root `manifest.json`, and repeat `--anki VERSION=/path/to/anki` for each installed runtime. Point to the installed runtime executable on systems where the launcher downloads or selects a runtime.
- Add `--previous` for an upgrade with matching package identity. Add `--config` to seed a JSON object of overrides and `--expect-config` for the expected subset after migration. Keep both synthetic. The upgrade also checks a sentinel in `user_files`.
- Import an optional disposable deck with `--fixture`. Use a self-contained `--check` file with `def check(context)`. Call `context.assert_check("short description", condition)` for each expected behavior. The context provides `mw`, the installed package name, and the phase `verify_fresh` or `verify_upgrade`. Commands that start background work need to let Qt process events, as shown in the example probe.
- Use `--case NAME` to select cases when a feature probe supports them. Keep the JSON report and the tested artifacts together. Capture standard output to a file in CI. The command exits nonzero if any case fails, even when later cases still run. Use `--logs` on a disposable runner if you need console diagnostics. Review those logs before sharing.

Each report includes the artifact, fixture, and probe hashes where applicable, the requested version, the runtime's Anki, Python, and Qt versions, the OS and architecture, and stage-by-stage assertions. A version mismatch fails the row. A run without a feature probe verifies installation and startup, plus the requested upgrade checks. Add feature-specific tests and manual platform checks for the behavior you want to claim.

The bundled desktop run was verified on Linux x86-64 with Anki 24.06.3 and 26.09.5. Add a row only when you have its executable available. Screen-reader behavior, physical audio, visual appearance, and other operating systems need their own verification.
