# Storage and job state

> Match the storage mechanism to the data's owner, lifetime, and recovery needs.

## Start with the simplest durable representation

| Data | Default home |
| --- | --- |
| Settings and switches | Anki add-on configuration. Document defaults and scope. |
| Content that belongs to a card | Anki fields, tags, or collection media. |
| Regenerable assets | A bounded local cache with clear eviction rules. |
| A small independent document | A versioned file with validated, atomic replacement. |
| A queryable index, resumable queue, or records that must commit together | An add-on-owned SQLite database. |

An index used only to accelerate a small cache rarely needs a database. A durable download queue with cancellation, retry times, and jobs that resume after restart may justify one. Keep irreplaceable files separate from a cache so clearing space cannot remove user work.

Fill missing settings from defaults and validate persisted values before making them available to hooks or shortcuts. Apply the same validation before saving settings from a custom dialog. Test the first ordinary action after startup with an older settings fixture, before opening the settings dialog. [ImageResizer case study](../case-studies/case-image-resizer.md#validate-every-setting-before-publishing-it)

Anki merges add-on configuration at the top level. For nested palettes or mappings, define how a partial override inherits defaults and how an empty mapping is handled. Test an omitted subkey, an empty value, and a short list with the active theme or mode. [Button Colours case study](../case-studies/case-button-colours.md#preserve-theme-defaults-when-a-palette-is-incomplete)

Validate cross-field settings against the effective configuration. When a saved name points into a custom map, choose an available fallback or show a clear empty state if no entries are usable. Test an older saved name with a custom map that omits the shipped options. [Add Table case study](../case-studies/case-add-table.md#resolve-a-saved-style-against-the-active-style-map)

Use distinct representations for first use and an intentionally empty setting. Save an empty list, exercise each consumer, then reopen the profile and check that the list stays empty. [Symbols As You Type case study](../case-studies/case-symbols-as-you-type.md#preserve-a-deliberately-empty-symbol-list)

## Own the database lifecycle

Choose installation-wide or profile-specific scope up front. Open the database through the worker that owns it and close its connections on teardown or installation when applicable. Write and test transactional, versioned migrations. Provide a rebuild path for derived data and an export and restore path for data valuable to the user.

Use SQLite's backup API or a quiesced export. A live WAL database can have committed changes in the WAL sidecar. Copying just the main file is insufficient. WAL also assumes processes share a host, so leave a live WAL database off network-mounted storage.

## Reconcile a write that spans two stores

Treat the Anki write and the independent database write as separate commits. Persist a work item with enough information to check success. After restart, reread the target from Anki and determine whether to mark complete, retry, or ask about a conflicting edit. Anki's Undo and sync cover supported collection operations. Your sidecar needs its own reconciliation rule.

Before replacing a shared file, journal the original and the identity of the intended replacement. During recovery, compare the current file with both. Preserve newer edits and retain backups for unresolved conflicts. If the collection commit may already have succeeded, check references before removing or restoring media. [AnkiConnect case study](../case-studies/case-anki-connect.md#preserve-later-media-edits-during-recovery)

[Anki add-on configuration](https://docs.ankiweb.net/addons/addon-config) · [SQLite WAL](https://sqlite.org/wal.html) · [SQLite backup API](https://sqlite.org/backup.html) · [Recovery](recovery.md)
