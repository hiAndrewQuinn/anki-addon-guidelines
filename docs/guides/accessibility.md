# Accessibility and localization

> Make add-on features navigable, readable, and understandable in the user's review environment.

## Walk through the task with a keyboard

Start from Anki's Browser or reviewer with the mouse out of reach. Open the command through its menu or focusable button, tab through the controls, and check where focus returns after a dialog closes. Use native Qt controls or semantic HTML controls, visible focus, and accessible names. Keep the standard rating and replay keys available and verify a focused add-on control can be activated by its standard keys.

When an embedded panel leaves focus with the host on open, keep its controls in the Tab order. Check that you can enter, operate, and close the panel with the keyboard and that focus returns to the host control. [AnkiWebView Inspector case study](../case-studies/case-ankiwebview-inspector.md#keep-panel-controls-reachable-by-keyboard)

If a dialog confirms discarding edits, share that policy across Cancel, title-bar close, and Escape. Check each path with unsaved edits and confirm that declining to discard leaves the draft available. [Extended Editor for Field case study](../case-studies/case-extended-editor-for-field.md#apply-the-same-discard-policy-to-mouse-and-keyboard)

Use a screen reader to check whether controls and errors make sense out of visual context. A button can use a short visible action label. A result can use a status announcement rather than moving focus away. Give an icon-only action a usable accessible name and avoid communicating state through color alone.

## Try hostile layouts

Test light and dark themes, large font sizes, a narrow window, and a long translated label. Let layout managers size text. Prefer Qt's palette and native focus styling. Test right-to-left layout and mixed-direction text such as a tag name in an Arabic label. Supply complete strings to your translator with placeholders for counts and values. Avoid assembling sentences from translated fragments.

The reviewer example ships English strings and uses a native HTML button and a Qt feedback path. The release exercise checks the button semantics and leaves manual screen-reader and translated builds as explicit checks before claiming broader accessibility coverage.

[Qt accessibility](https://doc.qt.io/qt-6/accessible.html) · [W3C button guidance](https://www.w3.org/WAI/ARIA/apg/patterns/button/) · [Reviewer worked example](pronunciation-example.md)
