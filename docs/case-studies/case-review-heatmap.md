# Case study of Review Heatmap

> Follow a review dashboard across profile switches, Browser searches, and AnkiWeb release branches.

Review Heatmap adds review history, forecasts, and streaks to the Deck Browser and deck overview, with a legacy Stats integration.

This source-only study inspected the AnkiWeb archive as data and checked Anki 2.1.49 and 2.1.50 source for the historical APIs. Desktop behavior, Qt behavior, and performance timings remain unmeasured.

> **Sources**
>
> - [AnkiWeb listing](https://ankiweb.net/shared/info/1771074083)
> - [Pinned add-on source](https://github.com/glutanimate/review-heatmap/tree/b796468e99037726c4e46740e3c6dd3b6d80df34)
> - [Anki 2.1.49 source](https://github.com/ankitects/anki/tree/dc80804af6a2dfd6900fb61f30fbe63b9f767311)
> - [Anki 2.1.50 source](https://github.com/ankitects/anki/tree/26d40c3a8ef066fd4bb3c023bddcc606f8cdfe51)

## Source and release evidence

| Item | Evidence |
| --- | --- |
| Source checkout | `b796468e99037726c4e46740e3c6dd3b6d80df34` |
| GitHub release | v1.0.0, published 2022-05-18, tag commit `8ba4dedb313ac912ce97bf8e4ad3bf2b643e5dbe`. The release record has no attached installable asset and directs users to AnkiWeb. |
| AnkiWeb archive | `Review_Heatmap.ankiaddon`, manifest v1.0.1, package `1771074083`, retrieved 2026-12-04 with the Anki 2.1.50 selector. The response redirect gives branch 1, `minpt=49`, `maxpt=54`, and timestamp 2022-06-30T01:43:48Z. The archive itself declares `min_point_version=28`. |
| SHA-256 | `adedc16be7caa46761b7997acc919a5d9c3f9024004773d41004a3f7a5b1bd1b` |
| Source match | Partial. All 99 files tracked under `src/review_heatmap/` match their archive counterparts byte for byte. The ZIP contains 25 additional members, including the generated browser bundle, Qt5 and Qt6 forms, and the manifest. Build reproduction remains unverified. |

To repeat the archive check, request the AnkiWeb download for point version 50, record the redirect, and hash the returned bytes. Read the ZIP manifest and compare each tracked `src/review_heatmap/` file against the corresponding archive member with that prefix removed.

The archive’s Python version constant is `1.0.1`. Five files shared with the GitHub tag differ, including `activity.py`. The shipped browser bundle contains the deck-scope and custom history search terms discussed below.

> **Sources**
>
> - [AnkiWeb download request](https://ankiweb.net/shared/download/1771074083?v=2.1&p=50)
> - [Resolved archive](https://ankiweb.net/svc/shared/download-addon/1771074083?t=1656553428&minpt=49&maxpt=54&bidx=1)
> - [GitHub release](https://github.com/glutanimate/review-heatmap/releases/tag/v1.0.0)
> - [Tagged source](https://github.com/glutanimate/review-heatmap/tree/8ba4dedb313ac912ce97bf8e4ad3bf2b643e5dbe)
> - [Pinned version constant](https://github.com/glutanimate/review-heatmap/blob/b796468e99037726c4e46740e3c6dd3b6d80df34/src/review_heatmap/_version.py#L32-L36)

The source defaults select the lime theme and yearly overview and enable display on all three supported screens. History, start-date, and forecast limits are zero. Deleted-card exclusion is off, manual reschedule exclusion is on, and no decks are excluded.

The config manager stores the theme, mode, and report filters in collection configuration, and display and stats visibility in the desktop profile. Report queries read the collection’s cards and review log. Changing settings has a separate persistence path.

> **Sources**
>
> - [Defaults](https://github.com/glutanimate/review-heatmap/blob/b796468e99037726c4e46740e3c6dd3b6d80df34/src/review_heatmap/config.py#L75-L97)
> - [Config storage](https://github.com/glutanimate/review-heatmap/blob/b796468e99037726c4e46740e3c6dd3b6d80df34/src/review_heatmap/libaddon/config/storages/anki.py#L47-L73)
> - [Report queries](https://github.com/glutanimate/review-heatmap/blob/b796468e99037726c4e46740e3c6dd3b6d80df34/src/review_heatmap/activity.py#L417-L507)

## Bind the report to the open collection

**Lifecycle risk** · **Observed in source**

**Why it matters.** If you switch profiles, the heatmap needs to show the reviews from the profile you just opened. If you leave Anki open overnight, Today needs to advance even when you haven’t changed a card.

The Deck Browser and overview append HTML through Anki’s render hooks. The controller creates its renderer on the first render, and the reporter retains that collection and its database proxy. Anki 2.1.50 closes the old collection and creates a new one on the same main window when switching profiles. The renderer keeps the original reporter.

Its cache compares the live collection’s modification timestamp and render arguments, plus the selected deck for deck-scoped renders. Collection identity and scheduler day are absent from this check. Equal timestamps can therefore let the same view reuse old HTML after a switch, and a cache miss retains the reporter from the previous collection. The report itself computes today and forecast from time and scheduler inputs.

> **Sources**
>
> - [Render hooks](https://github.com/glutanimate/review-heatmap/blob/b796468e99037726c4e46740e3c6dd3b6d80df34/src/review_heatmap/views.py#L69-L115)
> - [Controller](https://github.com/glutanimate/review-heatmap/blob/b796468e99037726c4e46740e3c6dd3b6d80df34/src/review_heatmap/controller.py#L49-L82)
> - [Reporter](https://github.com/glutanimate/review-heatmap/blob/b796468e99037726c4e46740e3c6dd3b6d80df34/src/review_heatmap/activity.py#L113-L165)
> - [Report time inputs](https://github.com/glutanimate/review-heatmap/blob/b796468e99037726c4e46740e3c6dd3b6d80df34/src/review_heatmap/activity.py#L271-L311)
> - [Cache](https://github.com/glutanimate/review-heatmap/blob/b796468e99037726c4e46740e3c6dd3b6d80df34/src/review_heatmap/renderer.py#L138-L210)
> - [Anki collection load and close](https://github.com/ankitects/anki/blob/26d40c3a8ef066fd4bb3c023bddcc606f8cdfe51/qt/aqt/main.py#L573-L626)

Group large histories before passing them to a webview, as the daily review-log aggregation does here. Scope the reporter and render cache to the open collection, discard both when that collection closes or reopens, and include scheduler day in the cache inputs when it affects output. Measure warm and cold renders separately.

> **Sources**
>
> - [Daily aggregation](https://github.com/glutanimate/review-heatmap/blob/b796468e99037726c4e46740e3c6dd3b6d80df34/src/review_heatmap/activity.py#L459-L507)
> - [Performance guide](../guides/performance.md#cache-collection-derived-views)

> **Hypothesis**
>
> Switching profiles without restarting may show stale or incomplete activity, or interrupt rendering.
>
> Warm the heatmap in a disposable profile, switch to a second synthetic profile with a distinct history and deck scope, and check that each visit shows only the open profile’s activity. On a synthetic collection with stable data, repeat a render on either side of scheduler rollover and check that Today and the forecast advance.

## Preserve Browser search ownership

**Compatibility defect** · **Observed in source**

**Why it matters.** Clicking a square should show the cards behind that day’s count. A search that loses the deck or date constraint can give you a Browser list that doesn’t explain what you clicked.

Clicking a review-history day in a deck overview sends a deck-scoped Browser search containing both `deck:current` and the add-on’s `rid` term. The finder only matches a string consisting entirely of that term, so it leaves the combined query to Anki. The Anki 2.1.50 parser treats the unrecognized key as a field name.

For a standalone `rid` query, the finder writes card IDs to the shared search context, including when a previous callback has supplied IDs. Anki 2.1.49 and 2.1.50 run their native search only while `context.ids` is `None`. Supplying IDs bypasses native search, including its mode and sort handling.

> **Sources**
>
> - [Overview hook](https://github.com/glutanimate/review-heatmap/blob/b796468e99037726c4e46740e3c6dd3b6d80df34/src/review_heatmap/views.py#L109-L115)
> - [Render scope](https://github.com/glutanimate/review-heatmap/blob/b796468e99037726c4e46740e3c6dd3b6d80df34/src/review_heatmap/renderer.py#L222-L242)
> - [Default finder selection](https://github.com/glutanimate/review-heatmap/blob/b796468e99037726c4e46740e3c6dd3b6d80df34/src/review_heatmap/web_content.py#L45-L54)
> - [Click query](https://github.com/glutanimate/review-heatmap/blob/b796468e99037726c4e46740e3c6dd3b6d80df34/src/web/main.ts#L139-L181)
> - [Finder](https://github.com/glutanimate/review-heatmap/blob/b796468e99037726c4e46740e3c6dd3b6d80df34/src/review_heatmap/finder.py#L49-L98)
> - [Anki 2.1.50 parser](https://github.com/ankitects/anki/blob/26d40c3a8ef066fd4bb3c023bddcc606f8cdfe51/rslib/src/search/parser.rs#L309-L337)
> - [Anki 2.1.49 search](https://github.com/ankitects/anki/blob/dc80804af6a2dfd6900fb61f30fbe63b9f767311/qt/aqt/browser/table/model.py#L201-L220)
> - [Anki 2.1.50 search](https://github.com/ankitects/anki/blob/26d40c3a8ef066fd4bb3c023bddcc606f8cdfe51/qt/aqt/browser/table/model.py#L245-L264)

Use a native search expression if it can represent the intended review-history semantics on the supported builds. When an add-on supplies IDs itself, preserve a previous provider’s result, including an empty list, and honor the active table mode and sort. Treat the heatmap’s own query term as an implementation detail unless its author documents it as an integration contract.

> **Sources**
>
> - [Composability guide](../guides/composability.md#preserve-other-contributions)
> - [Anki search context](https://github.com/ankitects/anki/blob/26d40c3a8ef066fd4bb3c023bddcc606f8cdfe51/qt/aqt/browser/table/__init__.py#L19-L30)

> **Hypothesis**
>
> A populated history square may open a Browser result that differs from its deck and day.
>
> Give two synthetic decks reviews on the same day. Compare global and deck overview clicks in Cards and Notes modes with both sort directions. Repeat with a controlled companion returning an empty list, then a nonempty list, and verify that the first provider’s results survive.

## Check the archive served by each channel

**Compatibility note** · **Observed in source**

**Why it matters.** Two people can use the same AnkiWeb code and receive different versions. Knowing which file each person got makes a compatibility report much easier to reproduce.

The legacy desktop downloader requests a package with the running Anki point version and reads compatibility metadata from the redirected URL. It passes those values to the installer, where they override matching archive manifest fields.

The 2.1.49 and 2.1.50 selectors returned identical bytes. The 2.1.48 selector returned the same filename with manifest version v1.0.0-beta.1 and SHA-256 `b4834318dc9de020fae642782dd599d1145b24d1b1414d4e2559124a0b0d570e`. Its redirect gives branch 0 and `maxpt=-48`. In this Anki implementation, the negative maximum enforces a ceiling. The positive maximum on branch 1 is informational.

> **Sources**
>
> - [Anki download implementation](https://github.com/ankitects/anki/blob/26d40c3a8ef066fd4bb3c023bddcc606f8cdfe51/qt/aqt/addons.py#L997-L1045)
> - [Compatibility metadata](https://github.com/ankitects/anki/blob/26d40c3a8ef066fd4bb3c023bddcc606f8cdfe51/qt/aqt/addons.py#L181-L205)
> - [Installer merge](https://github.com/ankitects/anki/blob/26d40c3a8ef066fd4bb3c023bddcc606f8cdfe51/qt/aqt/addons.py#L396-L408)
> - [Downloaded metadata](https://github.com/ankitects/anki/blob/26d40c3a8ef066fd4bb3c023bddcc606f8cdfe51/qt/aqt/addons.py#L1088-L1102)
> - [2.1.48 download](https://ankiweb.net/shared/download/1771074083?v=2.1&p=48)
> - [2.1.49 download](https://ankiweb.net/shared/download/1771074083?v=2.1&p=49)
> - [2.1.50 download](https://ankiweb.net/shared/download/1771074083?v=2.1&p=50)
> - [Release guide](../guides/updates.md#choose-a-distribution-channel)

Record the Anki version used to request the archive, the channel’s compatibility metadata, and the checksum of the resulting bytes. A separate desktop check would install through that channel, restart, open options, and render the heatmap on each Qt runtime the release claims to support.

## Other source observations

**Good example** · **Observed in source**

**Why it matters.** You keep Anki’s original graph and get the extra heatmap alongside it. Once you dismiss the dialog, the add-on stops sending refreshes to that window.

The legacy Stats integration wraps the previous graph renderer and appends the heatmap. Its reset callback is added when the dialog initializes and removed on rejection.

> **Sources**
>
> - [Legacy Stats wrapper](https://github.com/glutanimate/review-heatmap/blob/b796468e99037726c4e46740e3c6dd3b6d80df34/src/review_heatmap/views.py#L124-L170)
> - [Hook and wrapper guidance](../guides/upstream-hooks.md)

## Check keyboard access to heatmap controls

**Accessibility risk** · **Observed in source**

**Why it matters.** If you navigate with a keyboard, you may be able to read the heatmap but still be unable to move between dates or open its settings.

The dashboard’s arrow, Today, and Options controls use clickable `div` elements. These controls need a keyboard-only check.

> **Hypothesis**
>
> Keyboard users may be unable to reach or activate these controls. Check Tab order, activation, and where focus returns after the options dialog.

> **Sources**
>
> - [Web controls](https://github.com/glutanimate/review-heatmap/blob/b796468e99037726c4e46740e3c6dd3b6d80df34/src/review_heatmap/web_content.py#L61-L88)
> - [Accessibility guide](../guides/accessibility.md)
