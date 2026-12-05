# Case study of Image Occlusion Enhanced

> Follow a diagram from the editor to a reviewable card and back to an editable copy.

Image Occlusion Enhanced creates cards that hide parts of a diagram. This source-only study covers v1.4.0 with the default Image Occlusion Enhanced note type and unmodified field mapping. It traces closing the desktop editor, reviewing newly generated cards, and editing an existing mask without changing the occlusion mode. The host APIs were checked in Anki 2.1.50 and 26.09.5 source. Desktop behavior remains untested.

> **Sources**
>
> - [AnkiWeb listing](https://ankiweb.net/shared/info/1374772155)
> - [Pinned Image Occlusion Enhanced source](https://github.com/glutanimate/image-occlusion-enhanced/tree/8ee9cf4f4a646f6b97c05b41c554b2eaf137f96f)
> - [Default field mapping](https://github.com/glutanimate/image-occlusion-enhanced/blob/8ee9cf4f4a646f6b97c05b41c554b2eaf137f96f/src/image_occlusion_enhanced/config.py#L47-L92)
> - [Anki 2.1.50 source](https://github.com/ankitects/anki/tree/26d40c3a8ef066fd4bb3c023bddcc606f8cdfe51)
> - [Anki 26.09.5 source](https://github.com/ankitects/anki/tree/c2d0ab093763cc00321732deca7725adb645b832)

## Source and release evidence

| Item | Evidence |
| --- | --- |
| Source checkout | `8ee9cf4f4a646f6b97c05b41c554b2eaf137f96f`, the commit tagged v1.4.0 |
| AnkiWeb release | `Image_Occlusion_Enhanced.ankiaddon`, branch 1, retrieved 2026-12-04 |
| Channel metadata | `minpt=50`, `maxpt=50`, timestamp 2022-04-09T07:15:07Z |
| AnkiWeb SHA-256 | `9a225a788302d455f10973875e6e178fe1d1862f2501e20263844ae525d6878e` |
| GitHub v1.4.0 asset SHA-256 | `e523dee9f94ba5954439758b24a43c14815cce6e5ac960a29a7064ef424a9f11` |
| Source match | Verified package contents. All 258 files under the tagged package directory match both ZIPs byte for byte. The two documentation files match the tagged repository-root copies. |

Compare the uncompressed ZIP members with the tag's `src/image_occlusion_enhanced/` tree, root `CHANGELOG.md`, and root `LICENSE` (packaged as `LICENSE.txt`). The ZIPs have identical member names and contents apart from the generated manifest. The AnkiWeb manifest installs as `1374772155`, while the GitHub manifest installs as `image_occlusion_enhanced`. Each declares the other as a conflict. Both report v1.4.0 and the same manifest modification timestamp.

Requests with `p=50`, `p=231000`, and `p=260905` returned the same branch 1 ZIP. The request with `p=49` selected branch 0 and returned v1.3.0-alpha6, with SHA-256 `fb7013a1d87047bdba82b5c6202ff400d897b5cda152fe4a19d765249dc01499`. The branch 1 download result establishes which code was served. Feature compatibility is a separate desktop check.

> **Sources**
>
> - [AnkiWeb 2.1.50 request](https://ankiweb.net/shared/download/1374772155?v=2.1&p=50)
> - [AnkiWeb 23.10 request](https://ankiweb.net/shared/download/1374772155?v=2.1&p=231000)
> - [AnkiWeb 26.09.5 request](https://ankiweb.net/shared/download/1374772155?v=2.1&p=260905)
> - [Resolved branch 1 archive](https://ankiweb.net/svc/shared/download-addon/1374772155?t=1649488507&minpt=50&maxpt=50&bidx=1)
> - [Resolved branch 0 archive](https://ankiweb.net/svc/shared/download-addon/1374772155?t=1649488507&minpt=0&maxpt=-49&bidx=0)
> - [GitHub v1.4.0 release](https://github.com/glutanimate/image-occlusion-enhanced/releases/tag/v1.4.0)

## Disconnect a dialog from the hook it registered

**Lifecycle defect** · **Observed in source**

**Why it matters.** A closed window can stay on Anki's list of things to notify. Repeatedly opening and closing the editor can leave more callbacks behind for the next profile switch.

The editor registers its bound `onProfileUnload` callback with `profile_will_close` when the dialog is created. The shipped `closeEvent` appends it again on the same hook. The fallback removes its legacy hook. Both checked Anki versions append directly to the live list, so the modern close path adds another entry and leaves the original registered. The callback checks whether Qt has deleted the dialog. That check does not remove its registration.

Later upstream changes make the modern path remove the callback, route an accepted Escape dismissal through shared cleanup, and explicitly clean up the webview. The inspected v1.4.0 archive predates those changes. Pair registration with idempotent cleanup on every exit path. If cleanup is reached from within the same hook, arrange the removal after dispatch.

> **Hypothesis**
>
> With a synthetic diagram in a disposable profile, compare the number of registered callbacks before and after repeated opens and closes through the title bar and Escape. A corrected implementation should return to the baseline on each exit. Switch profiles with a dialog open and verify a companion callback still runs once.

> **Sources**
>
> - [Shipped dialog registration and close](https://github.com/glutanimate/image-occlusion-enhanced/blob/8ee9cf4f4a646f6b97c05b41c554b2eaf137f96f/src/image_occlusion_enhanced/editor.py#L125-L175)
> - [Anki 2.1.50 hook append and removal](https://github.com/ankitects/anki/blob/26d40c3a8ef066fd4bb3c023bddcc606f8cdfe51/pylib/tools/hookslib.py#L76-L89)
> - [Anki 26.09.5 hook append and dispatch](https://github.com/ankitects/anki/blob/c2d0ab093763cc00321732deca7725adb645b832/pylib/tools/hookslib.py#L83-L132)
> - [Upstream callback removal](https://github.com/glutanimate/image-occlusion-enhanced/commit/0a1cfffa70afcb28cf9098636c71a2d4c60b2c85)
> - [Upstream shared close cleanup](https://github.com/glutanimate/image-occlusion-enhanced/commit/cd7094fa073efe1e4682efeb13127c805b90d218)
> - [Upstream webview cleanup](https://github.com/glutanimate/image-occlusion-enhanced/commit/8a5f7cfc56cbe2dd06acfc53438fbaa40a87c5fc)
> - [Composability guide](../guides/composability.md)

## Preserve both review assets and the editable original

**Good example** · **Observed in source**

**Why it matters.** A card can still look right even when the file needed to change its masks is missing. Keeping both kinds of assets makes it possible to review the card now and edit the diagram later.

The generator imports the source image through Anki's media API and uses the returned filename. The note stores collection-media references for the source image, question and answer overlays, and original editable SVG. The default note type stores the front, back, and styles in Anki. Those templates render the image and overlays from fields and provide a button to toggle the answer mask. The editor separately reads the original SVG reference and the group ID when reopening the diagram.

Treat the editable original as durable user data even when the review template never reads it. Verify review and editing separately after a media-inclusive export and import.

> **Hypothesis**
>
> Export a synthetic diagram with media and import it into a fresh profile with the add-on disabled. Check both card sides and the answer's mask toggle. In a separate disposable copy with the add-on enabled, reopen the same diagram for editing and verify that the mask shapes and grouping survived import.

> **Sources**
>
> - [Source image import and returned filename](https://github.com/glutanimate/image-occlusion-enhanced/blob/8ee9cf4f4a646f6b97c05b41c554b2eaf137f96f/src/image_occlusion_enhanced/ngen.py#L106-L118)
> - [Media references in note fields](https://github.com/glutanimate/image-occlusion-enhanced/blob/8ee9cf4f4a646f6b97c05b41c554b2eaf137f96f/src/image_occlusion_enhanced/ngen.py#L472-L485)
> - [Front and back templates](https://github.com/glutanimate/image-occlusion-enhanced/blob/8ee9cf4f4a646f6b97c05b41c554b2eaf137f96f/src/image_occlusion_enhanced/template.py#L39-L147)
> - [Note type creation](https://github.com/glutanimate/image-occlusion-enhanced/blob/8ee9cf4f4a646f6b97c05b41c554b2eaf137f96f/src/image_occlusion_enhanced/template.py#L276-L293)
> - [Reopening the editable original](https://github.com/glutanimate/image-occlusion-enhanced/blob/8ee9cf4f4a646f6b97c05b41c554b2eaf137f96f/src/image_occlusion_enhanced/add.py#L134-L155)
> - [Portable cards guide](../guides/portable-cards.md)

## Keep the old mask available when saving an edit

**Recovery risk** · **Observed in source**

**Why it matters.** Moving a mask can replace the file an existing card already points to. Restoring the note alone may still leave the card showing the newer mask.

Editing a diagram with the same mode and mask IDs rewrites the original SVG and generated overlays at their existing filenames. The generator opens each destination for writing directly and then persists existing notes one at a time with `Note.flush()`. In Anki 2.1.50, the editor's checkpoint calls collection save. In 26.09.5 it is a no-op, and `Note.flush()` skips creating a native Undo entry in both versions. The checkpoint does not save copies of the old media bytes.

Stage replacement assets through Anki's media API under new names. After staging succeeds, update the note references together in a supported collection operation. Keep the prior files available for the promised Undo or recovery period. Check note values and referenced file contents when verifying recovery.

> **Hypothesis**
>
> With a synthetic diagram, move an existing mask and save without changing its ID or mode. Compare the original and generated SVG bytes before the edit, after saving, and after any available Undo. A refactored workflow should restore the original note references and the mask geometry they resolve to.

> **Sources**
>
> - [Existing diagram edit flow](https://github.com/glutanimate/image-occlusion-enhanced/blob/8ee9cf4f4a646f6b97c05b41c554b2eaf137f96f/src/image_occlusion_enhanced/ngen.py#L127-L179)
> - [Mask file writes and note persistence](https://github.com/glutanimate/image-occlusion-enhanced/blob/8ee9cf4f4a646f6b97c05b41c554b2eaf137f96f/src/image_occlusion_enhanced/ngen.py#L450-L505)
> - [Anki 2.1.50 checkpoint](https://github.com/ankitects/anki/blob/26d40c3a8ef066fd4bb3c023bddcc606f8cdfe51/qt/aqt/main.py#L1115-L1117)
> - [Anki 26.09.5 checkpoint](https://github.com/ankitects/anki/blob/c2d0ab093763cc00321732deca7725adb645b832/qt/aqt/main.py#L1291-L1293)
> - [Anki 2.1.50 note flush](https://github.com/ankitects/anki/blob/26d40c3a8ef066fd4bb3c023bddcc606f8cdfe51/pylib/anki/notes.py#L81-L88)
> - [Anki 26.09.5 note flush](https://github.com/ankitects/anki/blob/c2d0ab093763cc00321732deca7725adb645b832/pylib/anki/notes.py#L83-L89)
> - [Recovery guide](../guides/recovery.md)
