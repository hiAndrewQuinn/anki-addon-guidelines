# Add-on failure case studies

> Recreate failures on synthetic data and keep the regression visible.

## Two filters interfere

A reviewer filter returns the original rendered card, so a badge appended by another add-on vanishes. Reproduce with two filters and run them in both orders. The fix is to return the incoming HTML for unhandled cards and append to the incoming value on handled cards. The Tag Normalizer and Conflict Fixture exercise these cases with real answer HTML.

> **Sources**
>
> - [Tag Normalizer worked example](../guides/worked-example.md)

## A sound plays on the next card

A learner requests audio and advances before the worker completes. Reproduce by delivering the result after a new question, a replayed answer, or a profile close. Carry a render generation with the request and verify it again before using the result. The offline pronunciation example has a deterministic test for this event ordering.

> **Sources**
>
> - [Reviewer worked example](../guides/pronunciation-example.md)

## Old code reads new settings

Installing v2 over v1 preserves an override. The v2 schema moves the field. Reinstalling v1 now sees its default instead of the user's override. Reproduce by installing both directions through Anki's package manager. In the example, v2 writes a backward-readable value alongside its structured value. A migration needing destructive changes should offer a restore path.

> **Sources**
>
> - [Upgrade worked example](../guides/upgrade-example.md)

## A pending result renders into a deleted Browser

The user closes the Browser while a child preview is preparing. Qt can destroy the child without following the explicit Close button path. Retire the workflow when its C++ widget has been deleted, before any render. The failure lab holds the worker, observes the destruction, then releases the original result.

> **Sources**
>
> - [Failure-injection lab](../guides/failure-lab.md#keep-the-failure-that-found-a-bug)

## Use shared synthetic fixtures

Use the edge-case collection to compare expected results across versions and add-ons. Attach an expected outcome to every fixture so a passing import alone is never the acceptance test.

> **Sources**
>
> - [Edge-case collection](../guides/fixtures.md)
