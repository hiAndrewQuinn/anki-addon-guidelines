# Anki Compatibility Kit

> Run the exact release archive in disposable Anki desktop profiles and keep the result with your release.

The downloadable kit includes a standard-library Python launcher, a feature probe, the example upgrade archives, and synthetic fixture decks. It installs through Anki's own add-on manager, restarts into the installed code, and reports what each run verifies.

## Run the bundled exercise

[Download the Compatibility Kit](../downloads/anki-compatibility-kit.zip) · [See the example evidence report](../downloads/compatibility-example-report.json)

Use a Linux machine with Python 3.9 or later and Anki Desktop already installed. Unpack the download and run from its directory:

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

The example verifies a fresh installation and an upgrade. It exercises the Browser action, previews and applies three tag changes, undoes them, and checks configuration and user-file retention. Use a disposable machine or runner for unfamiliar archives. The profiles are temporary, while the add-on and feature probe still run with the process's OS permissions.

## Make a matrix for your release

Repeat `--anki VERSION=/path/to/anki` for the installed desktop runtimes you want to test, including the oldest and newest versions you claim. The tool records the version reported inside Anki and fails a mislabeled row. For Anki installations with a separate launcher, point at the already installed runtime executable.

| Input | What it adds |
| --- | --- |
| `--artifact` | Installs and starts the exact candidate archive. |
| `--previous` | Installs the preceding release separately, places a synthetic user file, upgrades, and checks what survives. |
| `--config` and `--expect-config` | Seed overrides with v1 and verify the specified values after the upgrade, including migrated fields. |
| `--fixture` and `--check` | Import disposable data and assert the behavior that matters to your users. |
| `--logs` | Retain Anki console logs for runs where you need more detail. Review them before sharing. |

The JSON records hashes for the input artifacts and the fixture and feature probe when supplied. Each stage reports the runtime Anki, Python, and Qt versions, OS and architecture, and its passing or failing assertions. In CI, keep the report with the package and use the exit code to fail the job when a matrix row fails. A green run without a feature probe supports installation and startup claims. Sound output, screen readers, other platforms, and feature behavior each need checks of their own.

The example report contains real Linux x86-64 desktop runs on Anki 24.06.3 and 26.09.5. Add evidence for any other platform or Anki version you intend to list in a release.

[Shared fixtures](fixtures.md) · [Release disclosure](release-disclosure.md) · [Kit source](https://github.com/hiAndrewQuinn/anki-addon-guidelines/tree/main/example/compatibility_kit)
