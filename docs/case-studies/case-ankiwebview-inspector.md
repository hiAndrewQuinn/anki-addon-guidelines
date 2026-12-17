# Case study of AnkiWebView Inspector

> Follow an Inspect action from Anki's context menu to a dock or an embedded panel.

AnkiWebView Inspector embeds Qt DevTools for add-on and card developers. It adds an Inspect command to Anki's editor and selected webviews, then creates a main-window dock or a splitter in the host window. This study compares the distributed package with historical source and traces the relevant Anki 25.09.2 code paths. The add-on was inspected as source. Desktop operation remains untested.

> **Sources**
>
> - [AnkiWeb listing](https://ankiweb.net/shared/info/31746032)
> - [Pinned project README](https://github.com/hikaru-y/anki21-addon-ankiwebview-inspector/blob/eccc59cbfc23fc1b8fc3dfaa6b200030dd03fa02/README.md)
> - [Package entry point](https://github.com/hikaru-y/anki21-addon-ankiwebview-inspector/blob/eccc59cbfc23fc1b8fc3dfaa6b200030dd03fa02/src/__init__.py#L1-L3)

## Source and release evidence

| Item | Evidence |
| --- | --- |
| AnkiWeb package | `AnkiWebView_Inspector.ankiaddon`, ID `31746032`, retrieved 2026-12-17 with Anki 25.09.2 selector `p=250902` |
| Channel metadata | Branch `0`, `minpt=0`, `maxpt=0`, modification time `2023-06-27T19:26:40Z` |
| SHA-256 | `0bf673bf76df32fb14e4d634b7d3171b47a17e9cd12cf437ca27865446a85b90` |
| Manifest version | Absent |
| Source match | Verified against `eccc59cbfc23fc1b8fc3dfaa6b200030dd03fa02`. All 13 file members match byte for byte. The `icon/` directory entry was skipped. |
| GitHub releases | No Git tags or GitHub releases were available at retrieval. |

Anki encodes its desktop version in the download request and reads the branch and point-version fields from the response URL. The returned archive establishes what the channel served for this selector. The source at the later default-branch head differs in `inspector.py`. The findings use the package-matching revision.

The manifest names the add-on and package ID. The archive has no `config.json` or preferences dialog. Zoom starts at 100%, ranges from 50% to 150%, and changes in 10-point steps through the spin buttons. The main-window dock starts on the right, and an embedded splitter starts vertically. The position control switches between right and bottom placement.

> **Sources**
>
> - [AnkiWeb request](https://ankiweb.net/shared/download/31746032?v=2.1&p=250902)
> - [Resolved AnkiWeb package](https://ankiweb.net/svc/shared/download-addon/31746032?t=1687894000&minpt=0&maxpt=0&bidx=0)
> - [Anki download request and response parsing](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/qt/aqt/addons.py#L1106-L1157)
> - [Anki integer version encoding](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/pylib/anki/utils.py#L328-L346)
> - [Package manifest](https://github.com/hikaru-y/anki21-addon-ankiwebview-inspector/blob/eccc59cbfc23fc1b8fc3dfaa6b200030dd03fa02/manifest.json)
> - [Package builder](https://github.com/hikaru-y/anki21-addon-ankiwebview-inspector/blob/eccc59cbfc23fc1b8fc3dfaa6b200030dd03fa02/tools/build_ankiaddon.sh)
> - [Later source change](https://github.com/hikaru-y/anki21-addon-ankiwebview-inspector/commit/c7aa00be1206df315e0ca529a5938047a8d0bacd)
> - [Zoom and placement controls](https://github.com/hikaru-y/anki21-addon-ankiwebview-inspector/blob/eccc59cbfc23fc1b8fc3dfaa6b200030dd03fa02/src/inspector.py#L49-L95)
> - [Dock and splitter placement](https://github.com/hikaru-y/anki21-addon-ankiwebview-inspector/blob/eccc59cbfc23fc1b8fc3dfaa6b200030dd03fa02/src/inspector.py#L128-L140)
> - [Splitter orientation](https://github.com/hikaru-y/anki21-addon-ankiwebview-inspector/blob/eccc59cbfc23fc1b8fc3dfaa6b200030dd03fa02/src/widgets.py#L39-L56)

## Restore a borrowed widget's layout settings

**Defect** · **Observed in source**

**Why it matters.** Closing a temporary tool panel should give the editor its original share of the window. An editor returned with different layout settings can resize differently when other controls share the space.

Anki 25.09.2 places the editor webview in a vertical box layout with stretch factor `1`. Opening the inspector assigns the webview an expanding size policy and moves it into a splitter. On close the inspector reinserts it at position `0` using Qt's default stretch factor `0`. It also leaves the new size policy in place. The code restores the widget's place in the editor while changing how the surrounding layout allocates space.

Capture the original layout item, including its index, stretch, and alignment, along with the widget's size policy before moving it. Restore those properties on teardown. Check the original and restored values with a companion control in the same layout.

> **Sources**
>
> - [Anki editor layout and stretch factor](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/qt/aqt/editor.py#L160-L170)
> - [Inspector open path and size policy](https://github.com/hikaru-y/anki21-addon-ankiwebview-inspector/blob/eccc59cbfc23fc1b8fc3dfaa6b200030dd03fa02/src/context_menu.py#L27-L42)
> - [Editor target and insertion position](https://github.com/hikaru-y/anki21-addon-ankiwebview-inspector/blob/eccc59cbfc23fc1b8fc3dfaa6b200030dd03fa02/src/context_menu.py#L70-L78)
> - [Reparenting and close path](https://github.com/hikaru-y/anki21-addon-ankiwebview-inspector/blob/eccc59cbfc23fc1b8fc3dfaa6b200030dd03fa02/src/inspector.py#L152-L183)
> - [Qt insertWidget arguments](https://doc.qt.io/qt-6/qboxlayout.html#insertWidget)

> **Hypothesis**
>
> In a disposable profile, open a synthetic note in the editor and add a fixture control with positive stretch beside the host webview. Compare the layout metadata and webview height before opening the inspector and after closing it at the same window sizes. A complete restoration should preserve both the metadata and the editor's share of the available space.

## Keep panel controls reachable by keyboard

**Accessibility defect** · **Observed in source**

**Why it matters.** A user navigating by Tab cannot reach the inspector's zoom, move, or close controls through normal focus traversal.

The inspector creates native Qt controls in both panel variants. It sets `NoFocus` on the zoom spin box and on the two icon buttons. Qt's focus policy excludes these controls from normal keyboard traversal. Preserve focus with the host when opening a tool panel and let users Tab into and out of its controls. Give icon-only buttons accessible names and check keyboard activation and focus return in both panel placements.

> **Sources**
>
> - [Zoom, move, and close controls](https://github.com/hikaru-y/anki21-addon-ankiwebview-inspector/blob/eccc59cbfc23fc1b8fc3dfaa6b200030dd03fa02/src/inspector.py#L55-L95)
> - [Qt focus-policy contract](https://doc.qt.io/qt-6/qwidget.html#focusPolicy-prop)
> - [Qt accessible names](https://doc.qt.io/qt-6/qwidget.html#accessibleName-prop)

## Contribute through each host menu hook

**Good example** · **Observed in source**

**Why it matters.** A tool can appear in both the editor and a supported non-editor webview while preserving host commands and items that other add-ons have added.

The add-on registers separate callbacks for `editor_will_show_context_menu` and `webview_will_show_context_menu`. Each appends an Inspect action to the supplied menu when applicable. Anki 25.09.2 builds and dispatches these menus in separate methods. The generic callback checks a table of exact window classes, with target widgets and insertion positions tied to specific layouts. For a cross-view command, use the hook dispatched by each supported view and exercise that view's placement separately.

> **Sources**
>
> - [Inspector callbacks and registration](https://github.com/hikaru-y/anki21-addon-ankiwebview-inspector/blob/eccc59cbfc23fc1b8fc3dfaa6b200030dd03fa02/src/context_menu.py#L45-L83)
> - [Supported window classes and targets](https://github.com/hikaru-y/anki21-addon-ankiwebview-inspector/blob/eccc59cbfc23fc1b8fc3dfaa6b200030dd03fa02/src/window_info.py#L13-L41)
> - [Anki generic webview context menu](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/qt/aqt/webview.py#L472-L477)
> - [Anki editor context menu](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/qt/aqt/editor.py#L1702-L1717)
