# Updating without interrupting study

> Use a complete package, an explicit update boundary, and a rehearsed path back.

## Choose a distribution channel

Prefer AnkiWeb's update mechanism when you publish there. Keep package identity stable, set compatibility for builds you have tested, and rehearse a previous-version install with real overrides. For a GitHub or private release, an off-thread, user-invoked check can show the latest version and open a release page. Have Anki install the complete `.ankiaddon` file. Avoid two update channels competing for the same installed package.

For AnkiWeb, request the add-on at the Anki versions around each support boundary. Record the SHA-256 and the compatibility metadata returned by the channel alongside the archive manifest. A single listing and filename can serve different packages. Install and restart with the selected archive to verify feature behavior. [Review Heatmap case study](../case-studies/case-review-heatmap.md#check-the-archive-served-by-each-channel)

Compare version-selected archives by hash even when AnkiWeb reports the same filename and modification time. Record the selector and resolved branch for each download so a user can identify which defaults and features they received. [Button Colours case study](../case-studies/case-button-colours.md#record-the-branch-as-well-as-the-timestamp)

Replay the download request each supported client actually sends, including its user agent and any version selector. Compare the returned archive’s own startup requirements with the channel’s declared range before testing installation. [AnkiConnect case study](../case-studies/case-anki-connect.md#check-the-download-path-older-clients-actually-use)

In a local package manifest, a positive `max_point_version` reports a tested-through version. Anki’s compatibility check enforces a hard ceiling when the value is negative. Check the generated manifest and the channel’s effective metadata when you intend to cap support. [Anki Add-on Template case study](../case-studies/case-abdnh-anki-addon-template.md#verify-the-manifest-ceiling)

If your updater stages executable code itself, authenticate the release against a trusted signing identity and verify the whole archive before staging. An unauthenticated checksum served by the same source cannot establish publisher identity. Make a failed check or an interrupted download leave the current release usable.

[Anki sharing](https://docs.ankiweb.net/addons/sharing) · [Anki update implementation](https://github.com/ankitects/anki/blob/main/qt/aqt/addons.py)

## Activate on restart

Installing changes the files on disk. Python, Qt, and background operations can still hold old callbacks and native objects. Let the next Anki process load the new package. If a Windows build keeps a native file locked, restart Anki in safe mode, install through the intended distribution path, then restart normally. Test native packages on each platform you advertise.

If you want live updates, limit them to data with a defined reload contract, such as a validated dictionary. Make each operation use a stable generation. Code releases and collections deserve a defined activation boundary.

[Python reload semantics](https://docs.python.org/3/library/importlib.html#importlib.reload)

## Rehearse forward and backward

Keep user-created files in `user_files` when they must survive a package replacement. Preserve config overrides and migrate schema versions explicitly. Reinstalling older code can leave it reading newer data, so test that path with an older release. Keep a backward-readable representation during a transition where feasible. Otherwise explain what needs restoring alongside the old package.

If a host upgrade replaces a settings screen while keeping the legacy editor available, show the supported route to that editor in the new screen. Start with a preset created before the upgrade and check that its values survive editing, saving, and reopening through that route. [Speed Focus Mode case study](../case-studies/case-speed-focus-mode.md#the-new-settings-screen-points-to-surviving-legacy-controls)

Scope a settings migration to keys whose meaning changed. Run it on a copy with saved shortcuts, layout or language choices, and an older migration marker. Verify the unrelated choices survive the first and subsequent starts. [Extended Editor for Field case study](../case-studies/case-extended-editor-for-field.md#preserve-user-preferences-during-a-settings-migration)

Use the same managed interpreter and child environment for the setup probe and normal engine launch. Remove host Python path and virtual environment settings from the child environment. Use a fixture with a host-only marker module and check that the probe and normal launch resolve the same engine packages. [AnkiBrain case study](../case-studies/case-ankibrain.md#verify-and-launch-the-engine-with-the-same-python-environment)

Pin the Python interpreter used to resolve dependencies and record the target wheel tags. Inspect wheel metadata and native files across the whole release archive, including optional accelerators. When one package serves multiple platforms, exercise its fallback on systems that cannot load an included extension. [Anki MCP Server case study](../case-studies/case-anki-mcp-server.md#check-the-archive-for-native-modules-across-every-dependency)

Keep release-managed defaults outside `user_files`. On a same-package update, Anki preserves an existing `user_files` entry even if the new archive carries a file at the same path. Build from a clean tree and inspect the ZIP member list for unintended state under that directory. [Anki Add-on Template case study](../case-studies/case-abdnh-anki-addon-template.md#check-which-user-files-ship)

Upgrade with a pending job, modified settings, an existing database or user file, and a release that introduces a default. Test a malformed metadata reply, restart activation, rollback, and uninstall after the upgrade. A first installation tests a different state from an upgrade.

[Anki add-on configuration](https://docs.ankiweb.net/addons/addon-config) · [Upgrade worked example](upgrade-example.md)
