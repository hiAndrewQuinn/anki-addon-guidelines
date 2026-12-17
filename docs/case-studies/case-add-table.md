# Case study of Add Table

> Follow table creation from an editor command to the active note field.

Add Table offers two editor actions through one command. With a selection it converts pipe-delimited text to an HTML table. With no selection it opens a Qt dialog for inserting a new table. The study compares the distributed releases and traces the AnkiWeb-matching source against Anki 2.1.65 and 25.09.2. Desktop behaviour was assessed from source.

> **Sources**
>
> - [AnkiWeb listing](https://ankiweb.net/shared/info/1237621971)
> - [Documented input formats](https://github.com/ijgnd/anki__editor_add_table/blob/f236029d43ae8f65fa93a684ba13ea1bdfe64852/ankiweb.html#L1-L15)
> - [Editor command and toolbar registration](https://github.com/ijgnd/anki__editor_add_table/blob/f236029d43ae8f65fa93a684ba13ea1bdfe64852/src/addTable.py#L399-L425)

## Source and release evidence

| Item | Evidence |
| --- | --- |
| AnkiWeb archive | `Add_Table.ankiaddon`, retrieved 2026-12-17 with Anki 2.1.65 (`p=65`) and Anki 25.09.2 (`p=250902`) |
| AnkiWeb redirect | Both selectors returned branch `3`, `minpt=50`, `maxpt=65`, modification time `2023-06-18T11:37:12Z`, and the same archive bytes |
| AnkiWeb SHA-256 | `1fc533e4fbe65d5b6d4c5d354e9a9e3225f2054ecb360ebda2c77a4f7b915126` |
| AnkiWeb source match | Partial against `f236029d43ae8f65fa93a684ba13ea1bdfe64852`. Eleven of fourteen files match byte for byte. The Qt 5 and Qt 6 generated form modules are absent from Git, and the archive manifest adds a modification timestamp and changes formatting. |
| GitHub archive | `anki__editor_add_table__2020-07-24_1.ankiaddon`, release tag `3`, published `2020-07-24T15:17:07Z`, retrieved 2026-12-17 |
| GitHub SHA-256 | `c8eae735ff0bd6ac30a1849c91c1db77847d6f1f475522d06d01d5cd35970479` |
| GitHub source match | Partial against tag commit `61ad1978100e0d3a9b7704b179a74b7809f5326b`. Two of twelve files match byte for byte, counting the renamed license. Four differ and six are absent from the tag. Nine files also match a nearby later source commit. |

Directory entries were excluded from the counts. The AnkiWeb archive manifest identifies package `1237621971`, has no human-readable version, and contains branch index `1` and modification time `2023-06-18T08:46:33Z`. The branch observed for both AnkiWeb requests comes from the response URL. The GitHub tag, the AnkiWeb response timestamp, and the archive manifest describe separate parts of the release record. Neither download establishes desktop compatibility.

The AnkiWeb package defaults to Ctrl+0 and a two-column, three-row table with the first row as the header. The dialog limits are 10 columns and 100 rows. The default style is `basic - full width`, with equal column widths, placeholders in header and body, no centering, and inherited horizontal and vertical alignment. The dialog defaults to saving its last accepted settings. For selected text, the first row becomes a header by default when there is no alignment row. The Markdown package conversion branch is disabled in this revision.

> **Sources**
>
> - [AnkiWeb request for 2.1.65](https://ankiweb.net/shared/download/1237621971?v=2.1&p=65)
> - [AnkiWeb request for 25.09.2](https://ankiweb.net/shared/download/1237621971?v=2.1&p=250902)
> - [Resolved AnkiWeb archive](https://ankiweb.net/svc/shared/download-addon/1237621971?t=1687088232&minpt=50&maxpt=65&bidx=3)
> - [Anki 2.1.65 download handling](https://github.com/ankitects/anki/blob/aa9a734f695d0b0981aa3c0aaa2745ce86832f08/qt/aqt/addons.py#L1019-L1071)
> - [Anki 25.09.2 download handling](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/qt/aqt/addons.py#L1106-L1157)
> - [Pinned manifest](https://github.com/ijgnd/anki__editor_add_table/blob/f236029d43ae8f65fa93a684ba13ea1bdfe64852/src/manifest.json)
> - [Qt Designer form](https://github.com/ijgnd/anki__editor_add_table/blob/f236029d43ae8f65fa93a684ba13ea1bdfe64852/designer/addtable.ui)
> - [GitHub release tag 3](https://github.com/ijgnd/anki__editor_add_table/releases/tag/3)
> - [GitHub release archive](https://github.com/ijgnd/anki__editor_add_table/releases/download/3/anki__editor_add_table__2020-07-24_1.ankiaddon)
> - [Source at tag 3](https://github.com/ijgnd/anki__editor_add_table/tree/61ad1978100e0d3a9b7704b179a74b7809f5326b/src)
> - [Later source with nine matching files](https://github.com/ijgnd/anki__editor_add_table/tree/cd34e340638b571cfb860422d9899ce3f48d003f/src)
> - [Shipped settings](https://github.com/ijgnd/anki__editor_add_table/blob/f236029d43ae8f65fa93a684ba13ea1bdfe64852/src/config.json)
> - [Disabled Markdown package path](https://github.com/ijgnd/anki__editor_add_table/blob/f236029d43ae8f65fa93a684ba13ea1bdfe64852/src/addTable.py#L257-L294)

## Resolve a saved style against the active style map

**Defect** · **Observed in source**

**Why it matters.** A custom style collection can be valid on its own and still leave the table dialog offering a style it cannot use.

Anki merges add-on overrides at the top level, so a custom `table_style_css_V4` map replaces the shipped map. The schema allows custom style names. If the saved default name is missing, the profile-load callback saves `basic - full width` without checking whether the custom map includes it. The dialog lists that name first and accepting it indexes the effective style map directly, raising `KeyError`. The selected-text path also indexes the configured style name directly.

Validate name references against the effective style map before either command uses them. Choose an available style or give an actionable error if the map is empty. Check with an older saved style name and a valid custom map containing only one new style.

> **Sources**
>
> - [Anki top-level config merge](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/qt/aqt/addons.py#L706-L716)
> - [Custom style schema](https://github.com/ijgnd/anki__editor_add_table/blob/f236029d43ae8f65fa93a684ba13ea1bdfe64852/src/config.schema.json#L66-L88)
> - [Profile-load fallback](https://github.com/ijgnd/anki__editor_add_table/blob/f236029d43ae8f65fa93a684ba13ea1bdfe64852/src/update_config.py#L152-L158)
> - [Dialog selection and direct lookup](https://github.com/ijgnd/anki__editor_add_table/blob/f236029d43ae8f65fa93a684ba13ea1bdfe64852/src/addTable.py#L139-L143)
> - [Dialog and selected-text lookups](https://github.com/ijgnd/anki__editor_add_table/blob/f236029d43ae8f65fa93a684ba13ea1bdfe64852/src/addTable.py#L203-L212)
> - [Selected-text style lookup](https://github.com/ijgnd/anki__editor_add_table/blob/f236029d43ae8f65fa93a684ba13ea1bdfe64852/src/addTable.py#L355-L359)

## Keep literal data rows during conversion

**Defect** · **Observed in source**

**Why it matters.** A learner who marks cells with colons can lose an entire row when the selected text becomes a table.

The documented alignment row uses dashes with optional colons. The predicate also accepts empty or colon-only cells after trimming the colons. If a normal first row is followed by `: | :`, that second row becomes alignment metadata and is omitted from the resulting HTML. The first row is promoted to a header even if the user's default is to use plain cells. Require a dash in each delimiter cell for this grammar and check that ambiguous rows remain content.

The output uses ordinary table, header, and data elements. Check the saved field as well as a card render with the add-on disabled. A regression fixture should preserve literal colon cells and still right-align a column when the separator actually contains `---:`.

> **Sources**
>
> - [Documented optional alignment row](https://github.com/ijgnd/anki__editor_add_table/blob/f236029d43ae8f65fa93a684ba13ea1bdfe64852/ankiweb.html#L8-L15)
> - [Alignment recognition and row selection](https://github.com/ijgnd/anki__editor_add_table/blob/f236029d43ae8f65fa93a684ba13ea1bdfe64852/src/addTable.py#L313-L353)
> - [Table markup](https://github.com/ijgnd/anki__editor_add_table/blob/f236029d43ae8f65fa93a684ba13ea1bdfe64852/src/addTable.py#L99-L112)
> - [Header and body rendering](https://github.com/ijgnd/anki__editor_add_table/blob/f236029d43ae8f65fa93a684ba13ea1bdfe64852/src/addTable.py#L355-L396)

## Bind deferred insertion to the original edit

**Risk** · **Observed in source**

**Why it matters.** When insertion waits for focus to settle, the active field or selection can change before the table reaches the editor.

On versions newer than Anki 2.1.49, the common insertion helper schedules the HTML insertion 40 ms later inside the editor webview. The delay was introduced to address an insertion-position problem. The callback has no check for the original note, field, or selection. Anki's toolbar handler saves the note before calling the command and requests focus retention, but the add-on's timer runs after that handoff. Carry enough edit context to check the target at insertion time, or abort with feedback if the original edit is no longer active.

> **Sources**
>
> - [Commit introducing the delay](https://github.com/ijgnd/anki__editor_add_table/commit/f236029d43ae8f65fa93a684ba13ea1bdfe64852)
> - [Deferred insertion and shared callers](https://github.com/ijgnd/anki__editor_add_table/blob/f236029d43ae8f65fa93a684ba13ea1bdfe64852/src/addTable.py#L82-L112)
> - [Anki 2.1.65 toolbar command wrapper](https://github.com/ankitects/anki/blob/aa9a734f695d0b0981aa3c0aaa2745ce86832f08/qt/aqt/editor.py#L211-L231)
> - [Anki 25.09.2 toolbar command wrapper](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/qt/aqt/editor.py#L236-L254)

> **Hypothesis**
>
> Using synthetic notes with distinct markers in two fields, trigger conversion and change fields or notes immediately. Inspect both fields after the deferred callback. A context-aware insertion should modify the intended selection or leave both fields intact when the selection is stale.

## Keep the toolbar action available without a shortcut

**Compatibility note** · **Observed in source**

**Why it matters.** Clearing a shortcut to resolve a key conflict also removes the visible command from the editor.

The toolbar filter only calls `Editor.addButton()` when `Key_insert_table` is truthy. In Anki 25.09.2, the host API registers a shortcut only when keys are supplied and always returns toolbar markup. Give the command and its binding independent lifetimes when the setting is intended to configure only the key. Test a cleared binding and make sure the visible action still works.

> **Sources**
>
> - [Add-on toolbar filter](https://github.com/ijgnd/anki__editor_add_table/blob/f236029d43ae8f65fa93a684ba13ea1bdfe64852/src/addTable.py#L412-L425)
> - [Anki shortcut registration and button markup](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/qt/aqt/editor.py#L236-L290)
