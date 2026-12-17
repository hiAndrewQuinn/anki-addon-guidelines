# Composability and conflict testing

> Share Anki's hooks, screens, and collection with other add-ons.

Build around the possibility that another add-on is using the same hook, browser window, shortcut, or note. Keep the scope of each contribution visible in the code and exercise the combinations in a disposable profile.

## Preserve other contributions

Extend hook inputs in place only when that is the hook's contract. Filters should return the incoming value when they have nothing to add. For bridge filters, respect a result already marked as handled. Request an upstream hook for missing extension points. If a compatibility wrapper is needed, forward arguments and results and test both wrapper orders.

Use a namespaced action object name and check the target menu before registering it again. Keep shortcuts configurable and scoped to the window where they make sense. Scope web assets and bridge commands to the view they belong to. Keep registration idempotent and avoid mutating the hook list during dispatch.

Register process-wide hooks and compatibility wrappers once. Refresh profile-specific state when a profile opens, and have callbacks resolve that state when they run. In one Anki process, switch profiles and verify one callback per event, the active profile’s settings, and continued dispatch to a companion callback. [Symbols As You Type case study](../case-studies/case-symbols-as-you-type.md#register-process-wide-callbacks-once)

For a one-shot hook, use a flag so repeated calls have no effect, then deregister after dispatch. Scope the callback to its intended window. Use `finally` around a synchronous operation, or arrange cleanup outside dispatch and tie it to the owning window for asynchronous work. [AnkiConnect case study](../case-studies/case-anki-connect.md#remove-one-shot-hooks-after-dispatch)

When a dialog subscribes to a profile hook, save the subscription it actually registered and remove it through idempotent cleanup. Exercise title-bar close, accepted Escape dismissal, and profile closure. Compare the hook count before and after repeated opens and closes, and verify that later callbacks still run. [Image Occlusion Enhanced case study](../case-studies/case-image-occlusion-enhanced.md#disconnect-a-dialog-from-the-hook-it-registered)

When a Browser search callback supplies result IDs, check the search context for an earlier result and preserve it, including an empty list. Use the context field defined by the Anki version you support. Prefer a native search expression when the feature can use one so Anki can combine deck and tag filters and handle Cards and Notes modes and sorting. If you supply IDs yourself, test those combinations and use the ID type and order expected by the active mode. [Review Heatmap case study](../case-studies/case-review-heatmap.md#preserve-browser-search-ownership)

When you replace a module-level host function, restore it only if the module still holds your replacement, as another add-on may have wrapped it since. Because that restoration can be refused, give the replacement a disabled flag that it checks first and that passes through to the original, and set the flag before deleting any timers or Qt objects it uses. Test teardown with a companion wrapper installed after yours, then trigger the patched host path. [Tsunagi case study](../case-studies/case-tsunagi.md#make-a-patch-of-a-host-function-inert-after-teardown)

When a UI override rebuilds a menu, check which host hooks the original method calls. Preserve each relevant hook’s arguments and timing so another add-on can still contribute before the menu opens. If you expose a column registration API, give providers stable namespaced column keys and make collisions visible. Test the menu with a companion registered through the native hook. [Advanced Browser case study](../case-studies/case-advanced-browser.md#preserve-native-browser-menu-hooks)

When a command belongs in both editor and generic webview menus, check which hook each view dispatches. Append the action to the supplied menu and check that each applicable view retains its built-in and companion actions. If the command temporarily moves a host widget, capture and restore its layout position, stretch, alignment, and size policy. [AnkiWebView Inspector case study](../case-studies/case-ankiwebview-inspector.md)

For an editor command that defers a write, retain the note, field, and selection context and check it when the write runs. Test switching fields and notes while the write is pending. When a setting controls only the shortcut, keep the visible toolbar action available with the shortcut cleared. [Add Table case study](../case-studies/case-add-table.md#bind-deferred-insertion-to-the-original-edit)

For editor paste filters, return the incoming MIME object for inputs outside your policy. Decide how to handle mixed image, HTML, URL, and text formats before replacing a payload, and check which representation the host actually consumes. Test a mixed payload with a companion filter in both registration orders. For a shortcut that prepares an editor paste, keep the action scoped to that editor and count transformation calls with automatic processing enabled. [ImageResizer case study](../case-studies/case-image-resizer.md#preserve-editor-paste-formats-you-do-not-own)

For clipboard automation, let users control sending and monitoring independently. Name the triggers and explain when clipboard text changes an existing Browser query, requests focus, or enters search history. On the sending path, check the text after conversion and preserve the clipboard for blank results. In a disposable profile, start with an existing Browser query and a known clipboard value, then test each direction separately with the other direction paused. [AJT Autocopy case study](../case-studies/case-ajt-autocopy.md#distinguish-clipboard-reading-from-clipboard-writing)

[Anki hooks and filters](https://docs.ankiweb.net/addons/hooks-and-filters) · [Anki hook reference](https://docs.ankiweb.net/addons/hooks-reference)

## Treat edits as proposals

For Basic and Cloze notes, pass the destination deck ID to the supported collection API when targeting a deck. Rehearse adding to a different deck from the one active in the UI and check subsequent actions that read the active deck. [AnkiBrain case study](../case-studies/case-ankibrain.md#keep-the-destination-deck-separate-from-the-active-deck)

Capture the values the feature depends on during preview. At commit time, fetch fresh notes in a serialized collection operation and verify the relevant values again. If a note in the plan disappeared or its relevant tags changed, abort the batch before writing and give the user a way to refresh the preview. If the promise is to include every eligible note at commit time, also recheck the notes that yielded no proposed edit. The demo applies an explicit list of edits, so a newly eligible note stays untouched until the next preview. An unrelated field edit can survive a tag edit if you read the fresh note and change only the tags.

This is optimistic conflict detection at the operation boundary. It works with other add-ons that use Anki's collection operation queue. Code that bypasses the queue or writes directly to the database can violate those assumptions. Avoid making a cross-add-on atomicity promise the collection API cannot enforce.

[Anki's collection APIs](https://docs.ankiweb.net/addons/the-anki-module) · [Anki background operations](https://docs.ankiweb.net/addons/background-ops)

## Run tests with another add-on installed

| Test | Expected result |
| --- | --- |
| Register both filters in either order. | Each contribution survives and unrelated inputs pass through. |
| Open and reopen the Browser. | The two distinct commands appear once per window. |
| Preview a tag change, then change the tags of a note in the plan through the fixture add-on. | Applying the old plan is rejected before any of the selected notes are written. |
| Change an unrelated field after preview. | The field change survives application of the tag plan. |
| Close the owning dialog or profile with a result pending. | The late result cannot affect a new window or profile. |

Check these behaviors with the same packages users install. A local test that composes callback functions is useful and can cover permutations cheaply. A Browser smoke test can also catch wrong hook signatures, menu placement, and teardown behavior.

[Worked example and conflict fixture](worked-example.md)
