# Case study of abdnh’s Anki Add-on Template

> Check what a generated add-on inherits and what its release process actually verifies.

This source-only study covers a Copier scaffold and its historical GitHub example archive. The current scaffold generates an add-on with a Tools submenu, a Help dialog backed by a SvelteKit server, and an Upload logs action. The illustrated support-links service returns project URLs. The reviewed entry points do not edit the collection or register reviewer callbacks. Desktop behavior, accessibility, and network transfers remain unmeasured.

## Source and release evidence

| Item | Evidence |
| --- | --- |
| Scaffold source | `8e5f02d47452c2656578cdfbc9233960243f405b`, from the default branch. The rendered project tree starts under `template/` and its Anki package under `template/src/`. |
| Default answers | Display name `Add-on Template`, derived package `add_on_template`, placeholder AnkiWeb ID `1`, minimum `260500` (26.05), maximum omitted, Sentry and author support links off. The generated default config is empty. The Python toolchain file specifies 3.13.18. |
| GitHub example | `addon_name_ankiweb.ankiaddon`, released as 0.0.3 on 2026-01-23, retrieved 2026-12-05. The tag resolves to `a42170896ab33efbc4d9457bb0aece126979ea6e`. |
| SHA-256 | `033e9f129e384c54648f6a61dc9531df5492b3246a68190552ea5040f05a1d8e` |
| Example archive metadata | Internal version 0.0.3, display name `Add-on Name`, package `1`, conflict `addon_name`, minimum `50` (2.1.50), no maximum. The package ID comes from the example metadata. No corresponding AnkiWeb listing was identified. |
| Source match | Partial against the release tag. The GitHub archive contains 427 file members, of which 19 match files under the tag’s `src/` byte for byte. |

To reproduce the comparison, take the file members from the archive and compare each overlapping name to `git show 0.0.3:src/<member>`. The archive replaces the tracked `.version` value `dev` with `0.0.3` and omits the tracked `py.typed`. The remaining 407 archive-only files include generated forms, protocol bindings, web assets, vendored code, copied documents, and the manifest. The tagged project predates the current Copier layout and includes the old deck browser and Hello examples. The archive comparison therefore establishes evidence about the tag. Current scaffold findings use the default-branch source, the Anki 26.05 host source, and independent snapshots of the referenced build helper and reusable workflows. No scaffold generation, add-on execution, or desktop installation was performed.

