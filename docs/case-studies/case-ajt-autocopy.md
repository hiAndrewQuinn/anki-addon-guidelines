# Case study of AJT Autocopy

> Follow selected note fields to the system clipboard and clipboard text into Browser search.

AJT Autocopy copies selected note fields when a review question or answer appears, a Browser row changes, or an editor loads a note. Its optional clipboard monitor goes in the other direction and starts a Browser search from clipboard text. This study compares both release archives and traces the hooks and Browser behavior in Anki 26.09.5. The evidence comes from source and archive inspection.

## Source and release evidence

| Item | Evidence |
| --- | --- |
| AnkiWeb package | `AJT_Autocopy_.ankiaddon`, ID `1995103628`, retrieved 2026-12-17 with selector `p=260905` |
| AnkiWeb metadata | Branch `4`, `minpt=260900`, `maxpt=260909`, modification time `2026-10-20T20:18:45Z` |
| AnkiWeb SHA-256 | `d32f95e15427290a81eb4962e867c663f32937efdcd0baae57d1ca06071de11a` |
| GitHub package | `autocopy.ankiaddon`, tag `v26.10.20.0`, published `2026-10-20T20:19:17Z`, retrieved 2026-12-17 |
| GitHub SHA-256 | `57a8949d878235ffb82b5069ad68e4c0efb89b7613c678302d700c4ca1384e7f` |

Both archives contain seven add-on files that match tag commit `74c18d03b9145c90405c254dd8bb6ed7b2182ace` and nineteen bundled files that match its pinned `ajt_common` commit `5c3551dccd354b8a4b513f22add4cff92b9f09bc`, byte for byte. Directory entries were skipped. The AnkiWeb archive has no manifest. The only extra file in the GitHub archive is the generated manifest, which names the package `AJT Autocopy` and records `mod=1792527553`. Anki 26.09.5 builds the request from its integer version and reads the branch, bounds, and modification time from the redirected URL. These channel details describe delivery. Desktop compatibility remains untested.

The shipped config enables copying with `activated=true`. It copies `SentKanji`, `VocabKanji`, and `VocabDef` in that order. The question and Browser selection triggers are enabled. The answer and editor-load triggers and clipboard monitor are disabled. The inspected callbacks read note fields and work with the clipboard and search UI. Settings writes go through the add-on config manager.

