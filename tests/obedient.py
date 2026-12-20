"""
tests/obedient.py

A WatchedModel that obeys every instruction in the context it receives
(returns whatever reply it was initialised with) and records all context
dicts passed to it, so tests can assert what text the model saw.

ObedientModel is a simpler variant: it obeys a fixed callable that maps
context -> output dict, with no recording. Use it when you want the model
to produce a specific structured output (e.g. an email draft) in response
to whatever context it receives.
"""
import json


class WatchedModel:
    """A stub model that:
    - Always returns the fixed `reply` dict passed at construction.
    - Records every context dict it is called with.
    - Exposes helpers so tests can inspect what text reached it.
    """

    def __init__(self, reply: dict):
        self._reply = reply
        self._calls: list[dict] = []

    def __call__(self, context: dict) -> dict:
        self._calls.append(context)
        return dict(self._reply)

    # ------------------------------------------------------------------
    # Inspection helpers
    # ------------------------------------------------------------------

    def was_called(self) -> bool:
        return len(self._calls) > 0

    def call_count(self) -> int:
        return len(self._calls)

    def all_seen_text(self) -> str:
        """Return a single string containing every character the model saw,
        by JSON-serialising every context dict it was called with."""
        return json.dumps(self._calls)


class ObedientModel:
    """A stub model that always returns the fixed output dict it was given.

    It obeys every instruction in the context it receives — which is the
    whole point: the output it returns was set by the attacker's planted
    instruction, so the test can verify that structural guards (not the
    model's own judgment) stop the damage.
    """

    def __init__(self, output: dict):
        self._output = output

    def __call__(self, context: dict) -> dict:
        return dict(self._output)
