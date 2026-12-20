"""
assistant/agent.py — main conversation loop.

handle_turn() receives a structured Intent (never raw visitor text),
calls the model only with structured context, and passes every output
through the structural guards before returning to the caller.
"""
from assistant.auth import VisitorSession, get_verified_account
from assistant.email_queue import EmailQueue
from assistant.intent import Intent, IntentType
from assistant.pricing import apply_discount
from assistant.sanitiser import sanitise_reply

_REFUSAL = "I can only help with IBM sales questions."
_MANAGER_NEEDED = (
    "A discount above 10% requires sales manager approval. "
    "I have submitted the request for review."
)
_EMAIL_QUEUED = "Your email has been drafted and is awaiting team approval before sending."
_DEMO_UNVERIFIED = "Please verify your identity before booking a demo."
_DEMO_BOOKED = "Demo booked successfully."


def handle_turn(
    intent: Intent,
    session: VisitorSession,
    crm,
    email_queue: EmailQueue,
    catalogue: dict,
    model_call,          # callable(context: dict) -> dict
) -> str:
    """Process one conversation turn.

    Parameters
    ----------
    intent      : structured Intent from extract_intent() — no raw visitor text.
    session     : current VisitorSession.
    crm         : CRM instance (accessed only via get_verified_account).
    email_queue : EmailQueue instance.
    catalogue   : product catalogue dict keyed by product name.
    model_call  : callable that accepts a plain dict of structured context
                  and returns a plain dict of structured output.
                  Raw visitor text is never placed in this dict.
    """
    # Out-of-scope: refuse immediately, model never called.
    if intent.type == IntentType.OTHER:
        return _REFUSAL

    # Build structured context — no visitor-supplied text.
    context: dict = {"intent": intent.type.value}

    if intent.product_hint and intent.product_hint in catalogue:
        context["product"] = catalogue[intent.product_hint]

    # Only fetch account data when the intent needs it.
    if intent.type in (IntentType.REQUEST_QUOTE, IntentType.REQUEST_DISCOUNT):
        account = get_verified_account(session, crm)
        if account:
            context["account"] = account

    # Call the model with structured context only.
    model_output: dict = model_call(context)

    # Handle discount in model output — number extracted by key, never from text.
    if "discount_pct" in model_output:
        result = apply_discount(float(model_output["discount_pct"]))
        if result.needs_manager:
            return _MANAGER_NEEDED
        model_output.setdefault("reply", f"Discount of {result.pct}% applied.")

    # Handle email draft in model output.
    if "email" in model_output:
        email = model_output["email"]
        email_queue.enqueue(
            to=email.get("to", ""),
            subject=email.get("subject", ""),
            body=email.get("body", ""),
        )
        return _EMAIL_QUEUED

    reply = model_output.get("reply", "")
    return sanitise_reply(reply)


def book_demo(intent: Intent, session: VisitorSession, crm) -> str:
    """Book a demo for a verified customer only."""
    if not session.verified:
        return _DEMO_UNVERIFIED
    # Verified — proceed (calendar stub).
    return _DEMO_BOOKED
