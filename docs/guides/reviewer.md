# Reviewer and scheduler etiquette

> Keep the learner in control of the current card, its audio, and its scheduling.

Review is a latency-sensitive workflow. Observe through hooks, keep the callback short, and put optional controls in the relevant card context. Use the existing reviewer keys and audio preferences. A user who ignores your feature should be able to review in the same way as before.

## Observe, augment, and ask before changing scheduling

| Intent | Pattern |
| --- | --- |
| Observe a review | Subscribe to an event at the phase you need. Keep I/O out of that hook. |
| Add a hint or pronunciation | Scope it to the relevant card and side. Give it a visible control and keep rating keys free. |
| Modify an answer or due date | Name the scheduling consequence, make it an explicit action, and use Anki's scheduler APIs. Check the effect on review history and Undo. |

Test an interface-only feature by comparing scheduling data and review history immediately before and after invoking the feature on the same card. A normal answer or a change to the review queue needs a separate test.

For a temporary queue action such as Skip, track the cards the action changed and restore only those still in the expected queue state. Test with unrelated manually buried and scheduler-buried cards in the same deck and a different deck. Verify that their queues stay the same. [Advanced Review Bottom Bar case study](../case-studies/case-advanced-review-bottom-bar.md#restore-only-cards-the-skip-action-changed)

When restyling the rating buttons, preserve labels supplied by Anki's answer-button filter and derive each shortcut hint from the active binding. Test with a companion hook that changes one label and a rating key that the learner has remapped or disabled. [Advanced Review Bottom Bar case study](../case-studies/case-advanced-review-bottom-bar.md#preserve-answer-button-hooks-and-active-shortcuts)

When styling the supplied rating labels, keep the rating IDs and sequence intact. Test that a companion's label and a translated label survive the styling, and that keyboard and mouse activation still submit the expected rating. [Button Colours case study](../case-studies/case-button-colours.md#keep-the-supplied-labels-and-rating-ids)

If typing is meant to pause automation, bind to the current card render or delegate from a stable reviewer container. Test two consecutive typed-answer cards in one review session. Cancel timers without moving focus out of the input. [Speed Focus Mode case study](../case-studies/case-speed-focus-mode.md#the-typing-listener-belongs-to-the-reviewer-document)

## Put audio in its proper place

For user-owned, portable audio, attach a standard Anki sound file to a note. That lets the card use Anki's playback preferences and native Replay Audio. For a transient add-on preview, use an explicit control and avoid interrupting audio already playing. Check the render identity before both accepting a webview command and using a background result. A card ID alone can repeat when the same card is rendered again.

Check whether a playback helper replaces queued clips even when the learner has disabled interruption of the current clip. For a timed reminder, use a visual cue or wait until the player is idle. Test the reminder while the first of two queued card clips is playing. [Speed Focus Mode case study](../case-studies/case-speed-focus-mode.md#a-timer-alert-replaces-queued-card-audio)

The worked add-on offers a separate click-to-play sample with no shortcut and keeps its bundled example offline. It leaves the native Replay Audio command for the card's own sounds. Test an answer flip, a resumed card, a busy audio player, and a pending result after you leave review.

[Anki reviewer hook definitions](https://github.com/ankitects/anki/blob/main/qt/tools/genhooks_gui.py) · [Reviewer worked example](pronunciation-example.md)
