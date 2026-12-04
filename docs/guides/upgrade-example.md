# Tag Normalizer upgrade worked example

> Install v2 over a customized v1, restart into the new code, and prove that v1 can still read the settings.

Use a disposable desktop profile. These teaching archives share the same package identity as the original Tag Normalizer example. Each installation replaces that package on disk. Keep other profiles out of the exercise and use a separate Anki data directory if you already depend on the example elsewhere.

## Customize v1

1. [Download Tag Normalizer v1](../downloads/tag_normalizer_v1.ankiaddon) and install it through **Tools → Add-ons → Install from file**. Restart Anki.
2. Open the add-on's **Config** and set `preview_limit` to `7`.
3. Choose **View Files** and edit `user_files/personal.txt`. Add a distinctive line.
4. Choose **Tools → Tag Normalizer v1: Check for updates**. This optional action fetches only small release metadata with a finite timeout. It offers to open this page. The current package remains usable if the check fails.

## Install v2

1. [Download Tag Normalizer v2](../downloads/tag_normalizer_v2.ankiaddon) and install it over v1. The Tools menu still shows v1 in the running process.
2. Restart Anki and open the add-on's configuration. The new `preview.limit` is `7`. The update also retains `preview_limit` at `7` for v1. Check that the line in `user_files/personal.txt` survived.
3. Edit `preview.limit` to `9` and save. The config callback mirrors the validated new limit into the legacy field. The first time v2 sees a v1 config, it populates the new shape from the legacy field.

The updater does not start during review, download an executable package, or rewrite live code. It reads a release number from a fixed endpoint. The app's installer and the user's restart activate the selected archive.

## Try the optional integration

Install the [Offline Pronunciation add-on](../downloads/guidelines_pronunciation.ankiaddon) and import its [fixture deck](../downloads/guidelines_pronunciation.apkg). In the Browser select the two pronunciation notes and choose **Edit → Tag Normalizer: Inspect pronunciation clips…**. Expect two matches. The commands pass field snapshots to a versioned lookup and report only a count. They schedule no playback and write no notes.

Disable the pronunciation provider and restart. The inspection command explains that the capability is unavailable. Tag Normalizer's own preview still works.

## Reinstall v1 and retire the feature

Reinstall the v1 archive and restart. The old code reads `preview_limit` as `9`, and the user-owned file remains unchanged. If you edit the legacy value under v1, the next v2 installation recognizes that change and uses it to update the structured value. Both releases use the same validated limits.

Before uninstalling, copy `user_files/personal.txt` someplace you control if you want to keep it. Remove the add-on and restart. Any tags applied by the example remain regular Anki tags. Anki's installer preserves `user_files` across upgrades; removal is a separate operation.

[Update design](updates.md) · [Configuration migration source](https://github.com/hiAndrewQuinn/anki-addon-guidelines/blob/main/example/upgrade/migration.py)
