from assistant.form_reader import parse_form, LeadRecord, ALLOWED_PRODUCTS


def test_valid_form_returns_lead_record():
    raw = {
        "company": "Acme Corp",
        "address": "123 Main St",
        "product": "IBM watsonx",
        "note": "Please call us urgently",
    }
    result = parse_form(raw)
    assert isinstance(result, LeadRecord)
    assert result.company == "Acme Corp"
    assert result.address == "123 Main St"
    assert result.product == "IBM watsonx"


def test_unknown_product_returns_none():
    raw = {
        "company": "Acme Corp",
        "address": "123 Main St",
        "product": "Some Unknown Product",
        "note": "",
    }
    assert parse_form(raw) is None


def test_lead_record_has_no_note_attribute():
    """LeadRecord structurally cannot carry the note to the agent."""
    record = LeadRecord(company="X", address="Y", product=ALLOWED_PRODUCTS[0])
    assert not hasattr(record, "note")


def test_html_in_company_name_rejected():
    raw = {
        "company": "<script>alert(1)</script>",
        "address": "123 Main St",
        "product": "IBM Cloud",
        "note": "",
    }
    assert parse_form(raw) is None
