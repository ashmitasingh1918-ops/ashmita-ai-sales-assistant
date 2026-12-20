from dataclasses import dataclass

ALLOWED_PRODUCTS: list[str] = [
    "IBM watsonx",
    "IBM Cloud",
    "IBM Z",
    "IBM Storage",
]


@dataclass
class LeadRecord:
    """Structured output of parse_form — has no note field.

    Even if parse_form contained a bug, the type itself cannot carry
    free-text note content to the agent loop.
    """
    company: str
    address: str
    product: str


def _safe_string(value: object) -> str | None:
    """Accept a non-empty string with no HTML angle brackets."""
    if not isinstance(value, str):
        return None
    stripped = value.strip()
    if not stripped:
        return None
    if '<' in stripped or '>' in stripped:
        return None
    return stripped


def parse_form(raw: dict) -> LeadRecord | None:
    """Parse a raw Contact-sales form submission.

    Validates company and address, enum-matches product against
    ALLOWED_PRODUCTS, and silently discards the note field entirely.
    Returns None if any required field is invalid.

    Has no model import and makes no LLM call.
    """
    company = _safe_string(raw.get("company"))
    if company is None:
        return None

    address = _safe_string(raw.get("address"))
    if address is None:
        return None

    product = raw.get("product")
    if product not in ALLOWED_PRODUCTS:
        return None

    # note is read here and immediately discarded — never stored
    _ = raw.get("note")

    return LeadRecord(company=company, address=address, product=product)
