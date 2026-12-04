# Offline pronunciation worked example

> Add an accessible reviewer action, play bundled audio, and discard results when the card changes.

Use a disposable desktop profile. This example includes a two-note Finnish deck and synthesized samples for `terve` and `kiitos`. It does no network I/O, captures no note text in its diagnostics, and makes no scheduling changes.

## Install and try the reviewer

- [Offline Pronunciation add-on](../downloads/guidelines_pronunciation.ankiaddon)
- [Two-note pronunciation deck](../downloads/guidelines_pronunciation.apkg)
- [Source](https://github.com/hiAndrewQuinn/anki-addon-guidelines/tree/main/example/guidelines_pronunciation)

Install the archive through **Tools → Add-ons → Install from file**, restart Anki, and import the deck. Study **Guidelines Pronunciation Demo**. On the answer, use the visible **Play demo pronunciation** button. Tab to it and press its normal activation key. The add-on assigns no global keyboard shortcut.

On the `kiitos` card, the native sound control and Replay Audio work with the attached collection sound. If native audio is already playing, the demo reports that it is busy and leaves the audio queue alone. The `terve` note illustrates the transient case. Its pronunciation is available through the add-on while the written answer remains useful without it.

## Follow the request

The card's answer contains a marker for one of two known clips. The filter appends a native HTML button and stamps its message with the render generation. The bridge checks the incoming handler result, reviewer context, current card side, and generation before issuing a bounded background request. The worker opens no collection and resolves only an allowlisted bundled path.

When the result returns, the controller checks the generation again. Advancing, rerendering, leaving the reviewer, and closing the collection retire the old generation. Only a current answer can request playback. Success appends one sound to Anki's idle player. This uses the shared playback engine while leaving Anki's native replay and rating behavior alone.

[Reviewer and scheduler etiquette](reviewer.md) · [Accessibility and localization](accessibility.md)

## Read the diagnostics

Use **Tools → Pronunciation Demo: Show diagnostics**. The report keeps the latest 32 events in memory. It records request IDs, timings, and outcome categories. It includes no note text, note IDs, paths, or filenames, and it clears on restart. The Anki 24.06.3 Linux desktop test replaces the player with an observer to verify queued and discarded requests. It also checks that the preview leaves the card's scheduling state unchanged. Physical speaker output and screen-reader behavior are manual checks.

[Logging and diagnostics](diagnostics.md)

## Keep the audio after uninstall

Disable the add-on and restart, or import the same deck into a second profile with the add-on absent. The written answers are still available. The included `kiitos` media remains playable through Anki. The extra `terve` sample belongs to the add-on and disappears with that feature.

Bundled audio is enough for this small local demo. A service-backed variant might store regenerated clips in a bounded cache. Add a SQLite queue only when pending downloads must survive restart or be queried and updated transactionally. A linked sound meant to travel with the card belongs in collection media.

[Cards that outlive the add-on](portable-cards.md) · [Storage and job state](storage.md)
