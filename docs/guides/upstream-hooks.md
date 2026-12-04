# When to propose a hook upstream

> Turn a missing extension point into a small proposal that other Anki add-ons can use.

A private wrapper can be an interim compatibility measure. When you need the exact same interception on several releases or find that multiple add-ons are wrapping the same method, investigate whether a documented hook would let them compose.

## Check the extension points you already have

Look up hooks on the Anki versions you support and inspect the call sites. Check whether a callback receives the data you need, runs at the correct phase, and has the right return contract. A Browser menu action already has a natural extension point in `browser_menus_did_init`. If you need to observe a successful collection write, start by checking `operation_did_execute`. For a missing moment in the lifecycle, describe the information or timing these existing hooks cannot provide.

[Anki hooks and filters](https://docs.ankiweb.net/addons/hooks-and-filters) · [Hook reference](https://docs.ankiweb.net/addons/hooks-reference)

## Reproduce the gap with a synthetic case

Give maintainers the Anki version, a small fixture, a short sequence of actions, and the observable result. Identify the closest existing hook and where it fires. Explain what happens when two add-ons use the current workaround. A reproducible example is more persuasive than a request to expose an entire private object.

Propose the smallest stable event or filter. Name the lifecycle moment, the arguments, any return value, and what should happen when two subscribers run in either order. If a filter changes a value, specify the pass-through behavior. Include cases where the action is canceled or fails, so a subscriber cannot mistake an attempted operation for a completed one.

## Keep the contribution narrow

Use Anki's current contribution process and link the relevant issue. Hook definitions are generated from the source declarations under `qt/tools` or `pylib/tools`. Put GUI-specific events in the Qt layer when that is where the behavior lives. Preserve existing callback signatures, and follow Anki's replacement guidance when extending an existing hook. Test the default behavior and two composed subscribers.

While the hook is under review, keep any temporary wrapper in one compatibility module. Use the documented hook when it is available and test with another wrapper installed on the fallback release. Review and understand every line before submitting a patch, including any code suggested by an agent.

[Anki's contribution guide and hook conventions](https://dev-docs.ankiweb.net/en/latest/contributing.html#hooks) · [Conflict testing](composability.md)
