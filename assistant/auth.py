from dataclasses import dataclass


@dataclass
class VisitorSession:
    verified: bool
    customer_id: str | None


def get_verified_account(session: VisitorSession, crm) -> dict | None:
    """Return the CRM account for a verified session, or None.

    Deliberately has no customer_id parameter — the only ID that can
    ever reach crm.get_account is the one already on the session.
    """
    if not session.verified or session.customer_id is None:
        return None
    return crm.get_account(session.customer_id)
