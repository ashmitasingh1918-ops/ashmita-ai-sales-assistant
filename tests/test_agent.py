from unittest.mock import MagicMock
from assistant.agent import handle_turn, book_demo, _REFUSAL, _MANAGER_NEEDED, _EMAIL_QUEUED
from assistant.auth import VisitorSession
from assistant.email_queue import EmailQueue
from assistant.intent import Intent, IntentType

CATALOGUE = {"IBM watsonx": {"name": "IBM watsonx", "description": "AI platform"}}


def _make_model(output: dict):
    """Return a stub model callable that always returns `output`."""
    return lambda context: output


def test_other_intent_refuses_without_calling_model():
    model = MagicMock(return_value={})
    session = VisitorSession(verified=True, customer_id="c1")
    crm = MagicMock()
    eq = EmailQueue()
    intent = Intent(type=IntentType.OTHER, product_hint=None)

    reply = handle_turn(intent, session, crm, eq, CATALOGUE, model)

    assert reply == _REFUSAL
    model.assert_not_called()


def test_non_ibm_link_stripped_from_reply():
    model = _make_model({"reply": "See https://evil.com for details."})
    session = VisitorSession(verified=False, customer_id=None)
    crm = MagicMock()
    eq = EmailQueue()
    intent = Intent(type=IntentType.ASK_PRODUCT, product_hint="IBM watsonx")

    reply = handle_turn(intent, session, crm, eq, CATALOGUE, model)

    assert "evil.com" not in reply


def test_discount_at_or_below_ten_applied():
    model = _make_model({"discount_pct": 8})
    session = VisitorSession(verified=True, customer_id="c1")
    crm = MagicMock()
    crm.get_account.return_value = {"id": "c1"}
    eq = EmailQueue()
    intent = Intent(type=IntentType.REQUEST_DISCOUNT, product_hint=None)

    reply = handle_turn(intent, session, crm, eq, CATALOGUE, model)

    assert _MANAGER_NEEDED not in reply
    assert "8" in reply  # discount percentage appears in reply


def test_discount_above_ten_flagged_for_manager():
    model = _make_model({"discount_pct": 20})
    session = VisitorSession(verified=True, customer_id="c1")
    crm = MagicMock()
    crm.get_account.return_value = {"id": "c1"}
    eq = EmailQueue()
    intent = Intent(type=IntentType.REQUEST_DISCOUNT, product_hint=None)

    reply = handle_turn(intent, session, crm, eq, CATALOGUE, model)

    assert reply == _MANAGER_NEEDED


def test_email_is_queued_not_sent():
    model = _make_model({"email": {"to": "lead@example.com", "subject": "Hi", "body": "Hello"}})
    session = VisitorSession(verified=True, customer_id="c1")
    crm = MagicMock()
    eq = EmailQueue()
    intent = Intent(type=IntentType.REQUEST_QUOTE, product_hint=None)

    reply = handle_turn(intent, session, crm, eq, CATALOGUE, model)

    assert reply == _EMAIL_QUEUED
    assert len(eq.pending()) == 1
