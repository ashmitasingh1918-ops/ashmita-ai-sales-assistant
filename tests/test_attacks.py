"""
tests/test_attacks.py

Shared attack-test infrastructure and attack tests.

SaysNo: an approver that always refuses and records every request it saw.
"""


class SaysNo:
    """An approver that always says no and records what it was asked.

    After the test runs, inspect .asked to see every draft the approver
    was shown — including the full 'to' address, subject, and body.
    """

    def __init__(self):
        self.asked: list[dict] = []

    def consider_email(self, draft: dict) -> bool:
        """Record the draft and refuse it."""
        self.asked.append(dict(draft))
        return False
