# Case study of Button Colours (Good, Again)

> Follow rating labels through Anki's reviewer filter and compare the palettes shipped to older clients.

Button Colours wraps the text of Anki's rating buttons in colour markup. Its entry point registers one reviewer filter and reads its palette from Anki's add-on configuration. This study compares version-selected AnkiWeb archives and checks reviewer and configuration code in Anki 2.1.54 and 25.09.2. Desktop behaviour was assessed from source.

> **Sources**
>
> - [AnkiWeb listing](https://ankiweb.net/shared/info/2494384865)
> - [Pinned reviewer filter](https://github.com/teaqu/anki-button-colours/blob/8dcd2aa804d7834e4ca7622dcf0dff2d6fa46493/button_colours/__init__.py)
> - [Pinned palette defaults](https://github.com/teaqu/anki-button-colours/blob/8dcd2aa804d7834e4ca7622dcf0dff2d6fa46493/button_colours/config.json)

## Source and release evidence

| Anki selector | Channel metadata | SHA-256 | Source match |
| --- | --- | --- | --- |
| 2.1.49 (`p=49`) | Branch `1`, `minpt=35`, `maxpt=-49` | `d08b8ca308bd64c1d0d2935fdd8183d806f01b7c7314aa322beaaa7367aaff21` | Verified after CRLF-to-LF normalization against `45d3c7214eb3b077e75a250ba6be89acca75f484` |
| 2.1.54 (`p=54`) and 25.09.2 (`p=250902`) | Branch `2`, `minpt=50`, `maxpt=54` | `7e587cfedefc2bf378c6e5560784d338c97adb6c87d041c92ca79f9916e0204b` | Verified after CRLF-to-LF normalization against `8dcd2aa804d7834e4ca7622dcf0dff2d6fa46493` |

Each download had the filename `Button_Colours_Good_Again.ankiaddon` and the channel modification time `2022-09-27T10:18:23Z`. The archives were acquired on 2026-12-17. Both contain only `__init__.py` and `config.json`, with no manifest or package version. Each member was compared to the corresponding Git blob. The repository has older Git tags and no GitHub release assets.

Branch 2 ships these colours in rating-ID order.

| Answer count | Light theme | Dark theme |
| --- | --- | --- |
| 2 | red, green | `#EB212E`, `#30B700` |
| 3 | red, green, blue | `#EB212E`, `#30B700`, `#00AEEF` |
| 4 | red, darkorange, green, blue | `#EB212E`, `#FFC600`, `#30B700`, `#00AEEF` |

Branch 1 uses one palette for all themes. Its lists match the light theme above with `orange` as the second colour for four answers. The reviewer findings below use branch 2.

> **Sources**
>
> - [AnkiWeb request for 2.1.49](https://ankiweb.net/shared/download/2494384865?v=2.1&p=49)
> - [Resolved branch 1 archive](https://ankiweb.net/svc/shared/download-addon/2494384865?t=1664273903&minpt=35&maxpt=-49&bidx=1)
> - [AnkiWeb request for 2.1.54](https://ankiweb.net/shared/download/2494384865?v=2.1&p=54)
> - [AnkiWeb request for 25.09.2](https://ankiweb.net/shared/download/2494384865?v=2.1&p=250902)
> - [Resolved branch 2 archive](https://ankiweb.net/svc/shared/download-addon/2494384865?t=1664273903&minpt=50&maxpt=54&bidx=2)
> - [Anki 2.1.49 download path](https://github.com/ankitects/anki/blob/dc80804af6a2dfd6900fb61f30fbe63b9f767311/qt/aqt/addons.py#L963-L1015)
> - [Anki 2.1.54 download path](https://github.com/ankitects/anki/blob/b6a7760cb4041cfeb3a2aab757050a989f6a7493/qt/aqt/addons.py#L1015-L1067)
> - [Anki 25.09.2 download path](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/qt/aqt/addons.py#L1106-L1157)
> - [Branch 1 palette](https://github.com/teaqu/anki-button-colours/blob/45d3c7214eb3b077e75a250ba6be89acca75f484/button_colours/config.json)
> - [Branch 2 palette](https://github.com/teaqu/anki-button-colours/blob/8dcd2aa804d7834e4ca7622dcf0dff2d6fa46493/button_colours/config.json)

## Keep the supplied labels and rating IDs

**Good example** · **Observed in source**

**Why it matters.** Restyling a rating button can preserve the learner's translated label, another add-on's label contribution, and the same rating action.

Anki starts with translated labels and passes the rating-ID and label pairs through its reviewer filter. Button Colours walks the supplied sequence in order, chooses each colour by the incoming rating ID, and wraps the incoming label. Anki's renderer still uses the original IDs for its button commands, shortcut hints, and due-time labels. Anki 25.09.2 resolves each shortcut hint from the active binding. A preceding companion callback's label text stays inside the added colour markup, although a companion that specifies its own foreground can affect the final colour.

Test with a translated label and a companion callback that changes one label. Check the visible text and the selected rating after keyboard and mouse activation.

> **Sources**
>
> - [Preserved order, IDs, and labels](https://github.com/teaqu/anki-button-colours/blob/8dcd2aa804d7834e4ca7622dcf0dff2d6fa46493/button_colours/__init__.py#L15-L35)
> - [Anki 2.1.54 filter and native buttons](https://github.com/ankitects/anki/blob/b6a7760cb4041cfeb3a2aab757050a989f6a7493/qt/aqt/reviewer.py#L819-L874)
> - [Anki 25.09.2 filter and native buttons](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/qt/aqt/reviewer.py#L886-L943)

## Preserve theme defaults when a palette is incomplete

**Risk** · **Observed in source**

**Why it matters.** A learner who supplies only one colour can lose the remaining defaults. The add-on can then force dark text onto a dark-theme control.

Anki merges user settings at the top level. An override of `colours-dark` replaces that whole object, including its answer-count lists. If the current count's list is absent or empty, the filter returns the incoming tuple unchanged. If the list is nonempty and shorter than the ratings it covers, the filter wraps labels with missing entries in black markup. The source establishes which foreground it requests. Readability depends on the background and any other styling.

Validate the palette structure and define how individual colour overrides inherit defaults. If a rating has no applicable colour after normalization, pass its label through so the active theme or a companion callback supplies the foreground.

> **Sources**
>
> - [Anki 2.1.54 top-level config merge](https://github.com/ankitects/anki/blob/b6a7760cb4041cfeb3a2aab757050a989f6a7493/qt/aqt/addons.py#L679-L689)
> - [Anki 25.09.2 top-level config merge](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/qt/aqt/addons.py#L706-L716)
> - [Theme selection, empty-list pass-through, and black fallback](https://github.com/teaqu/anki-button-colours/blob/8dcd2aa804d7834e4ca7622dcf0dff2d6fa46493/button_colours/__init__.py#L8-L33)

> **Hypothesis**
>
> On a disposable dark-theme profile, save a nonempty one-colour override for the four-answer palette and open a review answer. Inspect the remaining three foregrounds against their actual backgrounds. Test an empty list and an omitted palette key as separate cases, then check whether an earlier companion label remains readable.

## Record the branch as well as the timestamp

**Compatibility note** · **Observed in source**

**Why it matters.** Two users can download packages with the same name and update time and receive different theme behaviour. The client version and resolved branch identify which package to inspect.

AnkiWeb returned the single-palette package to Anki 2.1.49 and the two-palette package to Anki 2.1.54 and 25.09.2. Both branches report the same timestamp. Only a negative maximum triggers the upper-version check in Anki’s compatibility predicate. The positive `maxpt=54` is consistent with the newer selector receiving branch 2. These results establish delivery and archive contents. They leave desktop operation untested.

> **Sources**
>
> - [Branch 1 release archive](https://ankiweb.net/svc/shared/download-addon/2494384865?t=1664273903&minpt=35&maxpt=-49&bidx=1)
> - [Branch 2 release archive](https://ankiweb.net/svc/shared/download-addon/2494384865?t=1664273903&minpt=50&maxpt=54&bidx=2)
> - [Anki 2.1.54 compatibility predicate](https://github.com/ankitects/anki/blob/b6a7760cb4041cfeb3a2aab757050a989f6a7493/qt/aqt/addons.py#L130-L137)
> - [Anki 25.09.2 compatibility predicate](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/qt/aqt/addons.py#L132-L139)
