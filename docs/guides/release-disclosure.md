# Release disclosure for add-on users

> Tell users what the package changes, what leaves their device, and how to get back to a working setup.

[Download the Markdown template](../downloads/release-disclosure-template.md)

Write a short disclosure alongside the release notes. Base each claim on a behavior you exercised or an artifact you inspected. Give users the release version, package, and actual test matrix. Keep a separate line for behavior they may still need to verify in their own environment.

Record the tested archive’s SHA-256 and publish those same bytes. In a release from a scaffold, pin the reusable workflow and build dependencies. Verify that a test actually installs the package, starts the oldest claimed Anki release, and exercises a representative action. Use a separate result for the desktop test in your disclosure. [Anki Add-on Template case study](../case-studies/case-abdnh-anki-addon-template.md#test-the-archive-you-publish)

## Explain the effects people care about

| Ask | Include |
| --- | --- |
| What changes? | Which cards, notes, tags, scheduling values, media, or settings can change, and what action starts the change. |
| What leaves the device? | Each destination, the fields or files transmitted, whether the user initiates it, and how to disable it. |
| What persists? | What lives with the collection, what belongs to the add-on, what an upgrade preserves, and what the user should export before uninstall. |
| How can I recover? | What Undo covers, whether older code can read migrated settings, and how to restore a backup when needed. |
| What did you test? | Exact Anki and OS versions, the archive hash, tested fresh and upgrade paths, and distinct manual checks. |

## Worked disclosure for Tag Normalizer v2

The Browser command previews a local rename of `guidelines_demo::legacy` to `guidelines_demo::current` on selected notes. **Apply preview** saves one undoable batch. It leaves note fields and scheduling alone and refuses a proposed write if the relevant tags changed after preview.

The separate **Check for updates** command requests a release number from the project's GitHub Pages site. It sends no collection data. The optional pronunciation lookup reads selected field values locally and reports a count, with no transfer or note write.

The renamed tags remain with the collection after uninstall. The tested v1 → v2 upgrade kept customized settings and user files. Export those user files before uninstall if you want to keep them. To revert the release, reinstall v1 and restart. Undo an applied tag batch separately through Anki's Edit menu.

The [compatibility report](../downloads/compatibility-example-report.json) identifies the archive by SHA-256 and records the fresh installation and upgrade on Linux x86-64 with Anki 24.06.3 and 26.09.5. The [upgrade exercise](upgrade-example.md) gives the rollback procedure.

[Compatibility Kit](compatibility-kit.md) · [Security in a shared process](security.md)
