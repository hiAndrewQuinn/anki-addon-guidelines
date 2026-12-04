# Troubleshooting and API selection

> Pick the right Anki extension point and turn a symptom into a reproducible report.

## Choose a place for the work

| I need to… | Use | Keep in mind |
| --- | --- | --- |
| Add an action or respond to an Anki event. | A documented `gui_hooks` or `anki.hooks` callback. | Preserve the hook's return contract and keep synchronous callbacks short. |
| Read selected notes from the collection. | A collection-bound `QueryOp`. | Capture widget selection on the main thread first. Return plain data. |
| Fetch data or compute over an already captured snapshot. | `QueryOp.without_collection()` or a bounded worker. | Avoid accessing the collection, and deliver completions to the owning UI controller. |
| Write an undoable batch of note changes. | A built-in collection helper or `CollectionOp`. | Return Anki's change result and revalidate the preview before the write. |
| Change a widget or show feedback. | A UI callback on Qt's main thread. | Verify that the window and request are still current. |
| Publish assets for one Anki webview. | Web exports and the matching content hook. | Limit exports and scope the view, asset names, and bridge messages. |

[Anki background operations](https://docs.ankiweb.net/addons/background-ops) · [Anki hooks and filters](https://docs.ankiweb.net/addons/hooks-and-filters) · [Qt threads and QObjects](https://doc.qt.io/qt-6/threads-qobject.html)

## Start with the symptom

| Symptom | First check | How to confirm |
| --- | --- | --- |
| Anki freezes while flipping a card. | Look for a synchronous fetch, heavy renderer, or expensive filter. | Time the callback and check reviewer input during a background job. |
| A Browser row still shows an old value after a write. | Check whether the operation returned the correct change result through `CollectionOp`. | Reproduce on a spare profile and watch whether the Browser refreshes when the operation completes. |
| A request finishes after a profile switch. | Check the request identity and collection lifetime at completion. | Start work, close the profile or view, and deliver a delayed result. |
| Two add-ons work alone but fail together. | Inspect shared hooks, shortcut scope, CSS, imports, and collection writes. | Install only those two add-ons, vary activation order, and record the smallest conflicting action. |
| An add-on works on one OS but fails on another. | Compare the actual Anki runtime, native binary ABI and architecture, and release artifact. | Install the same archive on a clean profile on each claimed target. |

## Collect a useful report

Start Anki in safe mode to establish the behavior with add-ons disabled. On a disposable profile, re-enable the feature under investigation and add back related add-ons until the issue returns. Record the Anki and add-on versions, OS and architecture, sequence of actions, and the stage at which the error appeared. If the failure depends on particular note data, create the smallest synthetic note that reproduces it.

Keep identifiers and content out of default logs. Capture timing, counts, outcome categories, and sanitized exceptions. Ask for review history or deck content only when essential and after explaining why it is needed.

[Anki safe mode](https://docs.ankiweb.net/files.html#startup-options) · [Debugging Anki add-ons](https://docs.ankiweb.net/addons/debugging) · [Worked example](worked-example.md)
