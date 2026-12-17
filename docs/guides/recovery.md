# Sync, migrations, and recovery

> Preserve the user's collection through upgrades, profile switches, interrupted jobs, and uninstall.

Write down what your feature stores and what Anki owns. Users should be able to tell what follows their collection, what survives an add-on update, and what they should export before removing the add-on.

## Map each kind of data

| Data | Durable location and recovery |
| --- | --- |
| Notes, tags, decks, and scheduling | Use Anki's collection APIs. Exercise Undo and sync on disposable data. Keep the data usable after uninstall. |
| Media | Use Anki's media APIs. Test names and references on a second disposable profile. Use a media-inclusive export when verifying recovery. |
| Add-on settings | Document defaults in `config.json` and `config.md`. Preserve existing overrides and migrate older shapes explicitly. |
| Add-on-owned persistent files | Put upgrade-persistent files in `user_files`. Provide export for important data and document the effect of uninstall. |
| Derived cache | Define when to invalidate and how to rebuild it. Keep irreplaceable user work elsewhere. |

Automatic collection backups omit media. A recovery exercise should include opening the backup or export in a spare profile and checking the data you promised to restore.

[Anki backups](https://docs.ankiweb.net/manual/backups) · [Add-on configuration](https://docs.ankiweb.net/addons/addon-config) · [Anki sync](https://docs.ankiweb.net/manual/syncing)

## Migrate in explicit steps

1. Read the stored version and inspect the affected items. Validate the planned change before writing. Offer a preview and backup instructions for a destructive or irreversible migration.
2. Perform each collection change through Anki. For a small user-approved change, prefer one undoable batch. For jobs split into independently committed batches, track completed work and report what can be undone.
3. Record completion after the relevant write succeeds. Make reconciliation safe if the process stops between a commit and the completion record. For example, determine whether each item already has the desired value before retrying.
4. Verify the upgraded profile, then test a clean install, a second run with the same input, a restore, and a sync round trip if the migration touches synced data.

A custom undo entry can combine supported collection operations into one menu action. It does not roll back external API calls, files, or earlier commits after a later step fails. A migration with those effects needs its own recovery policy. For example, if a job migrates and commits records in batches, keep a list of completed IDs and recheck each record on restart. After an interruption between a commit and bookkeeping, a record already at the target state can be recorded as complete without repeating the write. Keep an export of the original data for a full rollback.

For a batch that accepts valid rows and skips invalid ones, keep the original input position through validation and the collection write. Return an outcome for each input, including the created note ID when available. Document which rows share a transaction and how duplicate checks treat entries within the request. [Anki MCP Server case study](../case-studies/case-anki-mcp-server.md#report-validation-and-commit-outcomes-for-every-input)

For an edit that replaces generated media, stage the new files under fresh names through the media API. Switch the note references in an undoable collection operation and retain the prior assets for the promised recovery period. Verify that Undo restores both the references and the expected file contents. [Image Occlusion Enhanced case study](../case-studies/case-image-occlusion-enhanced.md#keep-the-old-mask-available-when-saving-an-edit)

[Anki undo guidance](https://forums.ankiweb.net/t/add-on-porting-notes-for-anki-2-1-45/11212#undoredo-4) · [Anki collection APIs](https://docs.ankiweb.net/addons/the-anki-module)

## Confirm the scope of bulk edits

When users select notes of different types, define how the field picker chooses its fields. Before replacing content, show how many selected notes have the chosen field and how many will be skipped. Recheck that scope in the collection operation and ask for fresh confirmation if the approved set changes. Test the same mixed selection in both orders and verify the prompt, changed notes, and Undo. [Batch Editing case study](../case-studies/case-batch-editing.md#confirm-the-notes-eligible-for-replacement)

For a bulk edit with attachments, decide what Cancel and Undo do to the media file. If Cancel promises to discard the attachment, stage it until confirmation. Count imports per attachment and use the filename returned by the media API for every note that references it. Test canceling after attachment and undoing a confirmed edit. [Batch Editing attachment example](../case-studies/case-batch-editing.md#give-attachment-import-one-owner)

## Verify inline edits

Use a supported collection update for the note or card the user edited. Refresh the table and any open editor after the update succeeds. Verify persistence by fetching a fresh object by ID after the operation and reopening the view. Exercise Undo separately for each editable column that has its own update path. [Advanced Browser case study](../case-studies/case-advanced-browser.md#confirm-inline-edits-at-the-collection-boundary)

## Rehearse interrupted work

Run an operation while closing the dialog, closing the profile, or initiating a collection reload. Separate a pending computation from an approved write already committed. Show a stale preview as stale and let the user prepare a fresh one. Check what happens when an operation is requested twice.

When an editor saves through a webview callback, distinguish a failed read from a deliberate empty edit. Keep the field intact on a failed read and retain the draft for retry. Exercise both outcomes on a populated field. [Extended Editor for Field case study](../case-studies/case-extended-editor-for-field.md#keep-a-failed-read-distinct-from-an-empty-edit)

For an import that inserts new notes in batches, keep stable identities for the intended items and record the notes that committed. Reconcile the destination collection against that progress before replaying unfinished work. Test an error after the first commit and test retry after a stop between the commit and the progress update. [AnkiBrain case study](../case-studies/case-ankibrain.md#reconcile-a-partially-committed-add-before-retrying)

For the worked example, tag normalization is an on-demand, idempotent migration of selected notes. It keeps existing data outside the explicit rename rule, applies one undoable batch, and rejects an outdated plan before writing. Repeat the operation after a successful apply and expect an empty preview. Disable the add-on and confirm that the resulting tags are still ordinary Anki tags.

[Worked example](worked-example.md)
