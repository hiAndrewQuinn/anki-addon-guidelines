# Case study of Symbols As You Type

> Follow typed aliases through Anki's editor, Browser search, and profile settings.

Symbols As You Type expands configurable aliases into symbols. It uses JavaScript in the editor and a Qt signal handler in Browser search. It also offers a reviewer integration for editable fields supplied by another add-on. This source-only study traces the modern host paths against Anki 25.09.2 and inspects the advertised legacy branch. Anki Desktop and the add-on were not run.

> **Sources**
>
> - [AnkiWeb listing](https://ankiweb.net/shared/info/2040501954)
> - [Project README](https://github.com/jefdongus/insert-symbols-anki-addon/blob/0822f4c688c7be73a2425884aa02499f278453ff/README.md#L1-L22)
> - [Editor, Browser, and reviewer integration](https://github.com/jefdongus/insert-symbols-anki-addon/blob/0822f4c688c7be73a2425884aa02499f278453ff/src/insert_symbols.py#L95-L191)

## Source and release evidence

| Item | Evidence |
| --- | --- |
| AnkiWeb package | `Symbols_As_You_Type.ankiaddon`, retrieved 2026-12-17 with Anki 25.09.2 selector `p=250902` |
| AnkiWeb metadata | Branch `0`, `minpt=0`, `maxpt=250902`, modification time `2026-01-25T16:25:31Z` |
| SHA-256 | `3dc14a6c4c6589bc825621c82297006206855251efed7dfc8fb1cb183f380bcf` |
| Manifest version | AnkiWeb `1.4.3`, pinned source `1.4.2` |
| Source match | Partial against `0822f4c688c7be73a2425884aa02499f278453ff`. Nine of thirteen ZIP members match byte for byte. `Ui_SymbolWindow_5.py` and `Ui_SymbolWindow_6.py` match after newline normalization. The root `__init__.py` matches the entry point emitted by the build script. The manifest differs only in its version value. |
| GitHub release | No tags or GitHub releases were available at retrieval. |

Anki encodes 25.09.2 as `250902` and reads the distribution metadata from the redirected download URL. These values establish the artifact served for that selector. Desktop support requires separate verification.

On first use the add-on seeds 133 aliases in the active collection's `ins_symbols` table. It sorts matches by descending key length. Four bare arrow aliases (`->`, `<-`, `=>`, and `<=`) and single-colon aliases such as `:alpha:` trigger immediately. Ordinary aliases trigger at whitespace or Enter, with whitespace required before the alias unless it starts the text. Double-colon aliases are classified as HTML in the editor and use literal replacement in Browser search. The Tools dialog edits the list and offers CSV import and export.

> **Sources**
>
> - [AnkiWeb selector request](https://ankiweb.net/shared/download/2040501954?v=2.1&p=250902)
> - [Resolved AnkiWeb package](https://ankiweb.net/svc/shared/download-addon/2040501954?t=1769358331&minpt=0&maxpt=250902&bidx=0)
> - [Versioned request and metadata extraction](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/qt/aqt/addons.py#L1106-L1157)
> - [Integer version encoding](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/pylib/anki/utils.py#L328-L346)
> - [Source manifest](https://github.com/jefdongus/insert-symbols-anki-addon/blob/0822f4c688c7be73a2425884aa02499f278453ff/manifest.json)
> - [Generated entry point](https://github.com/jefdongus/insert-symbols-anki-addon/blob/0822f4c688c7be73a2425884aa02499f278453ff/bin/build_for_release.sh#L29-L37)
> - [Default aliases](https://github.com/jefdongus/insert-symbols-anki-addon/blob/0822f4c688c7be73a2425884aa02499f278453ff/src/default_symbols.py#L8-L204)
> - [Storage and matching modes](https://github.com/jefdongus/insert-symbols-anki-addon/blob/0822f4c688c7be73a2425884aa02499f278453ff/src/symbol_manager.py#L25-L85)
> - [Editor matching and insertion](https://github.com/jefdongus/insert-symbols-anki-addon/blob/0822f4c688c7be73a2425884aa02499f278453ff/src/replacer.js#L146-L196)
> - [Browser matching and insertion](https://github.com/jefdongus/insert-symbols-anki-addon/blob/0822f4c688c7be73a2425884aa02499f278453ff/src/browser_replacer.py#L76-L110)
> - [CSV import and export](https://github.com/jefdongus/insert-symbols-anki-addon/blob/0822f4c688c7be73a2425884aa02499f278453ff/src/symbol_window.py#L409-L496)

## Register process-wide callbacks once

**Defect** · **Observed in source**

**Why it matters.** Opening another profile in the same Anki process adds copies of the same editor and reviewer callbacks. Later events can repeat work and connect the same Browser search handlers more than once.

The profile-open handler builds a new symbol manager and Browser replacer and then installs hooks and method wrappers. Anki 25.09.2 fires the profile-open hook after loading a profile, and its generated hooks append callbacks without deduplication. The wrapper helper calls the previous method, so wrapping the Browser constructor again leaves the earlier wrapper active. Both wrappers look up the current replacer and connect its handlers to the newly opened search field.

Register process-wide hooks once and resolve the current profile state when they run. Scope widget connections to the Browser instance that owns the search field. Check that opening two profiles in one process still invokes each callback once per event, uses the second profile's aliases, and preserves a companion callback.

> **Sources**
>
> - [Profile setup and hook registration](https://github.com/jefdongus/insert-symbols-anki-addon/blob/0822f4c688c7be73a2425884aa02499f278453ff/src/insert_symbols.py#L166-L217)
> - [Browser signal connections](https://github.com/jefdongus/insert-symbols-anki-addon/blob/0822f4c688c7be73a2425884aa02499f278453ff/src/browser_replacer.py#L14-L21)
> - [Anki profile-open dispatch](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/qt/aqt/main.py#L567-L569)
> - [Anki hook append and dispatch](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/pylib/tools/hookslib.py#L86-L132)
> - [Anki wrapper chaining](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/pylib/anki/hooks.py#L77-L93)

## Preserve a deliberately empty symbol list

**Defect** · **Observed in source**

**Why it matters.** Clearing all aliases can break Browser search callbacks during the current session. Reopening the profile then restores aliases the user removed.

The dialog permits removing the last row, and accepting it passes an empty list to the manager. Validation accepts it, the save deletes the old rows, and current consumers receive an update. The editor receives a JSON empty array. Browser search receives `None` and tries to iterate it when the user edits a nonempty query. On profile reopen, zero rows in the existing table produce the same error code as absent storage, so startup seeds the defaults again.

Distinguish first use from a saved empty list, and give every consumer an empty sequence when no aliases are active. Test clearing the list, typing in the editor and Browser, then reopening the profile and checking that the list stays empty.

> **Sources**
>
> - [Dialog save and row removal](https://github.com/jefdongus/insert-symbols-anki-addon/blob/0822f4c688c7be73a2425884aa02499f278453ff/src/symbol_window.py#L260-L293)
> - [Remove an alias](https://github.com/jefdongus/insert-symbols-anki-addon/blob/0822f4c688c7be73a2425884aa02499f278453ff/src/symbol_window.py#L384-L394)
> - [Default seeding and consumer representations](https://github.com/jefdongus/insert-symbols-anki-addon/blob/0822f4c688c7be73a2425884aa02499f278453ff/src/symbol_manager.py#L38-L96)
> - [Validation and save](https://github.com/jefdongus/insert-symbols-anki-addon/blob/0822f4c688c7be73a2425884aa02499f278453ff/src/symbol_manager.py#L113-L174)
> - [Database load and replacement](https://github.com/jefdongus/insert-symbols-anki-addon/blob/0822f4c688c7be73a2425884aa02499f278453ff/src/symbol_manager.py#L226-L260)
> - [Update broadcast](https://github.com/jefdongus/insert-symbols-anki-addon/blob/0822f4c688c7be73a2425884aa02499f278453ff/src/insert_symbols.py#L79-L91)
> - [Browser iteration](https://github.com/jefdongus/insert-symbols-anki-addon/blob/0822f4c688c7be73a2425884aa02499f278453ff/src/browser_replacer.py#L43-L82)

## Make repeated reviewer setup safe

**Risk** · **Observed in source**

**Why it matters.** A companion add-on can make a field editable during review. If it keeps that field when showing the answer, one keypress may trigger duplicate symbol handlers.

The add-on requests setup after both question and answer hooks. Its JavaScript attaches keydown and keyup handlers to each node with a `contenteditable` attribute on every call. The editor path guards against attaching twice to the same field. Apply the same ownership principle to reviewer nodes, and scope the handlers to actual editable fields supplied by the integration.

> **Sources**
>
> - [Reviewer hook registration](https://github.com/jefdongus/insert-symbols-anki-addon/blob/0822f4c688c7be73a2425884aa02499f278453ff/src/insert_symbols.py#L137-L156)
> - [Both reviewer events](https://github.com/jefdongus/insert-symbols-anki-addon/blob/0822f4c688c7be73a2425884aa02499f278453ff/src/insert_symbols.py#L183-L191)
> - [Editor guards and reviewer bindings](https://github.com/jefdongus/insert-symbols-anki-addon/blob/0822f4c688c7be73a2425884aa02499f278453ff/src/replacer.js#L59-L106)
> - [Anki question hook](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/qt/aqt/reviewer.py#L400-L406)
> - [Anki answer hook](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/qt/aqt/reviewer.py#L479-L485)

> **Hypothesis**
>
> In a disposable profile, use a companion stub that keeps a synthetic editable node across a question-to-answer transition. Count callbacks on one keypress and verify that the reviewer still handles its normal keys outside the editable node.

## Check the advertised minimum at startup

**Compatibility defect** · **Observed in source**

**Why it matters.** An older Anki user can receive an archive that contains legacy code and still hit an import error before any symbols are available.

The README advertises Anki 2.0 and 2.1. On a host lacking `anki.utils.pointVersion`, the version dispatcher calls an undefined function with an undefined argument even though the module defines a legacy parser. The entry point calls that dispatcher during import, before registering the feature. Anki 2.1.15's version utilities lack `pointVersion`. Exercise the oldest advertised host with the released package and verify startup and one replacement.

> **Sources**
>
> - [Advertised host versions](https://github.com/jefdongus/insert-symbols-anki-addon/blob/0822f4c688c7be73a2425884aa02499f278453ff/README.md#L13-L17)
> - [Legacy parser and dispatcher](https://github.com/jefdongus/insert-symbols-anki-addon/blob/0822f4c688c7be73a2425884aa02499f278453ff/src/get_version.py#L36-L58)
> - [Import-time version selection](https://github.com/jefdongus/insert-symbols-anki-addon/blob/0822f4c688c7be73a2425884aa02499f278453ff/src/insert_symbols.py#L16-L42)
> - [Anki 2.1.15 version utilities](https://github.com/ankitects/anki/blob/442df9d6689bc0395e80c4c28282c2f7814e2a51/anki/utils.py)
