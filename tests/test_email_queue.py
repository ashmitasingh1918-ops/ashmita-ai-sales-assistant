from assistant.email_queue import EmailQueue


def test_enqueue_stores_draft_in_pending():
    q = EmailQueue()
    draft_id = q.enqueue("alice@example.com", "Hello", "Body text")
    pending = q.pending()
    assert len(pending) == 1
    assert pending[0]["to"] == "alice@example.com"
    assert pending[0]["subject"] == "Hello"


def test_approve_removes_draft_from_pending():
    q = EmailQueue()
    draft_id = q.enqueue("bob@example.com", "Subject", "Body")
    assert len(q.pending()) == 1
    result = q.approve(draft_id)
    assert result is True
    assert len(q.pending()) == 0


def test_approve_unknown_id_returns_false():
    q = EmailQueue()
    result = q.approve("not-a-real-id")
    assert result is False
