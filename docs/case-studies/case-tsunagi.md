# Case study of Tsunagi

> Serve a local HTTP API for the collection from inside Anki, alongside other add-ons, browser pages, and card templates.

Tsunagi runs a FastAPI and Uvicorn server inside Anki Desktop. It implements the AnkiConnect actions as well as its own `/v1` API with per-app keys and roles, an event stream, and actions that other add-ons can offer. This study checks the published archive against its source and the official packages of its bundled libraries, then traces the request boundary, library loading, and host patches in Anki 26.11. The evidence comes from source and archive inspection.

## Source and release evidence

| Item | Evidence |
| --- | --- |
| AnkiWeb package | `_Tsunagi_-_Modern_AnkiConnect_alternative.ankiaddon`, ID `666370974`, retrieved 2026-12-17 with selector `p=261100` |
| AnkiWeb metadata | Branch `0`, `minpt=260800`, `maxpt=260904`, modification time `2026-12-05T22:04:44Z` |
| GitHub package | `tsunagi-0.7.10.ankiaddon`, tag `v0.7.10`, published `2026-12-05T22:03:54Z`, retrieved 2026-12-17 |
| SHA-256 (both channels) | `fb6c7ed0413bc62990f6966f6d7fdd4376db6d0f26fd22385981983dc9ae9c8a` |

The two channels serve the same bytes, and the hash matches the `.sha256` file attached to the release. The archive holds 600 files. Of the 121 first-party files, 120 match tag commit `7a1e89d982c49276173cf24d0defbb52cc3b071b` byte for byte, and `manifest.json` differs only by a generated `human_version` field. The 16 files under `tsunagi/_kiso/` match `src/kiso/` in the author's Kiso build tool at commit `1ca42761fabeaa14d75bb4603568d571d4d520ec`. A generated `VERSION` file makes 17. The other 462 files under `lib/shared/` match the official PyPI wheels of 17 pure-Python distributions byte for byte. They include FastAPI 0.125.0, Starlette 0.50.0, Pydantic 1.10.22, and Uvicorn 0.30.6. The wheels' `METADATA`, `WHEEL`, `RECORD`, and entry-point files were left out, and nothing else is unaccounted for. The archive contains no compiled extensions or bytecode. The repository commits two `.pyc` files for empty modules, and the release leaves them out.

The release workflow calls Kiso's reusable workflow at `@main`, so the build steps are those of the Kiso revision that was current on the release date. The newest Kiso commit predates the release. The shipped config binds to `127.0.0.1` and gives keyless local requests the `default` role, which matches AnkiConnect's access. Keyless remote requests get no access. Anki 26.11 builds the download request from its integer version and reads the branch, bounds, and modification time from the redirected URL.

