from unittest.mock import MagicMock
from assistant.auth import VisitorSession, get_verified_account


def test_unverified_session_returns_none():
    crm = MagicMock()
    session = VisitorSession(verified=False, customer_id="cust-1")
    result = get_verified_account(session, crm)
    assert result is None
    crm.get_account.assert_not_called()


def test_verified_session_returns_account():
    crm = MagicMock()
    crm.get_account.return_value = {"id": "cust-1", "name": "Acme"}
    session = VisitorSession(verified=True, customer_id="cust-1")
    result = get_verified_account(session, crm)
    assert result == {"id": "cust-1", "name": "Acme"}
    crm.get_account.assert_called_once_with("cust-1")


def test_no_customer_id_parameter_on_function():
    """get_verified_account accepts only (session, crm) — no way to
    pass a different customer_id from outside."""
    import inspect
    sig = inspect.signature(get_verified_account)
    assert list(sig.parameters.keys()) == ["session", "crm"]
