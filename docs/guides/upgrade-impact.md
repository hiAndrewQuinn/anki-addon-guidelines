# Anki upgrade impact report

> Audited on 4 December 2026 for desktop add-ons moving from 24.06.3 to 26.09.5.

This is a dated audit of selected changes with direct downstream consequences. At the audit date, 26.09.5 was the stable release. The Browser examples were checked on Linux x86-64 on both endpoints. Editor, native binary, and AnkiWeb install rows below describe checks for authors of those features.

## Changes to audit

| Area | What changed | What to exercise |
| --- | --- | --- |
| Desktop runtime and packaging | Anki 25.07 introduced the separate launcher. The 26.05 release moved off that launcher. The verified Linux builds use Python 3.9.18 and Qt 6.6.2 in 24.06.3, and Python 3.13.18 and Qt 6.11.2 in 26.09.5. | Install the exact archive against both executables. For native dependencies, import the shipped binary on each supported OS and architecture and exercise its fallback. For launcher-based installs, target the installed runtime rather than triggering a download in a test. |
| Editor hooks and webviews | The 26.09.5 hook definitions allow both legacy and new editor objects at several hooks, including `editor_did_init_buttons` and `editor_will_process_mime`. The 26.08 release notes also list fixes around add-on editor buttons and deleted webviews. | Try the legacy editor and experimental editor where supported. Use an edge-case note with a renamed field. Check button clicks, paste handling, and a pending callback after the editor closes. Keep transformations composable on either path. |
| Collection import and export | The 26.09 release cycle removed much of the legacy Python importer/exporter machinery. Compatibility wrappers were added for the Anki package importer/exporter. Code importing the old module still deserves an audit. | Inventory `anki.importing` and `anki.exporting` imports. Exercise the actual shipped import/export path using the fixture deck and an operation-backed collection workflow. Verify media references and restore the output in a fresh collection. |
| Reviewer and event timing | The target definitions add typed-answer comparison hooks and a day-change event relative to the baseline. A handler that relies on private render code or caches data across a review day has new extension points to consider. | Test typed-answer cards, repeat renders of the same card, and a day rollover if the feature caches due state. Use the audio lab for a result arriving after the learner advances. |
| Shared-deck security | 26.09.4 and 26.09.5 contain fixes around shared-deck content, editor rendering, and external links. | Keep test markup synthetic and benign. Verify that your own webview bridge checks the expected view, current request, and explicit user action before triggering an effect. Exercise compatibility on the patched stable release. |

[25.07 release](https://github.com/ankitects/anki/releases/tag/25.07) · [26.05 release](https://github.com/ankitects/anki/releases/tag/26.05) · [26.08 release](https://github.com/ankitects/anki/releases/tag/26.08) · [26.09 release](https://github.com/ankitects/anki/releases/tag/26.09) · [26.09.5 release](https://github.com/ankitects/anki/releases/tag/26.09.5)

[Baseline GUI hook definitions](https://github.com/ankitects/anki/blob/24.06.3/qt/tools/genhooks_gui.py) · [Target GUI hook definitions](https://github.com/ankitects/anki/blob/26.09.5/qt/tools/genhooks_gui.py) · [Importer compatibility change](https://github.com/ankitects/anki/pull/5547)

## What was actually exercised

The [published Compatibility Kit report](../downloads/compatibility-example-report.json) records fresh installation and v1 → v2 upgrade on both Linux desktop releases, including snapshots, batch apply, Undo, and preservation of settings and the synthetic user file. The [failure report](../downloads/failure-lab-report.json) records delayed completion, pre-save failure, Browser destruction, and actual profile unload on both releases. A [separate reviewer probe](../downloads/failure-audio-report.json) verifies that an old audio response queues no sound after the learner advances. Claims about other add-ons or operating systems need separate evidence.

The upgrade run on 26.09.5 initially exposed an error in the probe. It started closing the Browser asynchronously, then immediately asked Anki to close the app. Waiting for the Browser's close callback made the test deterministic. The separate Browser-destruction case found a genuine flaw in the example add-on and drove a change to its completion handler.

## Repeat the audit for a new target

1. Pin the source and artifact versions. Read the releases between your current support floor and the new target.
2. Compare hook definitions and trace the call sites you use. Inventory unsupported imports, private methods, native dependencies, webview bridges, and installer metadata.
3. Match each change to a fixture and an observable result. Use an actual desktop run for Qt behavior and a separate headless run for collection behavior if helpful.
4. Save the exact archive, tested platform, runtime versions, and results with the release disclosure. Keep untested combinations visible.

[Compatibility Kit](compatibility-kit.md) · [Shared fixtures](fixtures.md) · [Release disclosure](release-disclosure.md)
