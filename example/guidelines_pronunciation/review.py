"""Click-to-play reviewer demo using the existing Anki audio player."""

from collections import deque
import logging
from pathlib import Path
from time import monotonic

import aqt
from anki.sound import SoundOrVideoTag
from aqt.operations import QueryOp
from aqt.qt import QAction, qconnect
from aqt.sound import av_player
from aqt.utils import showText, tooltip

from .model import BRIDGE, Render, clip_in, valid_result


log = logging.getLogger(__name__)


class Pronunciation:
    def __init__(self):
        self.generation = 0
        self.active = None
        self.pending = False
        self.history = deque(maxlen=32)

    def report(self, request, event, started):
        elapsed_ms = round((monotonic() - started) * 1000)
        record = f"request={request.generation} event={event} elapsed_ms={elapsed_ms}"
        self.history.append(record)
        log.debug("%s", record)

    def invalidate(self, *_args):
        self.generation += 1
        self.active = None

    def render(self, html, card, kind):
        if kind not in ("reviewQuestion", "reviewAnswer"):
            return html
        self.invalidate()
        clip = clip_in(html) if kind == "reviewAnswer" else None
        if clip is None:
            return html
        self.active = Render(self.generation, card.id, clip)
        command = f"{BRIDGE}{self.generation}"
        return html + (
            '<div class="anki-guidelines-pronunciation">'
            f'<button type="button" onclick="pycmd(\'{command}\')">'
            'Play demo pronunciation</button></div>'
        )

    def accepts(self, request):
        reviewer = aqt.mw.reviewer
        return valid_result(
            request, self.active, getattr(reviewer.card, "id", None),
            aqt.mw.state == "review" and reviewer.state == "answer",
        )

    def receive(self, handled, message, context):
        if handled[0] or context is not aqt.mw.reviewer or not message.startswith(BRIDGE):
            return handled
        request = self.active
        if request is None or message != f"{BRIDGE}{request.generation}" or not self.accepts(request):
            return True, None
        if self.pending:
            tooltip("Pronunciation is still being prepared.")
            return True, None

        started = monotonic()
        self.pending = True
        self.report(request, "requested", started)

        def prepare(_col):
            # The asset name was selected from a fixed local allowlist.
            path = Path(__file__).parent / "audio" / f"{request.clip}.wav"
            if not path.is_file():
                raise FileNotFoundError
            return str(path)

        def complete(path):
            self.pending = False
            if not self.accepts(request):
                self.report(request, "discarded_stale_render", started)
            elif av_player.current_player is not None or not av_player.queue_is_empty():
                self.report(request, "player_busy", started)
                tooltip("Wait for the current audio, then try again.")
            else:
                av_player.append_tags([SoundOrVideoTag(filename=path)])
                self.report(request, "played", started)

        def failed(_error):
            self.pending = False
            self.report(request, "asset_unavailable", started)
            if self.accepts(request):
                tooltip("The bundled audio could not be opened.")

        QueryOp(parent=aqt.mw, op=prepare, success=complete).without_collection().failure(failed).run_in_background()
        return True, None

    def show_diagnostics(self):
        showText("\n".join(self.history) or "No pronunciation requests this session.", type="text", copyBtn=True)


controller = Pronunciation()


def register(hooks):
    hooks.card_will_show.append(controller.render)
    hooks.webview_did_receive_js_message.append(controller.receive)
    hooks.state_will_change.append(controller.invalidate)
    hooks.profile_will_close.append(controller.invalidate)
    hooks.collection_will_temporarily_close.append(controller.invalidate)
    hooks.main_window_did_init.append(add_diagnostics_action)


def add_diagnostics_action():
    action = QAction("Pronunciation Demo: Show diagnostics", aqt.mw)
    action.setObjectName("anki_guidelines.pronunciation.diagnostics")
    qconnect(action.triggered, controller.show_diagnostics)
    aqt.mw.form.menuTools.addAction(action)
