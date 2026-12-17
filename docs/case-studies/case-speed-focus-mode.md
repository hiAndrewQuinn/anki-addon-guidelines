# Case study: Speed Focus Mode

Speed Focus Mode adds an optional alert, answer reveal, and automatic rating or burying to the Anki reviewer. This study traces how those timers share the reviewer's audio player, card document, and settings UI with Anki itself. The findings come from source inspection. The add-on was not installed or run.

The AnkiWeb package defaults to showing the More Time button and stopping the timer when the learner types an answer. Its configurable shortcut defaults to `p`. The deck preset stores the alert, reveal, and action delays in seconds under `autoAlert`, `autoAnswer`, and `autoAgain` respectively. Each missing delay defaults to zero. The preset's action defaults to `again`, with `good` and `bury` as alternatives. The `autoSkip` switch defaults to false. Enabling it starts the action countdown on the question side and gives it precedence over automatic reveal.

> **Sources**
>
> - [Packaged configuration defaults](https://github.com/glutanimate/speed-focus-mode/blob/4431b1e2a48de53fa12eccf104357c9d5465ffab/src/speed_focus_mode/config.json)
> - [Timer selection by card side](https://github.com/glutanimate/speed-focus-mode/blob/4431b1e2a48de53fa12eccf104357c9d5465ffab/src/speed_focus_mode/reviewer.py#L88-L131)
> - [Action choices and classic preset defaults](https://github.com/glutanimate/speed-focus-mode/blob/4431b1e2a48de53fa12eccf104357c9d5465ffab/src/speed_focus_mode/options.py#L51-L55)

## Source and release evidence

On 2026-12-17, AnkiWeb served the same `Speed_Focus_Mode_auto-alert_auto-reveal_auto-answer.ankiaddon` bytes for selectors `p=55` and `p=65`. The resolved URL records branch 1, `minpt=55`, `maxpt=55`, and modification time 2022-12-16 11:24:34 UTC. Anki 2.1.55's compatibility check treats a negative maximum as an upper bound. These downloads establish what AnkiWeb returned for the requested versions. Desktop behavior on both versions remains untested.

The ZIP manifest and bundled `_version.py` identify the package as 1.0.0. Thirteen of its sixteen files match source commit `4431b1e2a48de53fa12eccf104357c9d5465ffab` byte for byte, including the license under its archive name. The archive adds a manifest, updates the version file from 1.0.0-beta.2 to 1.0.0, and adds release notes to the changelog. GitHub's separate 2.1 asset for v0.4.0-beta.1 has twelve files matching its own tag commit byte for byte, with the packaging manifest as the thirteenth file. The [study metadata](https://github.com/hiAndrewQuinn/anki-addon-guidelines/blob/main/case-studies/1046608507.json) records both hashes.

> **Sources**
>
> - [AnkiWeb listing](https://ankiweb.net/shared/info/1046608507)
> - [AnkiWeb download for 2.1.55](https://ankiweb.net/shared/download/1046608507?v=2.1&p=55)
> - [AnkiWeb download for 2.1.65](https://ankiweb.net/shared/download/1046608507?v=2.1&p=65)
> - [Anki 2.1.55 download and metadata handling](https://github.com/ankitects/anki/blob/01caec2a722c44dbd1992e6f7c1b049ea3a6aed1/qt/aqt/addons.py#L1024-L1072)
> - [Anki 2.1.55 compatibility bounds](https://github.com/ankitects/anki/blob/01caec2a722c44dbd1992e6f7c1b049ea3a6aed1/qt/aqt/addons.py#L133-L140)
> - [AnkiWeb source revision](https://github.com/glutanimate/speed-focus-mode/tree/4431b1e2a48de53fa12eccf104357c9d5465ffab)
> - [GitHub beta release](https://github.com/glutanimate/speed-focus-mode/releases/tag/v0.4.0-beta.1)

## A timer alert replaces queued card audio

**Compatibility defect** · **Observed in source**

**Why it matters.** When a question has several audio clips, a configured alert can drop the ones the learner has yet to hear.

The Anki 2.1.55 reviewer submits question audio to the shared player. When the alert fires, Speed Focus Mode clears that queue and plays its alert through the same player. Anki's interruption preference controls whether the active clip stops. The pending queue is cleared in either case. Anki's `play_file()` also replaces the queue, so removing the explicit clear call alone would still drop queued clips.

A visual alert can preserve card audio. For an optional audible alert, verify that the playback method preserves both the current clip and the queue, or play only when the shared player is idle. Check a question with two clips and a timer that expires during the first clip. Repeat with both values of Anki's interruption preference and verify that the second clip still plays. See [Reviewer and scheduler etiquette](../guides/reviewer.md).

> **Sources**
>
> - [Speed Focus Mode alert handler](https://github.com/glutanimate/speed-focus-mode/blob/4431b1e2a48de53fa12eccf104357c9d5465ffab/src/speed_focus_mode/reviewer.py#L220-L231)
> - [Anki 2.1.55 question playback](https://github.com/ankitects/anki/blob/01caec2a722c44dbd1992e6f7c1b049ea3a6aed1/qt/aqt/reviewer.py#L345-L359)
> - [Anki 2.1.55 queue replacement](https://github.com/ankitects/anki/blob/01caec2a722c44dbd1992e6f7c1b049ea3a6aed1/qt/aqt/sound.py#L146-L170)

## The typing listener belongs to the reviewer document

**Lifecycle defect** · **Observed in source**

**Why it matters.** A learner can pause the countdown by typing on one card and lose that protection on the next typed-answer card.

The reviewer script looks for the typed-answer input once, 500 ms after the script loads. It binds a listener to that input and removes the listener on the first keyup. Anki 2.1.55 renders later questions into the existing reviewer document. The add-on's question hook updates the timers without binding the input listener again. That leaves subsequent typed-answer inputs without the pause listener until the document is initialized again.

Bind on each card render and dispose of the previous binding, or let a listener on the stable reviewer container handle events from the current input. Test two consecutive typed-answer cards and a plain card followed by a typed-answer card in one review session. The first input on each typed-answer card should cancel that card's countdown. See [Reviewer and scheduler etiquette](../guides/reviewer.md).

> **Sources**
>
> - [One-time input lookup and self-removing listener](https://github.com/glutanimate/speed-focus-mode/blob/4431b1e2a48de53fa12eccf104357c9d5465ffab/src/speed_focus_mode/web/sfm-reviewer.js#L34-L46)
> - [Question hook and timer updates](https://github.com/glutanimate/speed-focus-mode/blob/4431b1e2a48de53fa12eccf104357c9d5465ffab/src/speed_focus_mode/reviewer.py#L283-L313)
> - [Anki 2.1.55 reviewer initialization and card rendering](https://github.com/ankitects/anki/blob/01caec2a722c44dbd1992e6f7c1b049ea3a6aed1/qt/aqt/reviewer.py#L311-L376)

## The new settings screen points to surviving legacy controls

**Good example** · **Observed in source**

**Why it matters.** Users who open the new deck options screen can find the legacy screen where their existing timer values are still editable.

Speed Focus Mode adds a notice to the replacement settings screen. It directs users to hold Shift while opening deck options, which Anki 2.1.55 checks when choosing the options screen for an ordinary deck. The classic form still reads and writes preset data. For example, it keeps the original `autoAgain` key as the delay even when the displayed action is Good or Bury.

When a host replaces a settings screen, document the route to the old controls in the new screen while that route is supported. Exercise an existing preset through the documented path and verify that its values survive saving and reopening. See [Updates](../guides/updates.md).

> **Sources**
>
> - [Speed Focus Mode's notice in the new deck options UI](https://github.com/glutanimate/speed-focus-mode/blob/4431b1e2a48de53fa12eccf104357c9d5465ffab/src/speed_focus_mode/web/deck_options.js#L34-L49)
> - [New deck options hook in Anki 2.1.55](https://github.com/ankitects/anki/blob/01caec2a722c44dbd1992e6f7c1b049ea3a6aed1/qt/aqt/deckoptions.py#L45-L60)
> - [Classic preset load and save](https://github.com/glutanimate/speed-focus-mode/blob/4431b1e2a48de53fa12eccf104357c9d5465ffab/src/speed_focus_mode/options.py#L114-L159)
> - [Anki 2.1.55 options screen selection](https://github.com/ankitects/anki/blob/01caec2a722c44dbd1992e6f7c1b049ea3a6aed1/qt/aqt/deckoptions.py#L102-L114)
