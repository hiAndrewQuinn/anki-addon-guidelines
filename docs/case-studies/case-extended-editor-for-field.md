# Case study of Extended Editor for Field

> Follow an Anki field from the main editor through a TinyMCE dialog and back.

Extended Editor for Field opens the focused field in a separate dialog for rich-text editing, including table edits. The study examines the Python and HTML members shipped by AnkiWeb and checks the relevant host APIs in Anki 25.09.2. The add-on was inspected as source. Desktop behaviour remains untested.

> **Sources**
>
> - [AnkiWeb listing](https://ankiweb.net/shared/info/805891399)
> - [Author's support thread](https://forums.ankiweb.net/t/extended-editor-for-field-for-tables-search-replace-official-thread/552/1)
> - [Shipped field editor and dialog, branch 1 archive](https://ankiweb.net/svc/shared/download-addon/805891399?t=1751798460&minpt=66&maxpt=250800&bidx=1)

## Source and release evidence

| Anki selector | AnkiWeb response | SHA-256 |
| --- | --- | --- |
| 25.09.2 (`p=250902`) | Branch `1`, `minpt=66`, `maxpt=250800` | `8def7c406124f843f61414811b959609779b43d1c0f4d244f89114f8769bfa75` |
| 2.1.65 (`p=65`) | Branch `0`, `minpt=22`, `maxpt=-65` | `5c3dd9b80221c05bea880fcc5dfe6626a02c4c3cf1d641fb873237c525c0f76a` |

Both downloads were acquired on 2026-12-17 as `extended_editor_for_field_for_tables_searchreplace_.ankiaddon` and carried the same AnkiWeb modification time, `2025-07-06T10:41:00Z`. The branch 1 manifest records `2025-07-06T08:27:33Z` and the branch 0 manifest records `2023-07-31T14:04:04Z`. Neither carries a package version. No corresponding public source repository or GitHub release was located. The findings use the shipped branch 1 archive as the source snapshot. It contains 132 files and 61 directory entries. The SHA-256 pins that snapshot, and a comparison with an upstream commit is unavailable. A file and line reference below identifies a member of that archive.

Branch 1 bundles TinyMCE 6.5.1. The default opening shortcut is Ctrl+0 and the dialog accepts Save or Ctrl+Return. It uses Times New Roman at size 20, left-to-right text and two configurable toolbars. Anki's built-in HTML processing is enabled when the edited field is returned. The add-on invokes Anki's external-paste preprocessing on the full field output. This can change markup on a save even when the learner leaves that portion unedited.

> **Sources**
>
> - [AnkiWeb request for 25.09.2](https://ankiweb.net/shared/download/805891399?v=2.1&p=250902)
> - [Resolved branch 1 archive and shipped settings](https://ankiweb.net/svc/shared/download-addon/805891399?t=1751798460&minpt=66&maxpt=250800&bidx=1)
> - [AnkiWeb request for 2.1.65](https://ankiweb.net/shared/download/805891399?v=2.1&p=65)
> - [Resolved branch 0 archive](https://ankiweb.net/svc/shared/download-addon/805891399?t=1751798460&minpt=22&maxpt=-65&bidx=0)
> - [Anki 25.09.2 download and redirect parsing](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/qt/aqt/addons.py#L1106-L1157)
> - [Anki 2.1.65 download and redirect parsing](https://github.com/ankitects/anki/blob/aa9a734f695d0b0981aa3c0aaa2745ce86832f08/qt/aqt/addons.py#L1019-L1071)
> - [Anki external-paste preprocessing](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/qt/aqt/editor.py#L1006-L1023)

## Keep a failed read distinct from an empty edit

**Defect** · **Observed in source**

**Why it matters.** A learner who tries to save can lose a populated field if the dialog receives no HTML from the webview and treats that result as a request to clear the field.

The Save path reads the TinyMCE result and passes it through the HTML helper. The helper displays an error on a non-string result and returns an empty string. The dialog then accepts that string. Its completion callback only checks that the result is a string before assigning it to the field. For an existing note it calls the note's save method. This establishes the write path if the callback returns a non-string result. The Save button is wired before the document loads, and whether an early click produces that result needs a desktop check.

Represent read failure separately from a successful empty edit. Enable Save after the editor is ready and leave it open when a read fails. Check the original field and pending draft after a simulated read failure, then verify that deliberately clearing the field still saves.

> **Sources**
>
> - [Archive members dialog.py lines 62–99 and helpers.py lines 40–47](https://ankiweb.net/svc/shared/download-addon/805891399?t=1751798460&minpt=66&maxpt=250800&bidx=1)
> - [Archive member external_js_editor_for_field.py lines 68–95](https://ankiweb.net/svc/shared/download-addon/805891399?t=1751798460&minpt=66&maxpt=250800&bidx=1)
> - [Anki save callback and legacy alias](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/qt/aqt/editor.py#L650-L660)
> - [Anki existing-note write](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/pylib/anki/notes.py#L82-L91)

> **Hypothesis**
>
> In a disposable profile with a populated synthetic field, use a stub webview read that returns no value and trigger Save. Check for an error and verify the original field remains intact. Separately return a successful empty string and verify only that attempt clears the field.

## Change text case while preserving markup

**Defect** · **Observed in source**

**Why it matters.** Changing the case of selected words can also change the CSS classes and link destinations that give a note its appearance and meaning.

The uppercase and lowercase shortcuts fetch the selected fragment as serialized HTML, change the case of the entire string and reinsert it as HTML. That transformation also changes attribute values, including class names and case-sensitive link paths. The source establishes the input to reinsertion. A particular page's rendering and a particular link's destination still depend on the saved content and its surroundings.

Apply the transformation to text nodes in the selected fragment. Check a selection that includes a styled span and a benign mixed-case link. Verify the visible words changed case and the class and link target survived the save.

> **Sources**
>
> - [Archive member template_tiny6_body.html lines 169–170](https://ankiweb.net/svc/shared/download-addon/805891399?t=1751798460&minpt=66&maxpt=250800&bidx=1)

## Apply the same discard policy to mouse and keyboard

**Defect** · **Observed in source**

**Why it matters.** A learner can dismiss unsaved changes with Escape even though the same dialog asks for confirmation when they click Cancel.

The Cancel button calls a custom handler that asks before discarding, and the title-bar close event has its own confirmation. When Escape reaches the Qt dialog, Qt calls its rejection method. The subclass inherits that method, leaving the keyboard path outside its custom confirmation handler. Use one guarded rejection path for these exits. Verify Cancel, the title-bar close button, and Escape from a focus position where the dialog receives it.

> **Sources**
>
> - [Archive member dialog.py lines 62–74 and 102–115](https://ankiweb.net/svc/shared/download-addon/805891399?t=1751798460&minpt=66&maxpt=250800&bidx=1)
> - [Qt QDialog Escape behaviour](https://doc.qt.io/qt-6/qdialog.html#escape-key)

## Preserve user preferences during a settings migration

**Compatibility defect** · **Observed in source**

**Why it matters.** After an upgrade, a copied profile can lose its preferred font, writing direction and shortcut on open.

The profile-loaded hook reads the merged configuration and checks `auto_reset_number`. When the marker is missing or at most 1, it reloads the package defaults, sets the marker to 2 and writes the result as the new settings. Anki writes that object into the saved configuration, so the prior overrides are replaced. The marker limits how often the reset runs. The reset still affects unrelated preferences.

Migrate the settings whose meaning changed and retain compatible overrides for other keys. Check a previous settings fixture with an older marker and a customized shortcut and text direction, then open the profile twice and verify both settings survive.

> **Sources**
>
> - [Archive member __init__.py lines 20–29](https://ankiweb.net/svc/shared/download-addon/805891399?t=1751798460&minpt=66&maxpt=250800&bidx=1)
> - [Archive member config.md lines 7–14](https://ankiweb.net/svc/shared/download-addon/805891399?t=1751798460&minpt=66&maxpt=250800&bidx=1)
> - [Anki configuration merge and write](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/qt/aqt/addons.py#L706-L730)
