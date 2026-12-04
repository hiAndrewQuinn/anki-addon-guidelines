# Case study of AnkiConnect

> Follow an integration across release selection, Browser hooks, and collection writes.

AnkiConnect lets external applications work with the active Anki Desktop collection through a local HTTP API. This study inspected the AnkiWeb archives and pinned public source as data. It checked the download code in Anki 2.1.14, 2.1.15, and 26.09.5 and the relevant Browser and task-manager code in 26.09.5. Desktop behavior and performance remain unmeasured.

> **Sources**
>
> - [AnkiWeb listing](https://ankiweb.net/shared/info/2055492159)
> - [Pinned AnkiConnect source](https://git.sr.ht/~foosoft/anki-connect/tree/1f872f9ea7149dc29b362971b4e22dc67a22e41a)
> - [Anki 2.1.14 source](https://github.com/ankitects/anki/tree/7b93e9855ef378b1ab75c479d9e47f57f2bb4689)
> - [Anki 2.1.15 source](https://github.com/ankitects/anki/tree/442df9d6689bc0395e80c4c28282c2f7814e2a51)
> - [Anki 26.09.5 source](https://github.com/ankitects/anki/tree/c2d0ab093763cc00321732deca7725adb645b832)

## Source and release evidence

| Item | Evidence |
| --- | --- |
| Source checkout | `1f872f9ea7149dc29b362971b4e22dc67a22e41a` |
| AnkiWeb archive | `AnkiConnect.ankiaddon`, package `2055492159`, retrieved 2026-12-04 |
| Channel metadata | Branch 2, `minpt=15`, `maxpt=260800`, timestamp 2026-11-29T00:51:39Z |
| SHA-256 | `4b48e03a0c978de5bb0669ae839247782c8ca1a7da5dc9531c2c9c681e3a828a` |
| Source match | Partial. All 16 archive paths map to tracked files under `plugin/`, and 8 match byte for byte, including the manifest. No matching public release commit was identified. |

The branch 2 ZIP matched `config.json`, `config.md`, `contract.py`, `edit.py`, `manifest.json`, `protocol.py`, `schema.py`, and `util.py`. The other eight files differed. To repeat the comparison, follow the download redirect, hash the ZIP, and compare each member's uncompressed bytes with the pinned Git object for the same path under `plugin/`. Keep channel metadata and the ZIP manifest separately. The branch 2 manifest carries the package ID and name without a release version. A positive maximum in Anki 26.09.5 does not act as a hard load ceiling.

The Browser finding concerns the add-on's custom editor. The collection handoff concerns V1 media storage, and the recovery example concerns legacy note creation with attachments. The write and recovery paths were checked independently in the ZIP and source. No add-on code, packaging script, or upstream test ran during the study.

> **Sources**
>
> - [AnkiWeb selector for Anki 26.09.5](https://ankiweb.net/shared/download/2055492159?v=2.1&p=260905)
> - [Resolved branch 2 archive](https://ankiweb.net/svc/shared/download-addon/2055492159?t=1795913499&minpt=15&maxpt=260800&bidx=2)
> - [Anki 26.09.5 downloader](https://github.com/ankitects/anki/blob/c2d0ab093763cc00321732deca7725adb645b832/qt/aqt/addons.py#L1113-L1138)
> - [Host version encoding](https://github.com/ankitects/anki/blob/c2d0ab093763cc00321732deca7725adb645b832/pylib/anki/utils.py#L306-L324)
> - [Host compatibility predicate](https://github.com/ankitects/anki/blob/c2d0ab093763cc00321732deca7725adb645b832/qt/aqt/addons.py#L129-L136)

## Check the download path older clients actually use

**Compatibility defect** · **Observed in source**

**Why it matters.** A user on an older Anki release can receive the download and still have the add-on refuse to start. Checking the version range on the listing misses what the installed app actually receives.

The Anki 2.1.14 downloader sends `v=2.1` without a point-version selector and identifies itself with `User-Agent: Anki 2.1.14`. Replaying that request returned the same branch 2 bytes as the requests with `p=15` and `p=260905`. The archive's `__init__.py` (lines 18–36) raises during import for host versions below 2.1.15. The received package therefore cannot initialize on 2.1.14.

An explicit `p=14` probe returned a different archive under the same filename. Its redirect reported branch 1, `minpt=1`, and `maxpt=-14`. That archive's entry-point guard requires 23.10 (lines 18–30), which also excludes 2.1.14. Its SHA-256 is `665d9534654469b7e4708b4df235d43cf3770ff85b23b9ff5eb36f9b7b4133cf`. The unqualified request with `User-Agent: Anki 2.1.15` also returned branch 2. The explicit selectors reveal how AnkiWeb handles versioned requests. Replaying the old clients’ requests tests their actual download path.

Compare the advertised support range with the selected archive's startup guard. Test old clients that omit a selector as well as clients that send one.

> **Sources**
>
> - [Anki 2.1.14 request construction](https://github.com/ankitects/anki/blob/7b93e9855ef378b1ab75c479d9e47f57f2bb4689/aqt/downloader.py#L45-L56)
> - [Anki 2.1.15 request construction](https://github.com/ankitects/anki/blob/442df9d6689bc0395e80c4c28282c2f7814e2a51/aqt/downloader.py#L45-L56)
> - [Anki 2.1.14 HTTP client and user agent](https://github.com/ankitects/anki/blob/7b93e9855ef378b1ab75c479d9e47f57f2bb4689/anki/sync.py#L443-L460)
> - [Unqualified request](https://ankiweb.net/shared/download/2055492159?v=2.1)
> - [Explicit 2.1.14 selector probe](https://ankiweb.net/shared/download/2055492159?v=2.1&p=14)
> - [Resolved branch 1 archive](https://ankiweb.net/svc/shared/download-addon/2055492159?t=1795913499&minpt=1&maxpt=-14&bidx=1)
> - [Updates guide](../guides/updates.md)

## Remove one-shot hooks after dispatch

**Compatibility risk** · **Observed in source**

**Why it matters.** A companion add-on can miss its chance to refresh when the Browser opens from the custom editor. The Browser may still look normal, and the companion can start working again on a later row.

The custom editor's Browse action registers a temporary `browser_did_change_row` callback to select the search text. The callback removes itself when it runs, and the outer Browse action also tries to remove it in `finally`. This file matches the branch 2 archive byte for byte. Anki 26.09.5 iterates the live callback list. Removing the current item shifts the next callback into the slot the iterator just visited. A companion that registers its row callback during `browser_will_show` can follow the temporary callback before the initial search.

Give a one-shot callback a local flag and leave registration alone while the hook runs. Scope it to the intended Browser and remove it when the synchronous action returns. For asynchronous work, arrange cleanup outside dispatch against the owning window's lifetime.

> **Hypothesis**
>
> In a disposable profile, open a closed Browser from the custom editor with a companion that records row notifications without changing the selection. Compare the first qualifying row and a later selection with and without the temporary callback. The companion immediately after it may miss that first notification.

> **Sources**
>
> - [Temporary callback and cleanup](https://git.sr.ht/~foosoft/anki-connect/tree/1f872f9ea7149dc29b362971b4e22dc67a22e41a/item/plugin/edit.py#L332)
> - [Anki hook removal and dispatch](https://github.com/ankitects/anki/blob/c2d0ab093763cc00321732deca7725adb645b832/pylib/tools/hookslib.py#L83-L132)
> - [Browser initialization](https://github.com/ankitects/anki/blob/c2d0ab093763cc00321732deca7725adb645b832/qt/aqt/browser/browser.py#L152-L180)
> - [Composability guide](../guides/composability.md)

## Check the collection again before storing prepared media

**Good example** · **Observed in source**

**Why it matters.** Preparing an attachment can take longer than a profile switch. Checking which collection is open before saving keeps an old job from putting its file in the user's new profile.

For V1 media storage, AnkiConnect prepares bytes outside the collection queue on Anki versions that support separate executors. The completion callback checks the captured collection session before scheduling storage. The collection worker checks the same session and collection object again before running. The add-on invalidates the session on profile close and, where supported, temporary collection close. The branch 2 archive preserves the same ordering in `runtime.py` (lines 99–134, 250–281, and 366–389).

Capture the collection generation before independent preparation. Check it at handoff and again when queued work starts. Anki 26.09.5 runs the completion callback on the main thread and serializes tasks that need its collection. Independent preparation leaves the serialized collection worker available for other collection tasks.

> **Hypothesis**
>
> Hold preparation of a synthetic attachment, switch to another disposable profile, and let preparation finish after the second profile opens. The operation should report a stale session and leave both profiles' media untouched. Verify normal completion with an unchanged profile as a control.

> **Sources**
>
> - [Collection session and invalidation](https://git.sr.ht/~foosoft/anki-connect/tree/1f872f9ea7149dc29b362971b4e22dc67a22e41a/item/plugin/runtime.py#L89)
> - [Worker admission](https://git.sr.ht/~foosoft/anki-connect/tree/1f872f9ea7149dc29b362971b4e22dc67a22e41a/item/plugin/runtime.py#L240)
> - [Media preparation and handoff](https://git.sr.ht/~foosoft/anki-connect/tree/1f872f9ea7149dc29b362971b4e22dc67a22e41a/item/plugin/runtime.py#L358)
> - [Anki task manager](https://github.com/ankitects/anki/blob/c2d0ab093763cc00321732deca7725adb645b832/qt/aqt/taskman.py#L30-L63)
> - [Performance guide](../guides/performance.md)

## Preserve later media edits during recovery

**Good example** · **Observed in source**

**Why it matters.** If an attachment import is interrupted, recovery may find that someone has already replaced the same file. Keeping that newer copy avoids turning an interrupted job into lost work.

Legacy note creation with attachments prepares files before writing them, records the affected destinations and backups in a media journal, and marks that journal committed after note creation returns. During interrupted recovery, the add-on compares the current file with the saved original and the hash of the attempted replacement. A conflicting file is kept and its journal and backup are set aside. A conservative reference check also leaves media in place when a note may already refer to it. The branch 2 archive follows the same flow in `legacy.py` (lines 566–592) and `media.py` (lines 90–148).

Record the original and the identity of the replacement before changing a shared file. On resume, check what is there now and whether the collection may already reference it. Preserve newer files and retain backups when recovery cannot resolve the conflict safely.

> **Hypothesis**
>
> In a disposable fixture, simulate an interrupted attachment write with one changed destination, one unrelated file, and one destination subsequently replaced by another operation. Verify that recovery restores the unambiguous original, leaves both unrelated and newer files alone, and retains the unresolved journal. The test in the pinned source specifies these outcomes.

> **Sources**
>
> - [Legacy note creation with attachments](https://git.sr.ht/~foosoft/anki-connect/tree/1f872f9ea7149dc29b362971b4e22dc67a22e41a/item/plugin/legacy.py#L508)
> - [Journal restoration and conflict handling](https://git.sr.ht/~foosoft/anki-connect/tree/1f872f9ea7149dc29b362971b4e22dc67a22e41a/item/plugin/media.py#L88)
> - [Upstream recovery test source](https://git.sr.ht/~foosoft/anki-connect/tree/1f872f9ea7149dc29b362971b4e22dc67a22e41a/item/tests_api/test_runtime.py#L453)
> - [Storage guide](../guides/storage.md)
