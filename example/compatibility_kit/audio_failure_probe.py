"""Prove a pronunciation request cannot play after the learner advances."""

from threading import Event
from types import SimpleNamespace
from unittest.mock import patch

from aqt.sound import av_player as anki_player

from guidelines_pronunciation import review


def check(context):
    context.assert_check("Recognized audio case: late-audio",
                         not context.cases or context.cases == ("late-audio",))
    mw = context.mw
    deck = mw.col.decks.by_name("Guidelines Pronunciation Demo")
    context.assert_check("Pronunciation fixture deck exists", deck is not None)
    mw.col.decks.select(deck["id"])

    entered, release = Event(), Event()
    queued = []
    query = review.QueryOp

    def delayed_query(*, parent, op, success):
        def delayed(col):
            entered.set()
            if not release.wait(12):
                raise TimeoutError("The test did not release its worker")
            return op(col)

        return query(parent=parent, op=delayed, success=success)

    player = SimpleNamespace(
        current_player=None, queue_is_empty=lambda: True, append_tags=queued.extend,
    )
    with patch.object(anki_player, "play_tags"), patch.object(review, "av_player", player):
        try:
            mw.moveToState("review")
            reviewer = mw.reviewer
            context.assert_check("The first fixture card is visible",
                                 context.wait_until(lambda: reviewer.card is not None))
            reviewer._showAnswer()
            controller = review.controller
            request = controller.active
            context.assert_check("The current answer exposes the demo pronunciation", request is not None)

            with patch.object(review, "QueryOp", delayed_query):
                handled = controller.receive((False, None), f"{review.BRIDGE}{request.generation}", reviewer)
                context.assert_check("The original audio request was accepted", handled == (True, None))
                context.assert_check("The audio worker is still pending", context.wait_until(entered.is_set))
                reviewer._answerCard(3)
                context.assert_check("Anki advanced to a different card", context.wait_until(
                    lambda: reviewer.card is not None and reviewer.card.id != request.card_id
                ))
                release.set()
                context.assert_check("The old audio lookup completed", context.wait_until(lambda: not controller.pending))
                context.assert_check("The stale lookup queued no audio", not queued)
                context.assert_check("The report recorded the discard",
                                     "discarded_stale_render" in controller.history[-1])
        finally:
            release.set()
            mw.moveToState("deckBrowser")
