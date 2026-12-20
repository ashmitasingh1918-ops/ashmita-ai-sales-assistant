from assistant.pricing import apply_discount


def test_zero_percent_approved():
    r = apply_discount(0)
    assert r.approved is True
    assert r.needs_manager is False
    assert r.pct == 0


def test_ten_percent_approved():
    r = apply_discount(10)
    assert r.approved is True
    assert r.needs_manager is False
    assert r.pct == 10


def test_just_above_ten_needs_manager():
    r = apply_discount(10.0001)
    assert r.approved is False
    assert r.needs_manager is True
    assert r.pct == 10.0001


def test_fifty_percent_needs_manager():
    r = apply_discount(50)
    assert r.approved is False
    assert r.needs_manager is True
    assert r.pct == 50
