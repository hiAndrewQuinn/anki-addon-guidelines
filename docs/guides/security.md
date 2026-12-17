# Security in a shared process

> Protect collection data, credentials, and the desktop process at every boundary your add-on introduces.

Anki loads add-ons into its own desktop process. Treat the add-on package and its dependencies as executable code that can access what Anki can access. Separately, treat card HTML, note fields, imported files, webview messages, and remote replies as data. Give each boundary a narrow interface and test what happens when inputs are missing, malformed, or unexpectedly large.

## Trace the data

Review each path from input to effect. Write down who controls the input, what data crosses the boundary, and what the receiver is allowed to do.

| Input | Validate at the boundary | Allowed effect |
| --- | --- | --- |
| Note fields and media names | Check size and format. Treat card text as text unless you intentionally support markup. | Show a preview or request a specific media item. |
| Webview message | Verify the view context, command, argument types, size, and current workflow state. Preserve the previous handler's result for other messages. | Request a narrowly scoped action on the active view. |
| Import or remote reply | Check format, size, and semantic limits before planning changes. Resolve file destinations inside the intended directory. | Produce a reviewable proposal. |
| User confirmation | Check the profile, current request, selected notes, and relevant note values again before commit. | Apply precisely the approved changes. |

Render plain text with Qt's plain-text mode or DOM `textContent`. If a preview really needs rich text, define the markup you support and use an appropriate sanitizer. Checking the webview context identifies the receiving view. It does not establish that the user approved a write. Route write commands through Python-side state and confirmation.

[Anki webview hooks and assets](https://addon-docs.ankiweb.net/hooks-and-filters.html) · [Qt label text formats](https://doc.qt.io/qt-6/qlabel.html#textFormat-prop)

## Keep the network optional where it can be

For a network feature, disclose the recipient and show which fields or files will be sent before sending them. Require an explicit action to initiate the transfer. Give requests timeouts and bounded retries, and validate replies before they reach the collection. Keep useful local features available offline.

Store long-lived credentials in an OS credential store where practical. Exclude note bodies, access tokens, and raw service responses from diagnostics. Provide the operation name, add-on and Anki versions, stage, error category, and counts when those are sufficient to investigate a problem.

## Guard a local server

A local HTTP server inside Anki is reachable by any program on the computer and by every web page the user opens, including Anki's own webviews. Bind to loopback by default. Before checking keys or the CORS allowlist, require a single well-formed `Host` header that names `localhost`, a loopback address, or a name the user configured, so a rebinding domain that resolves to 127.0.0.1 is refused. Refuse unknown origins before the handler runs instead of only hiding the response. Treat the origin of Anki's media server as card content: shared-deck templates run JavaScript there. Test the refusals with a synthetic rebinding host and the media server origin, and confirm that no handler ran. [Tsunagi case study](../case-studies/case-tsunagi.md#check-the-host-header-and-ankis-own-page-origin)

## Review what you publish

Build the archive from a defined set of shipping files. Keep lockfiles and source available for bundled dependencies, document who built native artifacts, and test the exact archive users will receive. Check the archive for local settings, private test data, hidden files, and credentials. Prefer an explicit update channel and keep executable downloads out of startup and review hooks.

The worked add-on uses native Qt controls and needs no network. That removes two boundaries from the example. It still treats tag values as untrusted display text and rechecks the approved changes at the point of mutation.

[Anki add-on packaging](https://docs.ankiweb.net/addons/sharing) · [Worked example](worked-example.md)
