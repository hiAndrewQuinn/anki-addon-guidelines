# Case study of AnkiBrain

> Follow generated notes from a staged list into Anki and trace the launch of the local AI engine.

AnkiBrain stages generated Basic, Cloze, and Image Occlusion notes in a side panel. The panel sends confirmed additions to a Python bridge. An optional managed Python subprocess handles local AI engine work. This study compares two distributed archives, follows the tagged source, and checks collection APIs against Anki 25.09.2. No desktop or engine execution was performed.

> **Sources**
>
> - [AnkiWeb listing](https://ankiweb.net/shared/info/1915225457)
> - [Pinned project README](https://github.com/RosettaTechnologies/AnkiBrain/blob/82acd5babac7c885f2f3ce257c319f33aae684c6/README.md)
> - [Add-to-Anki bridge](https://github.com/RosettaTechnologies/AnkiBrain/blob/82acd5babac7c885f2f3ce257c319f33aae684c6/ReactBridge.py#L167-L227)
> - [Local engine adapter](https://github.com/RosettaTechnologies/AnkiBrain/blob/82acd5babac7c885f2f3ce257c319f33aae684c6/ChatAIModuleAdapter.py#L97-L127)

## Source and release evidence

| Item | Evidence |
| --- | --- |
| AnkiWeb download | ID `1915225457`, retrieved 2026-12-17 using Anki 25.09.2 selector `p=250902` |
| AnkiWeb asset | `AnkiBrain_AnkiChatGPT_-_GPT-6_with_auto-cards_document_analysis_free_TTS.ankiaddon` |
| AnkiWeb metadata | Branch `0`, `minpt=50`, `maxpt=260801`, modification time `2026-11-17T18:48:44Z` |
| GitHub download | `AnkiBrain-1.2.0.ankiaddon`, tag `v1.2.0-hotfix`, published `2026-11-17T18:49:42Z`, retrieved 2026-12-17 |
| Manifest | Package `AnkiBrain`, human version `1.2.0`, manifest modification time `2026-11-17T18:48:14Z` |
| SHA-256 of both downloads | `336957fc2817711ede1e2d08f4dea48b7927e099797b6f94de256de0c16479fa` |
| Source match | Partial against `82acd5babac7c885f2f3ce257c319f33aae684c6`. The two independent downloads are byte-identical. Of 313 file members, 286 match tracked source, 13 are generated webview output, one is a generated root manifest, and 13 are local index files absent from the source tree. The 46 directory entries were skipped. |

The packaging script builds the webview and writes the root manifest. The webview was not rebuilt for this study, and comparison of the local index files was limited to archive membership. The package served for the recorded selector establishes artifact identity. Desktop compatibility remains untested.

The studied settings default to no selected user mode, a visible side panel, an empty staged note list, automatic attachment of extracted document images, and clearing staged notes after successful addition. The webview defaults to the `AnkiBrain` deck and sends up to 50 staged items per add request. Automatic card audio is off, and voice defaults to `af_heart`, speed `1.0`, with language detection enabled. The local engine manifest pins uv `0.12.3` and Python `3.11.15`.

> **Sources**
>
> - [AnkiWeb request](https://ankiweb.net/shared/download/1915225457?v=2.1&p=250902)
> - [Resolved AnkiWeb archive](https://ankiweb.net/svc/shared/download-addon/1915225457?t=1794941324&minpt=50&maxpt=260801&bidx=0)
> - [GitHub release](https://github.com/RosettaTechnologies/AnkiBrain/releases/tag/v1.2.0-hotfix)
> - [GitHub release archive](https://github.com/RosettaTechnologies/AnkiBrain/releases/download/v1.2.0-hotfix/AnkiBrain-1.2.0.ankiaddon)
> - [Anki download request and response metadata](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/qt/aqt/addons.py#L1106-L1157)
> - [Package assembly and manifest generation](https://github.com/RosettaTechnologies/AnkiBrain/blob/82acd5babac7c885f2f3ce257c319f33aae684c6/package-addon.sh#L42-L90)
> - [Settings defaults](https://github.com/RosettaTechnologies/AnkiBrain/blob/82acd5babac7c885f2f3ce257c319f33aae684c6/settings.py#L52-L124)
> - [Deck, batch, and clearing defaults](https://github.com/RosettaTechnologies/AnkiBrain/blob/82acd5babac7c885f2f3ce257c319f33aae684c6/webview/src/api/PythonBridge/senders/pyAddCards.js#L10-L45)
> - [Local engine pins](https://github.com/RosettaTechnologies/AnkiBrain/blob/82acd5babac7c885f2f3ce257c319f33aae684c6/local_engine/runtime-manifest.json#L13-L53)

## Reconcile a partially committed add before retrying

**Defect** · **Observed in source**

**Why it matters.** A failed add can leave some notes in the collection while the panel still shows the whole list. Trying the same list again can create duplicates.

The webview saves a snapshot of the staged list, then sends it in chunks. Python inserts the notes one at a time. If a valid Basic item is followed by an occlusion item whose required image is unavailable, the Basic note can commit before the occlusion error stops the loop. The error response carries no list of completed note IDs. The backup stores the staged inputs and deck name. On reload, recovery can restore the full staged list when the list is empty, with no collection lookup. The next add submits the chosen list from its start.

Keep a stable identity for each proposed note and record which notes Anki accepted. Reconcile against the destination collection before retrying so a stop between a commit and the progress update still leaves a safe next action. Show users which items succeeded and which need attention.

> **Sources**
>
> - [Snapshot, chunking, and failure handling](https://github.com/RosettaTechnologies/AnkiBrain/blob/82acd5babac7c885f2f3ce257c319f33aae684c6/webview/src/api/PythonBridge/senders/pyAddCards.js#L25-L81)
> - [Per-item inserts and missing-image failure](https://github.com/RosettaTechnologies/AnkiBrain/blob/82acd5babac7c885f2f3ce257c319f33aae684c6/ReactBridge.py#L167-L227)
> - [Basic note insert](https://github.com/RosettaTechnologies/AnkiBrain/blob/82acd5babac7c885f2f3ce257c319f33aae684c6/cards.py#L95-L102)
> - [Anki single-note compatibility wrapper](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/pylib/anki/collection.py#L1246-L1249)
> - [Anki per-note transaction](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/rslib/src/notes/mod.rs#L90-L101)
> - [Backup payload and replacement](https://github.com/RosettaTechnologies/AnkiBrain/blob/82acd5babac7c885f2f3ce257c319f33aae684c6/card_backup.py#L19-L30)
> - [Staged-list recovery](https://github.com/RosettaTechnologies/AnkiBrain/blob/82acd5babac7c885f2f3ce257c319f33aae684c6/webview/src/api/PythonBridge/index.js#L380-L401)

> **Hypothesis**
>
> In a disposable profile, stage a synthetic Basic note followed by an occlusion note whose temporary image is missing. Check which notes are present after the error. Restore the image and retry the same list. A reconciled retry should leave one note for each staged item.

## Keep the destination deck separate from the active deck

**Compatibility note** · **Observed in source**

**Why it matters.** Sending generated notes to a chosen deck can also change the deck Anki treats as active. Another action that reads the active deck may then operate on the destination selected in the side panel.

The Basic and Cloze helpers resolve the destination deck and call `col.decks.select()` before writing. They also save the note type's `did` and invoke the legacy `addNote()` wrapper, which reads that field to route the note. For these note types, Anki 25.09.2 provides `Collection.add_note(note, deck_id)`. Its explicit destination removes the need to select a deck for routing. Anki still records its usual add-note defaults. Image Occlusion uses a separate host API and needs a separate compatibility check.

> **Sources**
>
> - [Basic destination and selection](https://github.com/RosettaTechnologies/AnkiBrain/blob/82acd5babac7c885f2f3ce257c319f33aae684c6/cards.py#L61-L84)
> - [Cloze destination and selection](https://github.com/RosettaTechnologies/AnkiBrain/blob/82acd5babac7c885f2f3ce257c319f33aae684c6/cards.py#L114-L163)
> - [Anki active deck selection](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/pylib/anki/decks.py#L417-L429)
> - [Anki explicit destination API](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/pylib/anki/collection.py#L528-L535)
> - [Anki last-used note type and deck defaults](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/rslib/src/notes/mod.rs#L375-L390)

## Verify and launch the engine with the same Python environment

**Good example** · **Observed in source**

**Why it matters.** A child interpreter can start with libraries from the host Python environment if it inherits the host's search settings. A setup probe that runs under different conditions can pass while ordinary startup fails.

AnkiBrain's engine setup and launch share a helper that copies the environment, removes host Python and virtual environment path settings, and disables the user site-packages directory. The verification probe and normal child launch both use the managed virtual environment's interpreter and the same environment builder. The probe checks imports and a temporary database round trip. This controls the child interpreter's import environment. The add-on itself also imports code inside Anki's Python process.

> **Sources**
>
> - [Child environment helper](https://github.com/RosettaTechnologies/AnkiBrain/blob/82acd5babac7c885f2f3ce257c319f33aae684c6/runtime_runner.py#L28-L53)
> - [Setup and engine environments](https://github.com/RosettaTechnologies/AnkiBrain/blob/82acd5babac7c885f2f3ce257c319f33aae684c6/local_engine/state.py#L257-L279)
> - [Engine verification probe](https://github.com/RosettaTechnologies/AnkiBrain/blob/82acd5babac7c885f2f3ce257c319f33aae684c6/local_engine/bootstrap.py#L173-L213)
> - [Normal engine startup](https://github.com/RosettaTechnologies/AnkiBrain/blob/82acd5babac7c885f2f3ce257c319f33aae684c6/ChatAIModuleAdapter.py#L99-L117)
> - [In-process import setup](https://github.com/RosettaTechnologies/AnkiBrain/blob/82acd5babac7c885f2f3ce257c319f33aae684c6/__init__.py#L7-L31)

> **Hypothesis**
>
> On a supported desktop build, point the host's Python search path at a directory containing a synthetic marker module. Run the setup probe and start the child normally. Check that the interpreter and package origins match in both runs and that the child cannot import the host-only marker.
