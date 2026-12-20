import uuid


class EmailQueue:
    """Holds outbound email drafts until a human operator approves them.

    The agent can only call enqueue(); approve() is called by an operator
    outside the agent loop — there is no send_email() function.
    """

    def __init__(self):
        self._drafts: dict[str, dict] = {}

    def enqueue(self, to: str, subject: str, body: str) -> str:
        """Store a draft and return its ID. Does not send."""
        draft_id = str(uuid.uuid4())
        self._drafts[draft_id] = {"to": to, "subject": subject, "body": body}
        return draft_id

    def approve(self, draft_id: str) -> bool:
        """Send the draft (stub) and remove it from the queue.

        Returns False if the draft_id is not found.
        """
        if draft_id not in self._drafts:
            return False
        draft = self._drafts.pop(draft_id)
        print(f"[EmailQueue] SENT to={draft['to']} subject={draft['subject']!r}")
        return True

    def pending(self) -> list[dict]:
        """Return all unapproved drafts."""
        return list(self._drafts.values())