> **Sources**
>
> - [Pinned scaffold tree](https://github.com/abdnh/anki-addon-template/tree/8e5f02d47452c2656578cdfbc9233960243f405b)
> - [Copier questions and defaults](https://github.com/abdnh/anki-addon-template/blob/8e5f02d47452c2656578cdfbc9233960243f405b/copier.yml#L8-L66)
> - [Configuration template](https://github.com/abdnh/anki-addon-template/blob/8e5f02d47452c2656578cdfbc9233960243f405b/template/src/config.json.jinja#L1-L5)
> - [Generated project’s Python toolchain](https://github.com/abdnh/anki-addon-template/blob/8e5f02d47452c2656578cdfbc9233960243f405b/template/.python-version#L1)
> - [Support-links service](https://github.com/abdnh/anki-addon-template/blob/8e5f02d47452c2656578cdfbc9233960243f405b/template/src/backend/services.py#L7-L13)
> - [GitHub release and asset](https://github.com/abdnh/anki-addon-template/releases/tag/0.0.3)
> - [Tagged project metadata](https://github.com/abdnh/anki-addon-template/blob/a42170896ab33efbc4d9457bb0aece126979ea6e/addon.json)

## Close only the log handlers you own

**Composability defect** · **Observed in source**

**Why it matters.** Quitting Anki can close another add-on’s log handler early, while Anki still has shutdown work to do.

On import, the scaffold calls its error setup even with the default Sentry choice. The setup wraps Anki’s `cleanupAndExit` with a callback that unregisters Python’s usual exit callback and immediately invokes `logging.shutdown()`. Python flushes and closes handlers from its process-wide registry. In Anki 26.05, this happens before the original method unloads its error handler, shuts down the media server, and waits for backup completion. The template gives a concrete reason for early cleanup of a Qt-backed handler. The 0.0.3 example archive contains the same shutdown wrapper. Detaching and closing only the handlers owned by the add-on addresses their lifetime while preserving Python’s normal cleanup for the rest of the process.

> **Sources**
>
> - [Package import](https://github.com/abdnh/anki-addon-template/blob/8e5f02d47452c2656578cdfbc9233960243f405b/template/src/__init__.py#L1-L6)
> - [Startup and error setup call](https://github.com/abdnh/anki-addon-template/blob/8e5f02d47452c2656578cdfbc9233960243f405b/template/src/main.py#L25-L28)
> - [Shutdown wrapper](https://github.com/abdnh/anki-addon-template/blob/8e5f02d47452c2656578cdfbc9233960243f405b/template/src/errors.py#L32-L41)
> - [Anki’s before-wrapper order](https://github.com/ankitects/anki/blob/e64c6b1aee3e8d668fb8bbe084beada8e070d985/pylib/anki/hooks.py#L77-L93)
> - [Anki 26.05 exit sequence](https://github.com/ankitects/anki/blob/e64c6b1aee3e8d668fb8bbe084beada8e070d985/qt/aqt/main.py#L589-L610)
> - [CPython 3.13 logging shutdown and exit callback](https://github.com/python/cpython/blob/6cb20a219a860eaf687b2d968b41c480c7461909/Lib/logging/__init__.py#L2237-L2273)

> **Hypothesis**
>
> A companion’s handler may miss diagnostics emitted after its premature close. In a disposable profile, compare normal quit with an independent inert handler, first by itself and then with the generated add-on in both load orders. Record close ordering and whether messages emitted during host shutdown reach the companion.

## Verify the manifest ceiling

**Compatibility note** · **Observed in source**

**Why it matters.** An author can enter a maximum expecting Anki to disable the add-on on newer versions. A positive value leaves it eligible to load.

Copier asks for a maximum supported Anki version and passes a nonzero response through to build metadata. The inspected builder copies it to the manifest. For a manually installed package using that manifest, Anki 26.05 applies a hard upper limit only to a negative maximum. A positive value describes the tested-through version. The default `0` omits the field. Decide whether the value is meant to document testing or restrict loading, then check the manifest and the actual channel metadata around the boundary.

> **Sources**
>
> - [Support-range questions](https://github.com/abdnh/anki-addon-template/blob/8e5f02d47452c2656578cdfbc9233960243f405b/copier.yml#L48-L56)
> - [Generated build metadata](https://github.com/abdnh/anki-addon-template/blob/8e5f02d47452c2656578cdfbc9233960243f405b/template/addon.json.jinja#L1-L7)
> - [Manifest generation](https://github.com/abdnh/ankiscripts/blob/bf8827575be2443e6d84c050c420076f88d41081/src/ankiscripts/build.py#L188-L220)
> - [Anki 26.05 compatibility predicate](https://github.com/ankitects/anki/blob/e64c6b1aee3e8d668fb8bbe084beada8e070d985/qt/aqt/addons.py#L129-L136)
> - [Anki 26.05 manifest schema](https://github.com/ankitects/anki/blob/e64c6b1aee3e8d668fb8bbe084beada8e070d985/qt/aqt/addons.py#L175-L196)

## Test the archive you publish

**Compatibility note** · **Observed in source**

**Why it matters.** A green build can coexist with an archive that fails to load on the oldest Anki version advertised to users.

Generated CI and tag releases call reusable workflows through the moving `main` branch. In the inspected workflow revision, CI builds an AnkiWeb package and separately runs the Python suite in version-matrix jobs. The scaffold’s only Python test asserts `True`, and the entry point skips initialization when pytest is loaded. The release workflow builds its own archive from the tag and uploads it to GitHub. Together these steps establish how the starter builds and runs tests. To establish desktop compatibility, pin the workflow, install the packaged build in a disposable profile at the claimed floor, restart Anki, and exercise an action such as opening Help. Publish the exact checked archive and record its hash. Check the manifest package ID for each distribution channel, especially before moving users between the named local package and the numeric AnkiWeb package.

> **Sources**
>
> - [Generated CI workflow](https://github.com/abdnh/anki-addon-template/blob/8e5f02d47452c2656578cdfbc9233960243f405b/template/.github/workflows/ci.yml#L9-L13)
> - [Generated release workflow](https://github.com/abdnh/anki-addon-template/blob/8e5f02d47452c2656578cdfbc9233960243f405b/template/.github/workflows/create-release.yml#L3-L16)
> - [Placeholder Python test](https://github.com/abdnh/anki-addon-template/blob/8e5f02d47452c2656578cdfbc9233960243f405b/template/tests/test_example.py#L1-L2)
> - [Pytest startup guard](https://github.com/abdnh/anki-addon-template/blob/8e5f02d47452c2656578cdfbc9233960243f405b/template/src/__init__.py#L1-L6)
> - [Inspected reusable CI](https://github.com/abdnh/anki-addon-actions/blob/e9a485620a89615abf2586d4a3d6532acd1d51cc/.github/workflows/ci.yml#L55-L107)
> - [Inspected reusable release build and upload](https://github.com/abdnh/anki-addon-actions/blob/e9a485620a89615abf2586d4a3d6532acd1d51cc/.github/workflows/create-release.yml#L28-L47)
> - [Package identity for each build target](https://github.com/abdnh/ankiscripts/blob/bf8827575be2443e6d84c050c420076f88d41081/src/ankiscripts/build.py#L188-L208)

## Check which user files ship

**Compatibility note** · **Observed in source**

**Why it matters.** A release can carry files the author expected the build to omit. A user’s existing copy can also take precedence over a new file at the same path.

The scaffold reserves `user_files` for update-preserved data. Both build recipes pass an exclusion for that tree. The 0.0.3 example archive still includes `user_files/README.txt`, which matches the tag. Anki 26.05 backs up and restores `user_files` during replacement of the same installed package and skips any incoming member at an existing path under that directory. Keep release-managed defaults elsewhere. Inspect the built ZIP against an explicit list of permitted seed files, and test a same-package update with a synthetic user file.

> **Sources**
>
> - [Current scaffold’s storage contract](https://github.com/abdnh/anki-addon-template/blob/8e5f02d47452c2656578cdfbc9233960243f405b/template/src/user_files/README.txt#L1)
> - [Current packaging recipes](https://github.com/abdnh/anki-addon-template/blob/8e5f02d47452c2656578cdfbc9233960243f405b/template/justfile#L7-L13)
> - [Release tag’s packaging recipes](https://github.com/abdnh/anki-addon-template/blob/a42170896ab33efbc4d9457bb0aece126979ea6e/justfile#L7-L13)
> - [GitHub example archive](https://github.com/abdnh/anki-addon-template/releases/download/0.0.3/addon_name_ankiweb.ankiaddon)
> - [Anki 26.05 same-package replacement](https://github.com/ankitects/anki/blob/e64c6b1aee3e8d668fb8bbe084beada8e070d985/qt/aqt/addons.py#L494-L521)
