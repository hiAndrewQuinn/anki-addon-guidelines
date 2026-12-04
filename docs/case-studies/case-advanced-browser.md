# Case study of Advanced Browser

> Follow Browser columns from registration and row rendering through inline edits.

Advanced Browser adds sortable columns for note fields, review statistics, and internal values. It exposes hooks so other add-ons can contribute columns. This source-only study compared the AnkiWeb and GitHub archives with the pinned package tree and checked the relevant Anki 23.10 and 26.09.5 APIs in source.

> **Sources**
>
> - [AnkiWeb listing](https://ankiweb.net/shared/info/874215009)
> - [Pinned Advanced Browser source](https://github.com/AnKing-VIP/advanced-browser/tree/61146839aa823d13df7e3f7d540beb8921702feb)
> - [Anki 23.10 source](https://github.com/ankitects/anki/tree/51a10f096940dbd9d86b7a434612e3b8b9469cc7)
> - [Anki 26.09.5 source](https://github.com/ankitects/anki/tree/c2d0ab093763cc00321732deca7725adb645b832)

## Source and release evidence

| Item | Evidence |
| --- | --- |
| Source checkout | `61146839aa823d13df7e3f7d540beb8921702feb` |
| GitHub release | v4.4, published 2023-10-15, tag commit `aafa77d88ed1a9707924360f2231abab58a9eb5b` |
| AnkiWeb archive | `Advanced_Browser.ankiaddon`, package `874215009`, retrieved 2026-12-04 with the 23.10 and 26.09.5 selectors |
| SHA-256 | `c33612e85830fb9ba1822f20594986678299529ba044605ba0faa6e201bcf523` |
| Source match | Verified package contents. All 15 non-manifest files match the pinned tree byte for byte. The only manifest difference is `mod`, which the release script writes when packaging. |

The selectors for Anki 23.10 and 26.09.5 served identical bytes. Those bytes also match the GitHub v4.4 attachment. Compare ZIP files by hash and compare the extracted members with the tracked files under `advancedbrowser/`, dropping that prefix. Compare the manifests as JSON after accounting for the generated `mod` field. The pinned checkout includes the `int_time` spelling present in the archive’s `internal_fields.py`. The v4.4 tag predates that one code difference. The upstream packaging script and the add-on remained unexecuted.

AnkiWeb reported branch 5, `minpt=231000`, `maxpt=231000`, and timestamp 2024-10-27T14:20:42Z. The archive has a separate `mod` value corresponding to 2023-10-15T13:26:24Z. The compatibility predicate in Anki 26.09.5 treats a negative maximum as a hard ceiling. The 2.1.66 selector served a different archive under the same filename with branch 4 and `maxpt=-66`. Download selection gives evidence about the package served. Feature compatibility remains a desktop question.

The package defaults group fields by note type, hide internal columns, disable table interaction, and align column content at the start. The edit path below applies only with **Table content** set to **Editable**.

> **Sources**
>
> - [AnkiWeb 23.10 request](https://ankiweb.net/shared/download/874215009?v=2.1&p=231000)
> - [Resolved branch 5 archive](https://ankiweb.net/svc/shared/download-addon/874215009?t=1730038842&minpt=231000&maxpt=231000&bidx=5)
> - [AnkiWeb 26.09.5 request](https://ankiweb.net/shared/download/874215009?v=2.1&p=260905)
> - [AnkiWeb 2.1.66 request](https://ankiweb.net/shared/download/874215009?v=2.1&p=66)
> - [GitHub v4.4 release](https://github.com/AnKing-VIP/advanced-browser/releases/tag/v4.4)
> - [Release script](https://github.com/AnKing-VIP/advanced-browser/blob/61146839aa823d13df7e3f7d540beb8921702feb/release.py#L10-L25)
> - [Version compatibility predicate](https://github.com/ankitects/anki/blob/c2d0ab093763cc00321732deca7725adb645b832/qt/aqt/addons.py#L129-L136)
> - [AnkiWeb download implementation](https://github.com/ankitects/anki/blob/c2d0ab093763cc00321732deca7725adb645b832/qt/aqt/addons.py#L1112-L1127)
> - [Packaged defaults](https://github.com/AnKing-VIP/advanced-browser/blob/61146839aa823d13df7e3f7d540beb8921702feb/advancedbrowser/config.json#L1-L6)

## Preserve native Browser menu hooks

**Compatibility defect** · **Observed in source**

**Why it matters.** A menu can look normal while a button from another add-on is missing. Both add-ons can work on their own and still get in each other’s way.

When a user opens the Browser column header menu, stock Anki invokes `browser_header_will_show_context_menu` with the Browser and assembled menu before displaying it. Advanced Browser replaces the table method, rebuilds the column menu, and invokes its own `advBrowserBuildContext` hook. The replacement menu keeps the built-in column entries but omits Anki’s documented notification. A companion registered through the native hook has no opportunity to add its action on this path.

The add-on documents a separate extension contract for custom columns. Its registration uses the column type as the dictionary key, and a later registration with the same key replaces the earlier definition. For custom columns, use stable provider-qualified keys and check collisions. When a replacement changes menu structure, preserve the native hook’s arguments and phase. Where the supported host exposes additive column or menu hooks that meet the feature’s needs, use those as the integration point.

> **Sources**
>
> - [Documented custom column integration](https://github.com/AnKing-VIP/advanced-browser/blob/61146839aa823d13df7e3f7d540beb8921702feb/README.md#L56-L57)
> - [Column registration and identity](https://github.com/AnKing-VIP/advanced-browser/blob/61146839aa823d13df7e3f7d540beb8921702feb/advancedbrowser/advancedbrowser/core.py#L36-L60)
> - [Replacement menu assembly](https://github.com/AnKing-VIP/advanced-browser/blob/61146839aa823d13df7e3f7d540beb8921702feb/advancedbrowser/advancedbrowser/core.py#L179-L220)
> - [Method replacement](https://github.com/AnKing-VIP/advanced-browser/blob/61146839aa823d13df7e3f7d540beb8921702feb/advancedbrowser/advancedbrowser/core.py#L251-L270)
> - [Anki 23.10 stock header menu](https://github.com/ankitects/anki/blob/51a10f096940dbd9d86b7a434612e3b8b9469cc7/qt/aqt/browser/table/table.py#L453-L467)
> - [Anki 26.09.5 stock header menu](https://github.com/ankitects/anki/blob/c2d0ab093763cc00321732deca7725adb645b832/qt/aqt/browser/table/table.py#L462-L478)
> - [Anki 23.10 additive column and row hooks](https://github.com/ankitects/anki/blob/51a10f096940dbd9d86b7a434612e3b8b9469cc7/qt/tools/genhooks_gui.py#L529-L556)
> - [Composability guide](../guides/composability.md#preserve-other-contributions)

> **Hypothesis**
>
> A companion’s menu action may disappear when both add-ons are active. In a disposable profile, compare the stock header menu with a companion that appends one namespaced, inert action. Enable Advanced Browser and check that the action and representative built-in and custom columns each appear once.

## Keep the built-in row path cheap

**Performance risk** · **Observed in source**

**Why it matters.** Opening or scrolling the Browser can do extra work for columns you never turned on. A large collection is where that extra work is most likely to become noticeable.

Anki calls the row hook as it fetches a missing or stale display row. Advanced Browser gets both the card and the note before checking the active column keys. Those reads happen even with only built-in columns visible. In Anki 23.10 Cards mode, the note lookup goes through another card lookup. In Notes mode, it loads the note’s cards before choosing the first, then reads the note again. The First Review and Last Review columns add separate review-log queries when enabled.

Check whether any active owned column needs row data before loading it. If several columns need the same data, share a mode-correct snapshot during that row fetch. Measure the built-ins-only path as well as an enabled-column workload. A per-row check can catch added reads that warm scrolling hides.

> **Sources**
>
> - [Advanced Browser row callback](https://github.com/AnKing-VIP/advanced-browser/blob/61146839aa823d13df7e3f7d540beb8921702feb/advancedbrowser/advancedbrowser/core.py#L126-L158)
> - [First and last review column definitions](https://github.com/AnKing-VIP/advanced-browser/blob/61146839aa823d13df7e3f7d540beb8921702feb/advancedbrowser/advancedbrowser/advanced_fields.py#L33-L60)
> - [Anki 23.10 row fetch and hook](https://github.com/ankitects/anki/blob/51a10f096940dbd9d86b7a434612e3b8b9469cc7/qt/aqt/browser/table/model.py#L63-L123)
> - [Anki 23.10 display role](https://github.com/ankitects/anki/blob/51a10f096940dbd9d86b7a434612e3b8b9469cc7/qt/aqt/browser/table/model.py#L327-L346)
> - [Anki 23.10 Cards-mode lookups](https://github.com/ankitects/anki/blob/51a10f096940dbd9d86b7a434612e3b8b9469cc7/qt/aqt/browser/table/state.py#L147-L151)
> - [Anki 23.10 Notes-mode lookups](https://github.com/ankitects/anki/blob/51a10f096940dbd9d86b7a434612e3b8b9469cc7/qt/aqt/browser/table/state.py#L194-L200)
> - [Note card loading](https://github.com/ankitects/anki/blob/51a10f096940dbd9d86b7a434612e3b8b9469cc7/pylib/anki/notes.py#L126-L130)
> - [Performance guide](../guides/performance.md#measure-the-feature-the-user-feels)

> **Hypothesis**
>
> The extra lookups may slow cold or invalidated rows on a large collection. Compare cold and warm scrolling in Cards and Notes modes on the same synthetic collection with built-in columns only, then with both review-history columns enabled. Record fetch and query counts and row latency. A fix should preserve display values and incur zero add-on lookups when it owns no active column.

## Confirm inline edits at the collection boundary

**Persistence defect** · **Observed in source**

**Why it matters.** An edit can look accepted and still be gone the next time you open the note. A tag change can stick without giving you an Undo entry to get the old tags back.

In opt-in Editable mode, the named-field callback loads the editor, updates the Python note object, and returns success without calling a collection update. The table then emits `dataChanged`. Anki’s note item assignment changes the object’s field list. The persistent write occurs through a separate collection update. The Tags cell follows a different path and calls `Note.flush()`, which updates the note with `skip_undo_entry=True` in both Anki versions examined.

An inline edit should report success and refresh the table and any open editor after the supported write succeeds. Verify the result by rereading the note from the collection and checking the expected Undo behavior. The table’s acceptance signal serves as UI feedback.

> **Sources**
>
> - [Table edit dispatch](https://github.com/AnKing-VIP/advanced-browser/blob/61146839aa823d13df7e3f7d540beb8921702feb/advancedbrowser/advancedbrowser/core.py#L160-L175)
> - [Named-field setter](https://github.com/AnKing-VIP/advanced-browser/blob/61146839aa823d13df7e3f7d540beb8921702feb/advancedbrowser/advancedbrowser/note_fields.py#L86-L97)
> - [Tags setter](https://github.com/AnKing-VIP/advanced-browser/blob/61146839aa823d13df7e3f7d540beb8921702feb/advancedbrowser/advancedbrowser/basic_fields.py#L83-L95)
> - [Anki 23.10 note assignment](https://github.com/ankitects/anki/blob/51a10f096940dbd9d86b7a434612e3b8b9469cc7/pylib/anki/notes.py#L158-L162)
> - [Anki 23.10 note update](https://github.com/ankitects/anki/blob/51a10f096940dbd9d86b7a434612e3b8b9469cc7/pylib/anki/collection.py#L495-L508)
> - [Anki 23.10 flush and Undo](https://github.com/ankitects/anki/blob/51a10f096940dbd9d86b7a434612e3b8b9469cc7/pylib/anki/notes.py#L81-L88)
> - [Anki 26.09.5 flush and Undo](https://github.com/ankitects/anki/blob/c2d0ab093763cc00321732deca7725adb645b832/pylib/anki/notes.py#L82-L89)
> - [Recovery guide](../guides/recovery.md#verify-inline-edits)

> **Hypothesis**
>
> The named-field edit may be lost after a fresh read, and the Tags edit may lack its own Undo entry. In a disposable collection, change a named-field cell and a Tags cell in separate trials. Reopen the Browser and reread the target note by ID in each trial. Verify that accepted edits persist and Undo restores the original value.
