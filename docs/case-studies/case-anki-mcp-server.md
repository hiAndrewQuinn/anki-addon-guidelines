# Case study of Anki MCP Server

> Follow bulk note creation, queued Qt callbacks, and packaged Python dependencies.

Anki MCP Server offers tools for working with an open Anki collection. This study follows the ordinary bulk note operation and the Qt queue that dispatches handlers. It also compares the AnkiWeb and GitHub release artifacts and checks the relevant host APIs in Anki 25.09.2. The add-on and its bundled dependencies were inspected as files.

> **Sources**
>
> - [AnkiWeb listing](https://ankiweb.net/shared/info/124672614)
> - [Pinned project README](https://github.com/ankimcp/anki-mcp-server-addon/blob/a25d6bf0a6b7c1e8fd31b3ebd7214730d8af6d85/README.md)
> - [Bulk add tool](https://github.com/ankimcp/anki-mcp-server-addon/blob/a25d6bf0a6b7c1e8fd31b3ebd7214730d8af6d85/anki_mcp_server/primitives/essential/tools/add_notes_tool.py)
> - [Main-thread request processor](https://github.com/ankimcp/anki-mcp-server-addon/blob/a25d6bf0a6b7c1e8fd31b3ebd7214730d8af6d85/anki_mcp_server/request_processor.py)

## Source and release evidence

| Item | Evidence |
| --- | --- |
| AnkiWeb archive | `_Anki_MCP_Server_ankimcpai__Connect_Claude_ChatGPT__AI_to_Anki.ankiaddon`, retrieved 2026-12-17 with Anki 25.09.2 selector `p=250902` |
| AnkiWeb metadata | Branch `0`, `minpt=250200`, `maxpt=250902`, modification time `2026-11-29T18:03:28Z` |
| GitHub archive | `anki_mcp_server.ankiaddon`, tag `v0.42.0`, published `2026-11-29T16:39:05Z`, retrieved 2026-12-17 |
| SHA-256 of both archives | `e687f1ea68e67ad7246ca6f19cced220b510b32baf3d3af4eab65f8431595bb1` |
| Manifest and version | Package `anki_mcp_server`, manifest modification time `2025-12-05T12:21:45Z`, Python entry point version `0.42.0` |
| Source match | Partial against `a25d6bf0a6b7c1e8fd31b3ebd7214730d8af6d85`. The two independent downloads are byte-identical. Of 983 file members, 169 match tracked files byte for byte and 814 are vendored dependency files absent from Git. The 162 directory entries were skipped. |

The archive manifest has no human-readable release version. The entry point identifies the code version, and the AnkiWeb response records the package served for the selector. The vendored dependencies were inspected without rebuilding the package. Desktop compatibility remains untested.

The shipped config enables the local HTTP listener on loopback port 3141. The disabled, opt-in and destructive tool lists are empty. The batch limit is 100 notes, the media download limit is 50 MB with a 20-second timeout, and the settings menu, toolbar indicator and sync tooltip are enabled. File logging is off.

> **Sources**
>
> - [AnkiWeb selector request](https://ankiweb.net/shared/download/124672614?v=2.1&p=250902)
> - [Resolved AnkiWeb archive](https://ankiweb.net/svc/shared/download-addon/124672614?t=1795975408&minpt=250200&maxpt=250902&bidx=0)
> - [GitHub release](https://github.com/ankimcp/anki-mcp-server-addon/releases/tag/v0.42.0)
> - [GitHub release archive](https://github.com/ankimcp/anki-mcp-server-addon/releases/download/v0.42.0/anki_mcp_server.ankiaddon)
> - [Anki download request and response metadata](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/qt/aqt/addons.py#L1106-L1157)
> - [Version declaration](https://github.com/ankimcp/anki-mcp-server-addon/blob/a25d6bf0a6b7c1e8fd31b3ebd7214730d8af6d85/anki_mcp_server/__init__.py#L16-L22)
> - [Package manifest](https://github.com/ankimcp/anki-mcp-server-addon/blob/a25d6bf0a6b7c1e8fd31b3ebd7214730d8af6d85/anki_mcp_server/manifest.json)
> - [Shipped settings](https://github.com/ankimcp/anki-mcp-server-addon/blob/a25d6bf0a6b7c1e8fd31b3ebd7214730d8af6d85/anki_mcp_server/config.json)
> - [Vendoring script](https://github.com/ankimcp/anki-mcp-server-addon/blob/a25d6bf0a6b7c1e8fd31b3ebd7214730d8af6d85/package.sh#L41-L88)

## Report validation and commit outcomes for every input

**Good example** · **Observed in source**

**Why it matters.** A user who submits a mix of valid notes and mistakes can see exactly which entries were created and which need correction.

The bulk tool validates each input and preserves its original index. It records validation failures and existing duplicates before sending the accepted subset to one `Collection.add_notes()` call. Anki dispatches the note-add hook for each accepted note, then the backend inserts the subset in a single transaction. Anki returns note IDs to the original Python note objects. The tool reports those IDs by input index and restores request order in its response.

The duplicate rule checks the existing collection before commit. It allows duplicates that appear only within the incoming request. Document the duplicate rule alongside the commit boundary, and test a batch with a valid entry, an invalid entry, a note already present, and repeated input within the same request.

> **Sources**
>
> - [Per-item validation and duplicate policy](https://github.com/ankimcp/anki-mcp-server-addon/blob/a25d6bf0a6b7c1e8fd31b3ebd7214730d8af6d85/anki_mcp_server/primitives/essential/tools/add_notes_tool.py#L108-L149)
> - [Native batch call and indexed response](https://github.com/ankimcp/anki-mcp-server-addon/blob/a25d6bf0a6b7c1e8fd31b3ebd7214730d8af6d85/anki_mcp_server/primitives/essential/tools/add_notes_tool.py#L151-L208)
> - [Host batch API and assigned note IDs](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/pylib/anki/collection.py#L537-L551)
> - [Backend batch transaction](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/rslib/src/notes/mod.rs#L94-L101)

## Keep the request drain from running inside itself

**Good example** · **Observed in source**

**Why it matters.** A UI-thread handler can start work that causes another queued callback to run before the first handler returns. A drain guard keeps a second request from interrupting the first handler's setup.

The processor schedules a drain on Anki's main thread. In Anki 25.09.2, starting a background task from that thread can immediately flush queued main-thread callbacks. Anki MCP Server marks the drain active while handling requests. A recursive call returns, then the outer loop resumes consuming the queue. A separate stopped flag makes a late callback return after teardown. The guard serializes handler dispatch. Background operations launched by those handlers have their own completion and collection ownership rules.

> **Sources**
>
> - [Anki queues main-thread callbacks and flushes before starting background work](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/qt/aqt/taskman.py#L39-L84)
> - [Anki runs the queued closures](https://github.com/ankitects/anki/blob/3890e12c9e48c028c3f12aa58cb64bd9f8895e30/qt/aqt/taskman.py#L140-L148)
> - [Processor stop and scheduler](https://github.com/ankimcp/anki-mcp-server-addon/blob/a25d6bf0a6b7c1e8fd31b3ebd7214730d8af6d85/anki_mcp_server/request_processor.py#L134-L177)
> - [Drain guard, loop, and cleanup](https://github.com/ankimcp/anki-mcp-server-addon/blob/a25d6bf0a6b7c1e8fd31b3ebd7214730d8af6d85/anki_mcp_server/request_processor.py#L202-L259)

> **Hypothesis**
>
> With a fake scheduler and inert handlers, invoke a pending drain from inside the first handler and record entry and exit order. Check that the second handler starts after the first returns and that a still-queued callback delivered after stop leaves the queue alone.

## Check the archive for native modules across every dependency

**Compatibility note** · **Observed in source**

**Why it matters.** A package intended for several platforms can carry an extension that only one platform can load. A check limited to a few familiar dependencies can miss it.

The build checks that pip itself runs on Python 3.13 and passes separate Python and platform options for wheel selection. It skips named wheel packages during extraction and checks a list of known native-module paths. The two delivered archives still contain `vendor/shared/websockets/speedups.cpython-313-darwin.so`. The file header identifies an arm64 Mach-O bundle, and the included `websockets-17.4.dist-info/WHEEL` records a macOS arm64 wheel tag. The bundled frame module catches `ImportError` on that acceleration path and uses a Python implementation. The artifact establishes the presence and platform of the extension. It provides no evidence of a startup failure.

Inspect all bundled wheel tags and archive members when shipping a shared package. Verify the supported-platform fallback for any optional acceleration that remains, and test the delivered package with the intended Anki interpreter.

> **Sources**
>
> - [Build-interpreter check and target wheel options](https://github.com/ankimcp/anki-mcp-server-addon/blob/a25d6bf0a6b7c1e8fd31b3ebd7214730d8af6d85/package.sh#L13-L49)
> - [Wheel extraction and native-file checks](https://github.com/ankimcp/anki-mcp-server-addon/blob/a25d6bf0a6b7c1e8fd31b3ebd7214730d8af6d85/package.sh#L53-L106)
> - [Release workflow reads the same Python pin](https://github.com/ankimcp/anki-mcp-server-addon/blob/a25d6bf0a6b7c1e8fd31b3ebd7214730d8af6d85/.github/workflows/release.yml#L124-L143)
> - [pip download compatibility options](https://pip.pypa.io/en/stable/cli/pip_download/#options)
> - [Released archive with wheel metadata and fallback code](https://github.com/ankimcp/anki-mcp-server-addon/releases/download/v0.42.0/anki_mcp_server.ankiaddon)
