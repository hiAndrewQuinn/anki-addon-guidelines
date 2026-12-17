# Case study of Advanced Review Bottom Bar

> Restyle review controls while preserving scheduling and companion add-on behavior.

Advanced Review Bottom Bar customizes Anki's reviewer controls, rating buttons, styling, and card information sidebar. It also offers Skip modes that can change the review queue. This source-only study traced those paths against Anki 25.09.2. The add-on was never loaded into Anki.

> **Sources**
>
> - [AnkiWeb listing](https://ankiweb.net/shared/info/1136455830)
> - [Add-on features and settings](https://github.com/noobj2/Anki-Advanced-Review-Bottombar/blob/7fd5c16090b5b7c0e2f26d040a6552680d29684c/README.md)

## Source and release evidence

| Item | Evidence |
| --- | --- |
| AnkiWeb package | `Advanced_Review_Bottom_Bar.ankiaddon`, ID `1136455830`, retrieved 2026-12-17 with Anki 25.09.2 selector `p=250902` |
| AnkiWeb metadata | Branch `3`, `minpt=231000`, `maxpt=250902`, modification time `2025-10-03T19:55:16Z` |
| AnkiWeb SHA-256 | `13b92dc0cecfc6440d47acfa0294c0b7c7118313fc14c0f7629e3a77bb2407b6` |
| GitHub package | v3.6.1, retrieved separately on 2026-12-17 as `ARBb-v3.6.1.ankiaddon` |
| GitHub SHA-256 | `13b92dc0cecfc6440d47acfa0294c0b7c7118313fc14c0f7629e3a77bb2407b6` |
| Source match | Partial against `7fd5c16090b5b7c0e2f26d040a6552680d29684c`. In each archive, 51 files match Git byte for byte. The remaining 49 files are AppleDouble packaging metadata under `__MACOSX/`, absent from Git. Directory entries were skipped. |

Both channels returned identical bytes. The local manifest contains package ID `1136455830` and name `Advanced Review Bottombar`. AnkiWeb provides its branch and version bounds separately in the redirect. Requests with `p=231000`, `p=250903`, and `p=260905` followed the same redirect. A request with `p=230910` returned HTTP 404. These requests establish the download behavior. Desktop compatibility remains untested.

The shipped config enables button colors, main-screen styling, tooltips, and the Info and Skip buttons. It leaves Show Skipped and Undo Review hidden. The shortcut strings are `f4`, `c`, `Alt + c`, and `x` for Info, Skip, Show Skipped, and Undo Review respectively. Skip Method is `0`. The add-on treats values `1` and `2` as Bury and Suspend. The Skip dispatcher can also use Bury with Method `0` when the scheduler version is greater than `2`. Speed Focus and Rebuild Empty All integrations are off by default.

> **Sources**
>
> - [Anki 25.09.2 download and redirect handling](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/qt/aqt/addons.py#L1112-L1165)
> - [AnkiWeb request](https://ankiweb.net/shared/download/1136455830?v=2.1&p=250902)
> - [Resolved AnkiWeb package](https://ankiweb.net/svc/shared/download-addon/1136455830?t=1759521316&minpt=231000&maxpt=250902&bidx=3)
> - [GitHub v3.6.1 release](https://github.com/noobj2/Anki-Advanced-Review-Bottombar/releases/tag/v3.6.1)
> - [Packaged manifest](https://github.com/noobj2/Anki-Advanced-Review-Bottombar/blob/7fd5c16090b5b7c0e2f26d040a6552680d29684c/manifest.json)
> - [Packaged defaults](https://github.com/noobj2/Anki-Advanced-Review-Bottombar/blob/7fd5c16090b5b7c0e2f26d040a6552680d29684c/config.json)
> - [Skip dispatcher](https://github.com/noobj2/Anki-Advanced-Review-Bottombar/blob/7fd5c16090b5b7c0e2f26d040a6552680d29684c/Bottom_Bar.py#L103-L125)

## Restore only cards the Skip action changed

**Defect** · **Observed in source**

**Why it matters.** Restoring a skipped card can also change the bury state of cards the learner never skipped.

When Bury handles Skip, the add-on records that card ID and buries it. Show Skipped or leaving review invokes the restore path. It searches for every buried card in the collection, uses Anki's legacy selected-deck unbury operation, then sends all unrelated buried IDs through the manual bury operation. Anki 25.09.2 uses different queue values for scheduler and manual burial. A scheduler-buried card sent through this path is reclassified as manually buried, including outside the selected deck.

Restore the intersection of tracked IDs and cards still buried using Anki 25.09.2's exact-ID `sched.unbury_cards(ids)`. Keep tracking by collection and action until restoration succeeds. Exercise the restore with a skipped card, an unrelated scheduler-buried card, and an unrelated manually buried card in the selected deck and another deck. Verify that only the skipped card changes.

> **Sources**
>
> - [Record and restore skipped cards](https://github.com/noobj2/Anki-Advanced-Review-Bottombar/blob/7fd5c16090b5b7c0e2f26d040a6552680d29684c/Skip.py#L9-L41)
> - [Restore lifecycle hooks](https://github.com/noobj2/Anki-Advanced-Review-Bottombar/blob/7fd5c16090b5b7c0e2f26d040a6552680d29684c/Skip.py#L55-L67)
> - [Legacy unbury and bury APIs](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/pylib/anki/scheduler/legacy.py#L29-L39)
> - [Exact-ID unbury and manual bury default](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/pylib/anki/scheduler/base.py#L140-L175)
> - [Selected deck scope and queue transitions](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/rslib/src/scheduler/bury_and_suspend.rs#L71-L110)

## Preserve answer-button hooks and active shortcuts

**Compatibility defect** · **Observed in source**

**Why it matters.** A styling setting can hide labels supplied by another add-on or show a key that no longer rates the card.

Anki 25.09.2 runs the `reviewer_will_init_answer_buttons` filter while building the rating buttons. With Button Colors enabled, the add-on replaces the list builder and renderer. The replacement list omits the filter, so a companion's label changes are bypassed. The replacement tooltip also uses the button's ordinal number as the shortcut hint. Anki's reviewer registrations and native hints use the active key preferences, which can differ from those numbers.

Preserve the host's filtered answer list when applying visual changes and source shortcut hints from the active binding. A regression fixture can change a rating label through the filter and remap or disable a rating key. Check both the rendered hint and the key's actual behavior.

> **Sources**
>
> - [Replacement list and rendering assignments](https://github.com/noobj2/Anki-Advanced-Review-Bottombar/blob/7fd5c16090b5b7c0e2f26d040a6552680d29684c/Button_Colors.py#L54-L102)
> - [Ordinal shortcut tooltip and method replacements](https://github.com/noobj2/Anki-Advanced-Review-Bottombar/blob/7fd5c16090b5b7c0e2f26d040a6552680d29684c/Button_Colors.py#L217-L246)
> - [Anki answer key registration](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/qt/aqt/reviewer.py#L596-L608)
> - [Anki answer filter and shortcut hints](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/qt/aqt/reviewer.py#L886-L937)

## Validate presets before replacing working settings

**Defect** · **Observed in source**

**Why it matters.** Loading an unreadable or wrong-shaped backup can interrupt settings editing. A saved value of the wrong shape can also prevent the add-on from loading at the next restart.

The file chooser reads and parses JSON before confirmation without handling read or parse errors. When the user confirms a parsed value, the dialog writes it and reports success before refreshing the configuration. Anki 25.09.2 stores that value as the user override and merges it into the defaults on read. A file containing JSON `null` parses successfully, but the next merge raises `TypeError`, including when the add-on reads configuration during startup.

Validate the parsed top-level object and the fields consumers depend on after merging defaults. Keep the prior configuration if any check fails. Exercise one valid old preset and one wrong-shaped file, checking that the latter leaves the old settings available after restart.

> **Sources**
>
> - [Preset chooser and write](https://github.com/noobj2/Anki-Advanced-Review-Bottombar/blob/7fd5c16090b5b7c0e2f26d040a6552680d29684c/Settings.py#L2385-L2409)
> - [Configuration read on load](https://github.com/noobj2/Anki-Advanced-Review-Bottombar/blob/7fd5c16090b5b7c0e2f26d040a6552680d29684c/__init__.py#L4-L11)
> - [Anki configuration merge and write](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/qt/aqt/addons.py#L706-L730)
