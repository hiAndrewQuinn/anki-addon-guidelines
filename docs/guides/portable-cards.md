# Cards that outlive the add-on

> Keep study content usable on another device and after the add-on is gone.

## Separate preview assets from card content

An audio cache speeds up local preview. It can be evicted and rebuilt. An audio file referenced by a note is part of the learner's collection. To make that audio travel with the card, add it with Anki's media API, use the actual filename returned by that API, and store a standard sound reference in a designated field. Preview the note change and preserve existing media references.

Use a dedicated field only when the user has chosen the note type and understands the change. Support descriptive fallback content if your special rendering is absent. On a disposable profile, export with media, import into a second profile with the add-on disabled, and check the same cards there.

If an authoring tool generates review assets from editable source files, preserve both. Store references to the original and generated assets in the collection. After importing a media-inclusive export, check that the card still reviews with the add-on disabled. In a separate copy with the add-on enabled, reopen the source and verify it remains editable. [Image Occlusion Enhanced case study](../case-studies/case-image-occlusion-enhanced.md#preserve-both-review-assets-and-the-editable-original)

When converting selected text into stored HTML, define the delimiter grammar so literal rows survive. Test punctuation-only data alongside real separators, then review the saved card with the add-on disabled. [Add Table case study](../case-studies/case-add-table.md#keep-literal-data-rows-during-conversion)

For commands that change the case of rich text, transform the selected text nodes and preserve element attributes. Include a styled span and a link with a case-sensitive path in your round-trip fixture. Check the visible text and the stored class and link target separately. [Extended Editor for Field case study](../case-studies/case-extended-editor-for-field.md#change-text-case-while-preserving-markup)

## Make retirement ordinary

Inventory the data your add-on wrote. Preserve ordinary notes, tags, and media on uninstall. Offer export for add-on-owned data and explain which temporary files can be deleted. In a retirement release, describe how to disable or replace the feature, whether configuration remains readable by the preceding version, and how to recover the last supported release.

For an integration handoff, write down the supported interface and the user data each maintainer owns. Exercise uninstall after upgrade, including a card reviewed with both add-ons disabled.

[Anki media](https://docs.ankiweb.net/media.html) · [Anki exporting](https://docs.ankiweb.net/exporting.html) · [Storage and job state](storage.md) · [Reviewer worked example](pronunciation-example.md)
