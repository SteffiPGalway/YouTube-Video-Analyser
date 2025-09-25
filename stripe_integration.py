import stripe
import os

# Load Stripe secret key from env variable (recommended)
# Set this in your terminal: export STRIPE_SECRET_KEY="sk_test_..."
stripe.api_key = os.getenv("STRIPE_SECRET_KEY")

def create_checkout_session(price_id: str, success_url: str, cancel_url: str) -> str:
    """
    Create a Stripe Checkout session for subscriptions.
    Returns the session URL.
    """
    try:
        session = stripe.checkout.Session.create(
            payment_method_types=["card"],
            line_items=[{"price": price_id, "quantity": 1}],
            mode="subscription",
            success_url=success_url + "?session_id={CHECKOUT_SESSION_ID}",
            cancel_url=cancel_url,
        )
        return session.url
    except Exception as e:
        print("Stripe error:", e)
        return None

def verify_subscription(customer_id: str) -> bool:
    """
    Check if a customer has at least one active subscription.
    """
    try:
        subscriptions = stripe.Subscription.list(customer=customer_id, status="active", limit=1)
        return len(subscriptions.data) > 0
    except Exception as e:
        print("Stripe verify error:", e)
        return False
