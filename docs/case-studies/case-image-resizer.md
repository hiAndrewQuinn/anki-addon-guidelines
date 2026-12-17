# Case study of ImageResizer

> Follow images through editor paste, shortcuts, and saved settings.

ImageResizer scales incoming images in Anki's editor during paste, drag and drop, or an explicit shortcut. Its feature applies to incoming images. This source-only study compared two release packages against their respective source revisions and traced the editor path in Anki 23.10.1. Desktop and Qt behavior was assessed from source.

> **Sources**
>
> - [AnkiWeb listing](https://ankiweb.net/shared/info/1214357311)
> - [Feature and settings documentation](https://github.com/mankinence/ImageResizer/blob/7f0b9fe3ad518d187ca9c2bc3205c6e939785330/README.md#L8-L15)
> - [Anki 23.10.1 editor](https://github.com/ankitects/anki/blob/fac9e0ee1436ba5ac3366c72dd9394a6e692b1cf/qt/aqt/editor.py)

## Source and release evidence

| Item | Evidence |
| --- | --- |
| AnkiWeb package | `ImageResizer.ankiaddon`, ID `1214357311`, retrieved 2026-12-17 with Anki 23.10.1 selector `p=231001` |
| AnkiWeb metadata | Branch `0`, `minpt=0`, `maxpt=231000`, modification time `2023-12-03T01:58:59Z` |
| AnkiWeb SHA-256 | `8d0757eec92d2690196fcca43c8e3b39ff222e0b97ddddd523bcd1da0bb0e4cd` |
| AnkiWeb source match | Verified. The sole ZIP member, `__init__.py`, matches `2.1/__init__.py` at commit `7f0b9fe3ad518d187ca9c2bc3205c6e939785330` byte for byte. The ZIP contains no manifest or version file. |
| GitHub release | v1.1, published `2022-06-07T14:35:07Z`, retrieved 2026-12-17 as `image_resizer.ankiaddon` |
| GitHub SHA-256 | `a523c4f387d2197733f1046423a9a6e8f8db001d040535a8319294a9a3ef3150` |
| GitHub source match | Verified. All three file members match the corresponding files under `2.1/` at tag commit `949fd1267a1799fc10406ea7546b2a0bd559a684`. Directory entries were skipped. |

Anki 23.10.1 builds the request from its integer version and reads the branch and compatibility metadata from the redirected URL. AnkiWeb returned the package for this selector even though the positive maximum records `231000`. The response establishes what was served. The GitHub tag identifies an older package, and desktop compatibility remains untested. To reproduce the comparison, hash each downloaded ZIP and compare every regular member directly against the corresponding Git blob at its recorded revision.

The studied package defaults to automatic resizing, allows upscaling, sets both dimension fields to the string `400`, and scales to height while keeping the aspect ratio. It uses smooth scaling and binds Ctrl+Shift+F, with Alt disabled. The pinned README lists Ctrl+Shift+V, while the shipped defaults and settings UI use Ctrl+Shift+F. The package stores settings in `user_files/config.pickle` under the add-on directory. The source also has a fallback for older Anki versions that lack the MIME hook. The findings below use the hook available in 23.10.1.

> **Sources**
>
> - [AnkiWeb request](https://ankiweb.net/shared/download/1214357311?v=2.1&p=231001)
> - [Resolved AnkiWeb package](https://ankiweb.net/svc/shared/download-addon/1214357311?t=1701568739&minpt=0&maxpt=231000&bidx=0)
> - [GitHub v1.1 release](https://github.com/mankinence/ImageResizer/releases/tag/v1.1)
> - [Versioned download and metadata handling](https://github.com/ankitects/anki/blob/fac9e0ee1436ba5ac3366c72dd9394a6e692b1cf/qt/aqt/addons.py#L1038-L1082)
> - [Anki version encoding](https://github.com/ankitects/anki/blob/fac9e0ee1436ba5ac3366c72dd9394a6e692b1cf/pylib/anki/utils.py#L302-L318)
> - [Defaults and storage location](https://github.com/mankinence/ImageResizer/blob/7f0b9fe3ad518d187ca9c2bc3205c6e939785330/2.1/__init__.py#L61-L98)
> - [README shortcut](https://github.com/mankinence/ImageResizer/blob/7f0b9fe3ad518d187ca9c2bc3205c6e939785330/README.md#L38-L47)
> - [Settings shortcut label](https://github.com/mankinence/ImageResizer/blob/7f0b9fe3ad518d187ca9c2bc3205c6e939785330/2.1/__init__.py#L488-L493)

## Preserve editor paste formats you do not own

**Good example** · **Observed in source**

**Why it matters.** A resize filter should leave ordinary text paste and unrelated contributions alone. Mixed clipboard formats need an explicit policy so users know what will reach the field.

The hook returns its incoming MIME object when automatic mode is disabled or no image is recognized. Anki receives the filtered payload before choosing between HTML, images, URLs, and text. For an incoming bitmap, ImageResizer returns a fresh object containing only the scaled image. That deliberately gives the bitmap priority. If the incoming object also has HTML or text, those representations are dropped, including ones an earlier filter supplied. Anki then handles insertion and collection media through its usual editor path.

Define which mixed formats the feature owns. For an image-only mode, make the conversion explicit. If rich content should survive, handle the image within that representation or pass through ambiguous payloads. Anki checks HTML first on this path, so retaining HTML alongside a resized bitmap alone will still let HTML win.

> **Sources**
>
> - [Incoming MIME pass-through](https://github.com/mankinence/ImageResizer/blob/7f0b9fe3ad518d187ca9c2bc3205c6e939785330/2.1/__init__.py#L45-L53)
> - [Bitmap replacement](https://github.com/mankinence/ImageResizer/blob/7f0b9fe3ad518d187ca9c2bc3205c6e939785330/2.1/__init__.py#L279-L293)
> - [Anki paste format selection](https://github.com/ankitects/anki/blob/fac9e0ee1436ba5ac3366c72dd9394a6e692b1cf/qt/aqt/editor.py#L1484-L1518)
> - [Anki image import](https://github.com/ankitects/anki/blob/fac9e0ee1436ba5ac3366c72dd9394a6e692b1cf/qt/aqt/editor.py#L1567-L1573)

> **Hypothesis**
>
> A companion's caption may survive in only one registration order. In a disposable profile, use a synthetic clipboard bitmap and a stub filter that adds captioned HTML alongside it. Compare the field and stored media with each filter alone and with both registration orders. Also pass through text-only and disabled-mode fixtures.

## Keep one user action scoped to one paste

**Risk** · **Observed in source**

**Why it matters.** An editor-only shortcut can change what the user later pastes in another app. It can also repeat work during the current paste.

The manual shortcut transforms the MIME data, replaces the system clipboard, and calls the editor's normal paste command. On Anki's clipboard-based path with automatic resize enabled, that command reads the replacement image and invokes the resize filter again. Anki has a separate path for internal field HTML, so the second transform claim applies to the clipboard branch. Use an editor-scoped intent that lets the host's supported paste hook perform the transform once where that API can support the feature. Keep the system clipboard intact and keep the intent tied to the intended editor and paste.

> **Sources**
>
> - [Manual shortcut and clipboard write](https://github.com/mankinence/ImageResizer/blob/7f0b9fe3ad518d187ca9c2bc3205c6e939785330/2.1/__init__.py#L219-L248)
> - [Automatic filter](https://github.com/mankinence/ImageResizer/blob/7f0b9fe3ad518d187ca9c2bc3205c6e939785330/2.1/__init__.py#L45-L53)
> - [Anki paste entry point](https://github.com/ankitects/anki/blob/fac9e0ee1436ba5ac3366c72dd9394a6e692b1cf/qt/aqt/editor.py#L1032-L1033)
> - [Anki internal-field and clipboard paths](https://github.com/ankitects/anki/blob/fac9e0ee1436ba5ac3366c72dd9394a6e692b1cf/qt/aqt/editor.py#L1445-L1459)

> **Hypothesis**
>
> In a disposable profile, put a synthetic bitmap and text on the clipboard, then use the manual shortcut with automatic mode off and on. Count transform calls on the clipboard path and compare which MIME formats remain available after each paste. An editor-scoped implementation should insert the resized image with one transform and preserve the original clipboard formats.

## Verify the visible control and its shortcut separately

**Compatibility note** · **Observed in source**

**Why it matters.** A working shortcut alone gives users no visible way to discover the action. A changed shortcut can also appear in settings while an open editor still uses the old binding.

ImageResizer wraps `Editor.setupWeb` and calls `Editor.addButton`. In Anki 23.10.1 that call registers the bridge callback and widget shortcut, then returns markup. ImageResizer ignores the return value. The README documents a shortcut, and the reviewed call contributes no visible toolbar button. If a feature promises a visible action, append the returned markup through `editor_did_init_buttons` and use a namespaced command. The registered shortcut takes its key sequence from settings when the editor initializes. The settings dialog updates its own label, and the add-on has no step that rebinds shortcuts in existing editors.

> **Sources**
>
> - [Setup wrapper and action registration](https://github.com/mankinence/ImageResizer/blob/7f0b9fe3ad518d187ca9c2bc3205c6e939785330/2.1/__init__.py#L111-L119)
> - [Add-on button call](https://github.com/mankinence/ImageResizer/blob/7f0b9fe3ad518d187ca9c2bc3205c6e939785330/2.1/__init__.py#L244-L248)
> - [Shortcut configuration and label](https://github.com/mankinence/ImageResizer/blob/7f0b9fe3ad518d187ca9c2bc3205c6e939785330/2.1/__init__.py#L363-L374)
> - [Anki toolbar rendering](https://github.com/ankitects/anki/blob/fac9e0ee1436ba5ac3366c72dd9394a6e692b1cf/qt/aqt/editor.py#L193-L211)
> - [Anki shortcut registration and returned markup](https://github.com/ankitects/anki/blob/fac9e0ee1436ba5ac3366c72dd9394a6e692b1cf/qt/aqt/editor.py#L226-L277)

## Validate every setting before publishing it

**Defect** · **Observed in source**

**Why it matters.** A user can save a blank image dimension in the normal settings window and then lose the ability to paste an image through automatic resize.

The dialog uses plain text inputs and copies both values into the live settings on Save. The resize function parses both as integers before selecting the active axis, so an empty dimension raises `ValueError` on the next resize. The startup path also loads the saved dictionary unchanged. Missing-key backfill runs only when opening Settings. A saved dictionary with a missing required key can reach normal editor use before the backfill.

Normalize settings before registering consumers and validate again before accepting a save. Parse the fields the selected mode needs, enforce a positive and practical range, and keep the last valid settings if validation fails. Test the first resize after restart with an older-shaped settings fixture and test submitting a blank active dimension from the dialog.

> **Sources**
>
> - [Startup and direct settings load](https://github.com/mankinence/ImageResizer/blob/7f0b9fe3ad518d187ca9c2bc3205c6e939785330/2.1/__init__.py#L80-L98)
> - [Dimension parsing before mode selection](https://github.com/mankinence/ImageResizer/blob/7f0b9fe3ad518d187ca9c2bc3205c6e939785330/2.1/__init__.py#L142-L161)
> - [Save and settings-dialog backfill](https://github.com/mankinence/ImageResizer/blob/7f0b9fe3ad518d187ca9c2bc3205c6e939785330/2.1/__init__.py#L400-L435)
> - [Dimension input widgets](https://github.com/mankinence/ImageResizer/blob/7f0b9fe3ad518d187ca9c2bc3205c6e939785330/2.1/__init__.py#L505-L515)
