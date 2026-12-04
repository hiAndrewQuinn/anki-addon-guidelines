"""Companion add-on for the synthetic deck and coexistence tests."""

from aqt import gui_hooks

from .fixture import add_browser_action, review_badge


gui_hooks.browser_menus_did_init.append(add_browser_action)
gui_hooks.card_will_show.append(review_badge)