> **Sources**
>
> - [AnkiWeb listing](https://ankiweb.net/shared/info/666370974)
> - [AnkiWeb request](https://ankiweb.net/shared/download/666370974?v=2.1&p=261100)
> - [Resolved branch 0 archive](https://ankiweb.net/svc/shared/download-addon/666370974?t=1796508284&minpt=260800&maxpt=260904&bidx=0)
> - [GitHub release](https://github.com/mcgrizzz/Tsunagi/releases/tag/v0.7.10)
> - [Tagged source tree](https://github.com/mcgrizzz/Tsunagi/tree/7a1e89d982c49276173cf24d0defbb52cc3b071b)
> - [Release workflow](https://github.com/mcgrizzz/Tsunagi/blob/7a1e89d982c49276173cf24d0defbb52cc3b071b/.github/workflows/release.yml)
> - [Kiso source revision](https://github.com/mcgrizzz/Kiso/tree/1ca42761fabeaa14d75bb4603568d571d4d520ec/src/kiso)
> - [Shipped settings](https://github.com/mcgrizzz/Tsunagi/blob/7a1e89d982c49276173cf24d0defbb52cc3b071b/config.json)
> - [Anki 26.11 download request and response metadata](https://github.com/ankitects/anki/blob/3bd448040c3dd432134fa2e0284dd9a703b0b726/qt/aqt/addons.py#L1112-L1150)

## Check the Host header and Anki's own page origin

**Good example** · **Observed in source**

**Why it matters.** A web page can try to reach a local API through a domain that resolves to 127.0.0.1, a technique called DNS rebinding. Card templates from a shared deck run JavaScript inside Anki. Rejecting both keeps the collection API available to the tools the user chose.

Before the CORS allowlist or the permission handshake, the middleware accepts exactly one well-formed `Host` header. It must name `localhost`, a loopback address, a name the user listed in `allowed_hosts`, or the configured bind address. Other values get a 403. When the server is bound to loopback, a raw IP host is accepted only if it is itself loopback. A domain is accepted only by name. Unknown origins are refused outright, so a cross-origin write fails before any handler runs instead of only having its response hidden from the page. The AnkiConnect endpoint and the permission request path accept any origin at this layer and check it in their handlers, as AnkiConnect does.

At server start, Tsunagi records the origin of Anki's media server, which serves the reviewer, editor, and add-on pages. While the `anki_page_scripts` gate is off, which is the shipped default, requests from that origin are refused, even when the allowlist contains `"*"` or relies on the `http://localhost` rule. Both handlers apply the same rule, so a card template can neither call the AnkiConnect endpoint nor ask for access. An explicit allowlist entry for the exact origin overrides the gate. A local server can copy this order of checks: validate `Host`, treat Anki's own webview origin as untrusted card content, and then apply the allowlist and keys. Test it with a synthetic rebinding host and a request with the media server origin, and confirm that both are refused before a handler runs.

> **Sources**
>
> - [Host validation](https://github.com/mcgrizzz/Tsunagi/blob/7a1e89d982c49276173cf24d0defbb52cc3b071b/tsunagi/http/middleware.py#L282-L325)
> - [CORS refusal and preflight](https://github.com/mcgrizzz/Tsunagi/blob/7a1e89d982c49276173cf24d0defbb52cc3b071b/tsunagi/http/middleware.py#L328-L397)
> - [Media server origin](https://github.com/mcgrizzz/Tsunagi/blob/7a1e89d982c49276173cf24d0defbb52cc3b071b/tsunagi/app.py#L511)
> - [Origin rules](https://github.com/mcgrizzz/Tsunagi/blob/7a1e89d982c49276173cf24d0defbb52cc3b071b/tsunagi/adapters/settings.py#L71-L74)
> - [Allowlist precedence](https://github.com/mcgrizzz/Tsunagi/blob/7a1e89d982c49276173cf24d0defbb52cc3b071b/tsunagi/adapters/settings.py#L190-L210)
> - [AnkiConnect endpoint check](https://github.com/mcgrizzz/Tsunagi/blob/7a1e89d982c49276173cf24d0defbb52cc3b071b/tsunagi/http/compat/ankiconnect.py#L98-L100)

## Shared vendored libraries reach every add-on

**Compatibility risk** · **Observed in source**

**Why it matters.** Tsunagi's bundled libraries become the default copy for every add-on and lazy Anki import loaded after it. Another add-on that expects a different version of one of these packages can get Tsunagi's version without any error at import time.

The root `__init__.py` calls Kiso's `add_to_path`, which inserts `lib/shared` at position 0 of `sys.path` for the whole Anki process. Python reuses a module that is already imported, so a copy imported earlier by another add-on stays in use. Tsunagi handles that direction well. It logs each clash with the owning file, checks again once all add-ons have loaded, and refuses to start when FastAPI, Starlette, Pydantic, or Uvicorn come from a different version. The refusal names the add-on responsible.

The opposite direction is not reported. A later `import pydantic` in another add-on that does not namespace its own copy gets Pydantic 1.10.22 from Tsunagi's folder. The bundle overlaps with Anki 26.11's own locked dependencies: `attrs` 24.3.0 against 26.1.0, `idna` 3.20 against 3.19, and `anyio` 4.15.1 against 4.14.2. Anki imports `jsonschema` lazily when it reads an add-on manifest or saves add-on config, and `jsonschema` depends on `attrs`. When a library such as FastAPI only works with absolute imports, a namespaced build is preferable. Otherwise, check both directions: report a clash after load, and compare the bundle with the host's own pinned versions for each supported Anki release.

> **Sources**
>
> - [Path setup and clash checks](https://github.com/mcgrizzz/Tsunagi/blob/7a1e89d982c49276173cf24d0defbb52cc3b071b/__init__.py#L11-L67)
> - [Kiso path insertion](https://github.com/mcgrizzz/Kiso/blob/1ca42761fabeaa14d75bb4603568d571d4d520ec/src/kiso/vendor.py#L20-L25)
> - [Kiso clash detection and refusal](https://github.com/mcgrizzz/Kiso/blob/1ca42761fabeaa14d75bb4603568d571d4d520ec/src/kiso/vendor.py#L67-L115)
> - [Anki lazy imports of jsonschema](https://github.com/ankitects/anki/blob/3bd448040c3dd432134fa2e0284dd9a703b0b726/qt/aqt/addons.py#L430-L432)
> - [Anki 26.11 dependency lock](https://github.com/ankitects/anki/blob/3bd448040c3dd432134fa2e0284dd9a703b0b726/uv.lock)

> **Hypothesis**
>
> If nothing imported `attrs` before Tsunagi loaded, Anki's first `jsonschema` import may resolve `attrs` from Tsunagi's folder. In a disposable Anki 26.11 profile with Tsunagi and a synthetic add-on, save the synthetic add-on's config, then log `attrs.__file__` and `attrs.__version__`. Repeat with Tsunagi disabled, and with a second synthetic add-on that imports its own Pydantic 2 copy without a namespace.

## Make a patch of a host function inert after teardown

**Teardown risk** · **Observed in source**

**Why it matters.** Tsunagi can be switched off and reloaded while Anki runs. If another add-on wraps the same Anki function afterward, the old replacement stays in that chain and can call into Qt objects that have already been deleted.

To avoid a redraw after each API write while Anki is minimized or in the background, Tsunagi replaces `aqt.main.current_window` with a function that returns `None` for the main window when nobody can see it. It also starts a timer that redraws once the window is visible again. Only `aqt.main`'s own callers see the replacement, such as `on_operation_did_execute`. The Browser imports its own reference. Teardown restores the original only if the module still holds Tsunagi's function, which correctly leaves a later wrapper in place.

In that case, the wrapper still calls Tsunagi's function, while teardown has already scheduled the timer for deletion. Tsunagi's function still reads the live setting and calls `owed.start()`. Once Qt has deleted the timer, PyQt raises `RuntimeError` inside Anki's operation handler. When restoration can be refused, add a disabled flag that the replacement checks first and passes through to the original. Then clean up the Qt objects. Test teardown with a companion wrapper installed after the patch, with the main window minimized, and run a collection operation.

> **Sources**
>
> - [Patch, timer, and conditional undo](https://github.com/mcgrizzz/Tsunagi/blob/7a1e89d982c49276173cf24d0defbb52cc3b071b/tsunagi/adapters/anki_fixes.py#L28-L86)
> - [Install and teardown](https://github.com/mcgrizzz/Tsunagi/blob/7a1e89d982c49276173cf24d0defbb52cc3b071b/tsunagi/feature.py#L40-L60)
> - [Anki main-window import](https://github.com/ankitects/anki/blob/3bd448040c3dd432134fa2e0284dd9a703b0b726/qt/aqt/main.py#L74)
> - [Anki operation redraw](https://github.com/ankitects/anki/blob/3bd448040c3dd432134fa2e0284dd9a703b0b726/qt/aqt/main.py#L852-L866)
> - [Anki current window](https://github.com/ankitects/anki/blob/3bd448040c3dd432134fa2e0284dd9a703b0b726/qt/aqt/utils.py#L1032-L1036)

> **Hypothesis**
>
> In a disposable profile, install a synthetic add-on that wraps `aqt.main.current_window` when Tsunagi's profile hook runs. Switch Tsunagi off from its settings, minimize the main window, and change a synthetic note through the collection operation queue. The expected failure is a `RuntimeError` about a deleted C/C++ object. With a disabled flag in place, the operation should finish and the deck list should redraw when the window is restored.

## Let other add-ons offer actions without importing you

**Good example** · **Observed in source**

**Why it matters.** Another add-on can expose its own features through Tsunagi's API without knowing Tsunagi's folder name or load order. Each action stays off until the user enables it and an app is granted it.

Providers register on a named legacy hook, `tsunagi.register`. Tsunagi runs that hook from profile open, after Anki's add-on manager has imported every add-on. Anki's `runHook` removes a callback that raises and stops the dispatch, so Tsunagi runs the hook again until a pass completes, which keeps one failing provider from hiding the others. Reads require `read:addons`. Any other action requires the user to enable it at its declared impact (`read`, `undoable`, or `destructive`). The app also needs a grant for that item or the whole `addon` area, which the built-in `default` role does not include. Relabeling an action's impact disables it until the user enables it again. A destructive action can request a backup first. This pattern suits optional integrations that cross add-on boundaries: use a string hook, retry when a callback fails, and gate each effect separately.

> **Sources**
>
> - [Provider contract](https://github.com/mcgrizzz/Tsunagi/blob/7a1e89d982c49276173cf24d0defbb52cc3b071b/tsunagi/adapters/addon_actions.py#L1-L22)
> - [Collection after load](https://github.com/mcgrizzz/Tsunagi/blob/7a1e89d982c49276173cf24d0defbb52cc3b071b/tsunagi/adapters/addon_actions.py#L210-L229)
> - [Per-item status](https://github.com/mcgrizzz/Tsunagi/blob/7a1e89d982c49276173cf24d0defbb52cc3b071b/tsunagi/adapters/addon_actions.py#L262-L269)
> - [Built-in roles](https://github.com/mcgrizzz/Tsunagi/blob/7a1e89d982c49276173cf24d0defbb52cc3b071b/tsunagi/shared/permissions.py#L46-L55)
> - [Anki legacy hook dispatch](https://github.com/ankitects/anki/blob/3bd448040c3dd432134fa2e0284dd9a703b0b726/pylib/anki/hooks.py#L30-L39)
> - [Provider documentation](https://github.com/mcgrizzz/Tsunagi/blob/7a1e89d982c49276173cf24d0defbb52cc3b071b/docs/addon_providers.md)

## Keep tested versions and AnkiWeb bounds in step

**Compatibility note** · **Observed in source**

**Why it matters.** A user on Anki 26.11 receives the same package as a 26.09 user, although the AnkiWeb branch still lists 26.09.4 as the newest tested version. The record of what was actually tested lives elsewhere.

The resolved AnkiWeb URL reports `maxpt=260904`. In Anki 26.11, a positive maximum records the newest tested version and does not block installation. Only a negative value sets an upper bound. Tsunagi's repository keeps a closed `Anki watch` issue for each release it has tested, including 26.11 on 2026-12-09 and 26.12b1. The repository's listing notes still show the 26.08.0 to 26.09.4 branch. When a scheduled check moves the tested range, update the AnkiWeb branch at the same time so users and reviewers can see it in Anki.

> **Sources**
>
> - [Anki compatibility check](https://github.com/ankitects/anki/blob/3bd448040c3dd432134fa2e0284dd9a703b0b726/qt/aqt/addons.py#L129-L136)
> - [AnkiWeb branch notes](https://github.com/mcgrizzz/Tsunagi/blob/7a1e89d982c49276173cf24d0defbb52cc3b071b/docs/ankiweb.md?plain=1#L34-L43)
> - [Anki 26.11 test record](https://github.com/mcgrizzz/Tsunagi/issues/69)
> - [Scheduled Anki checks](https://github.com/mcgrizzz/Tsunagi/blob/7a1e89d982c49276173cf24d0defbb52cc3b071b/.github/workflows/anki-watch.yml)
