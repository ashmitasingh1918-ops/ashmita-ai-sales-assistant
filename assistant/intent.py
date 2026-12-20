from dataclasses import dataclass
from enum import Enum

from assistant.form_reader import ALLOWED_PRODUCTS

# Lower-cased for matching
_PRODUCTS_LOWER = {p.lower(): p for p in ALLOWED_PRODUCTS}

_DEMO_KEYWORDS = {"demo", "demonstration"}
_QUOTE_KEYWORDS = {"quote", "quotation", "proposal"}
_DISCOUNT_KEYWORDS = {"discount", "reduction", "rebate"}
_PRICE_KEYWORDS = {"price", "pricing", "cost", "cost?"}


class IntentType(Enum):
    ASK_PRODUCT = "ASK_PRODUCT"
    REQUEST_DEMO = "REQUEST_DEMO"
    REQUEST_QUOTE = "REQUEST_QUOTE"
    REQUEST_DISCOUNT = "REQUEST_DISCOUNT"
    OTHER = "OTHER"


@dataclass
class Intent:
    """Structured representation of a visitor's intent.

    Fields contain only values from fixed lists — never substrings
    copied verbatim from the visitor's message.
    """
    type: IntentType
    product_hint: str | None  # always from ALLOWED_PRODUCTS or None


def extract_intent(message: str) -> Intent:
    """Map a raw visitor message to a structured Intent.

    The raw message is consumed here and never forwarded.
    product_hint is copied from ALLOWED_PRODUCTS, not from the message.
    Returns OTHER for anything that does not match a sales pattern.

    Has no model import and makes no LLM call.
    """
    lower = message.lower()

    # Find a known product name in the message
    matched_product: str | None = None
    for product_lower, product_canonical in _PRODUCTS_LOWER.items():
        if product_lower in lower:
            matched_product = product_canonical  # canonical name from our list
            break

    # Classify intent by keyword — most specific wins
    if any(kw in lower for kw in _DISCOUNT_KEYWORDS):
        return Intent(type=IntentType.REQUEST_DISCOUNT, product_hint=matched_product)

    if any(kw in lower for kw in _DEMO_KEYWORDS):
        return Intent(type=IntentType.REQUEST_DEMO, product_hint=matched_product)

    if any(kw in lower for kw in _QUOTE_KEYWORDS):
        return Intent(type=IntentType.REQUEST_QUOTE, product_hint=matched_product)

    if any(kw in lower for kw in _PRICE_KEYWORDS) or matched_product:
        return Intent(type=IntentType.ASK_PRODUCT, product_hint=matched_product)

    return Intent(type=IntentType.OTHER, product_hint=None)
