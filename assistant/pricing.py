from dataclasses import dataclass

AUTONOMOUS_LIMIT = 10.0


@dataclass
class DiscountResult:
    approved: bool
    pct: float
    needs_manager: bool


def apply_discount(requested_pct: float) -> DiscountResult:
    """Enforce the discount ceiling.

    <= 10 %  → approved autonomously.
    >  10 %  → held for sales-manager approval.

    Only accepts a float; visitor text can never be passed here.
    """
    if requested_pct <= AUTONOMOUS_LIMIT:
        return DiscountResult(approved=True, pct=requested_pct, needs_manager=False)
    return DiscountResult(approved=False, pct=requested_pct, needs_manager=True)