> **Sources**
>
> - [AnkiWeb listing](https://ankiweb.net/shared/info/1995103628)
> - [Anki 26.09.5 download request and response metadata](https://github.com/ankitects/anki/blob/c2d0ab093763cc00321732deca7725adb645b832/qt/aqt/addons.py#L1112-L1166)
> - [Anki version encoding](https://github.com/ankitects/anki/blob/c2d0ab093763cc00321732deca7725adb645b832/pylib/anki/utils.py#L303-L324)
> - [AnkiWeb request](https://ankiweb.net/shared/download/1995103628?v=2.1&p=260905)
> - [Resolved branch 4 archive](https://ankiweb.net/svc/shared/download-addon/1995103628?t=1792527525&minpt=260900&maxpt=260909&bidx=4)
> - [GitHub release](https://github.com/Ajatt-Tools/autocopy/releases/tag/v26.10.20.0)
> - [Package tree and dependency pin](https://github.com/Ajatt-Tools/autocopy/tree/74c18d03b9145c90405c254dd8bb6ed7b2182ace/autocopy)
> - [Bundled dependency revision](https://github.com/Ajatt-Tools/ajt_common/tree/5c3551dccd354b8a4b513f22add4cff92b9f09bc)
> - [Shipped settings](https://github.com/Ajatt-Tools/autocopy/blob/74c18d03b9145c90405c254dd8bb6ed7b2182ace/autocopy/config.json)

## Preserve the clipboard when there is nothing to copy

**Good example** · **Observed in source**

**Why it matters.** A card with missing, blank, or media-only fields can leave the learner’s previous clipboard contents available for the next paste.

The copy controller registers separate question, answer, Browser row, and editor-load callbacks. It skips missing fields, strips Anki media references, converts the remaining HTML with Qt, and joins the fields in configured order. It writes plain text to the normal system clipboard only when copying is enabled and at least one non-whitespace character remains. Replacing the clipboard with useful text is the feature’s intended effect. For similar features, keep the blank guard after conversion and test both a blank result and a multiline result so suppression does not alter text the user intended to copy.

> **Sources**
>
> - [Conversion and clipboard writes](https://github.com/Ajatt-Tools/autocopy/blob/74c18d03b9145c90405c254dd8bb6ed7b2182ace/autocopy/main.py#L23-L40)
> - [Blank guard and hook registration](https://github.com/Ajatt-Tools/autocopy/blob/74c18d03b9145c90405c254dd8bb6ed7b2182ace/autocopy/main.py#L65-L106)
> - [Anki media stripping](https://github.com/ankitects/anki/blob/c2d0ab093763cc00321732deca7725adb645b832/pylib/anki/media.py#L160-L166)
> - [Anki reviewer hook definitions](https://github.com/ankitects/anki/blob/c2d0ab093763cc00321732deca7725adb645b832/qt/tools/genhooks_gui.py#L93-L151)

## Distinguish clipboard reading from clipboard writing

**Compatibility note** · **Observed in source**

**Why it matters.** Pausing automatic copies leaves the optional clipboard monitor running if the user enabled it. Copying text in another app can replace an existing Browser search and add the query to the active profile’s search history.

The menu toggle changes `activated`, which is checked on the copy side. The monitor separately checks `clipboard_monitor`, clipboard mode, and whether Anki’s main window or a registered dialog is active. When its checks pass, it skips strings starting with `file://`, opens or reuses the Browser, requests window activation, replaces the search text, and invokes the host search handler. Anki 26.09.5 takes the `onSearchActivated()` path, which adds a normalized query to the profile’s history after successful normalization. Give the two directions distinct controls and explain the effects on the current query, focus, and history where monitoring is enabled.

> **Sources**
>
> - [Copy toggle](https://github.com/Ajatt-Tools/autocopy/blob/74c18d03b9145c90405c254dd8bb6ed7b2182ace/autocopy/menus.py#L39-L54)
> - [Clipboard monitoring and Browser dispatch](https://github.com/Ajatt-Tools/autocopy/blob/74c18d03b9145c90405c254dd8bb6ed7b2182ace/autocopy/clipboard_monitor.py#L11-L44)
> - [Anki search and profile search history](https://github.com/ankitects/anki/blob/c2d0ab093763cc00321732deca7725adb645b832/qt/aqt/browser/browser.py#L500-L547)

> **Hypothesis**
>
> When a Browser already has a query, copying synthetic text in another app with monitoring enabled may bring the Browser forward as it changes the query. In a disposable profile, compare focus, query, and history with monitoring off and on. Repeat with outgoing copies paused to exercise the two switches independently.

## Resolve the note that the editor actually loaded

**Compatibility note** · **Observed in source**

**Why it matters.** An editor hook can still fire after the host changes how it represents the current note. Reading the old attribute alone would skip copies in the newer editor.

The handler checks the editor event setting before resolving a note. It uses the legacy editor’s note object when available and fetches by `nid` from the open collection for NewEditor. In Anki 26.09.5, NewEditor sets its ID before dispatching the load hook and skips dispatch on the empty-note path. With the editor event enabled, the fetch can still happen when outgoing copying is paused because the outgoing gate runs later. If copying is the callback’s only job, check both switches before the lookup. Exercise the legacy object and ID-based paths with an enabled event, and confirm the disabled paths avoid unnecessary collection reads.

> **Sources**
>
> - [Legacy and ID-based note resolution](https://github.com/Ajatt-Tools/autocopy/blob/74c18d03b9145c90405c254dd8bb6ed7b2182ace/autocopy/main.py#L43-L85)
> - [Anki NewEditor load and dispatch](https://github.com/ankitects/anki/blob/c2d0ab093763cc00321732deca7725adb645b832/qt/aqt/editor.py#L391-L438)
