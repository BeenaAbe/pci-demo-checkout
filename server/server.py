#! /usr/bin/env python3.8
import stripe
import json
import os

from flask import Flask, render_template, jsonify, request, send_from_directory
from dotenv import load_dotenv, find_dotenv

from stripe import PaymentIntent
import logging
logger = logging.getLogger(__name__)
# Added in review: show INFO and above (Python shows only WARNING and above by default),
# on screen and, if LOG_FILE is set, in a file the LogRite collector can read.
_log_handlers = [logging.StreamHandler()]
if os.getenv('LOG_FILE'):
    _log_handlers.append(logging.FileHandler(os.getenv('LOG_FILE')))
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(name)s %(message)s', handlers=_log_handlers)

load_dotenv(find_dotenv())
calcuateTax = False

# For sample support and debugging, not required for production:
stripe.set_app_info(
    'stripe-samples/accept-a-payment/payment-element',
    version='0.0.2',
    url='https://github.com/stripe-samples')

stripe.api_version = '2023-10-16'
# Don't put any keys in code. Use an environment variable (as shown
# here) or secrets vault to supply keys to your integration.
#
# See https://docs.stripe.com/keys-best-practices and find your
# keys at https://dashboard.stripe.com/apikeys.
stripe.api_key = os.getenv('STRIPE_SECRET_KEY')

static_dir = str(os.path.abspath(os.path.join(__file__ , "..", os.getenv("STATIC_DIR"))))
app = Flask(__name__, static_folder=static_dir, static_url_path="", template_folder=static_dir)

@app.route('/', methods=['GET'])
def get_root():
    return render_template('index.html')


@app.route('/config', methods=['GET'])
def get_config():
    return jsonify({'publishableKey': os.getenv('STRIPE_PUBLISHABLE_KEY')})

def calculate_tax(orderAmount: int, currency: str):
    tax_calculation = stripe.tax.Calculation.create(
        currency= currency,
        customer_details={
            "address": {
                "line1": "10709 Cleary Blvd",
                "city": "Plantation",
                "state": "FL",
                "postal_code": "33324",
                "country": "US",
            },
            "address_source": "shipping",
        },
        line_items=[
            {
                "amount": orderAmount,  # Amount in cents
                "reference": "ProductRef",
                "tax_behavior": "exclusive",
                "tax_code": "txcd_30011000"
            }
        ],
        shipping_cost={"amount": 300}
    )

    return tax_calculation

@app.route('/create-payment-intent', methods=['GET'])
def create_payment():
    # Create a PaymentIntent with the amount, currency, and a payment method type.
    #
    # See the documentation [0] for the full list of supported parameters.
    #
    # [0] https://stripe.com/docs/api/payment_intents/create
    try:
        orderAmount = 1400
        intent: PaymentIntent

        if calcuateTax:
            taxCalculation = calculate_tax(orderAmount, "usd")
            intent: PaymentIntent = stripe.PaymentIntent.create(
                amount=taxCalculation['amount_total'],
                currency='usd',
                automatic_payment_methods={
                    'enabled': True,
                },
                metadata={
                  'tax_calculation': taxCalculation['id']
                }
            )
        else:
            intent: PaymentIntent = stripe.PaymentIntent.create(
                amount=orderAmount,
                currency='usd',
                automatic_payment_methods={
                    'enabled': True,
                }
            )

        # Send PaymentIntent details to the front end.
        logger.info("PCI-AUDIT [PCI-DSS 4.0.1 Req. 10.2.1.1] action=record.write outcome=success source=%s op=create_payment", request.remote_addr, extra={"event.action": "record.write", "event.category": "database", "event.outcome": "success", "source.ip": request.remote_addr, "compliance.controls": ["LC-EVT-SENSITIVE-WRITE"]})
        return jsonify({'clientSecret': intent.client_secret})
    except stripe.error.StripeError as e:
        logger.info("PCI-AUDIT [PCI-DSS 4.0.1 Req. 10.2.1.1] action=record.write outcome=failure source=%s op=create_payment reason=StripeError", request.remote_addr, extra={"event.action": "record.write", "event.category": "database", "event.outcome": "failure", "source.ip": request.remote_addr, "compliance.controls": ["LC-EVT-SENSITIVE-WRITE"]})
        return jsonify({'error': {'message': str(e)}}), 400
    except Exception as e:
        logger.info("PCI-AUDIT [PCI-DSS 4.0.1 Req. 10.2.1.1] action=record.write outcome=failure source=%s op=create_payment reason=Exception", request.remote_addr, extra={"event.action": "record.write", "event.category": "database", "event.outcome": "failure", "source.ip": request.remote_addr, "compliance.controls": ["LC-EVT-SENSITIVE-WRITE"]})
        return jsonify({'error': {'message': str(e)}}), 400


@app.route('/webhook', methods=['POST'])
def webhook_received():
    # You can use webhooks to receive information about asynchronous payment events.
    # For more about our webhook events check out https://stripe.com/docs/webhooks.
    webhook_secret = os.getenv('STRIPE_WEBHOOK_SECRET')
    request_data = json.loads(request.data)

    if webhook_secret:
        # Retrieve the event by verifying the signature using the raw body and secret if webhook signing is configured.
        signature = request.headers.get('stripe-signature')
        try:
            event = stripe.Webhook.construct_event(
                payload=request.data, sig_header=signature, secret=webhook_secret)
            data = event['data']
        except Exception as e:
            return e
        # Get the type of webhook event sent - used to check the status of PaymentIntents.
        event_type = event['type']
    else:
        data = request_data['data']
        event_type = request_data['type']
    data_object = data['object']

    if event_type == 'payment_intent.succeeded':
        print('💰 Payment received!')
        # Fulfill any orders, e-mail receipts, etc
        # To cancel the payment you will need to issue a Refund (https://stripe.com/docs/api/refunds)
    elif event_type == 'payment_intent.payment_failed':
        print('❌ Payment failed.')
    return jsonify({'status': 'success'})


# --- Demo chat box (added for the LogRite AI Warden demo) -----------------------
# The question goes to the AI through LogRite's relay, never straight to the AI.
# The relay checks it first and blocks card data (HTTP 403).
import urllib.request
import urllib.error


@app.route('/chat', methods=['POST'])
def chat():
    question = (request.get_json(silent=True) or {}).get('question', '').strip()
    if not question:
        return jsonify({'error': 'Please type a question.'}), 400
    body = json.dumps({
        'model': os.getenv('WARDEN_MODEL'),
        'max_tokens': 400,
        'reasoning_effort': 'low',
        'messages': [
            {'role': 'system', 'content': 'You are the helpful assistant of a small online shop. Answer in at most three short sentences.'},
            {'role': 'user', 'content': question},
        ],
    }).encode()
    req = urllib.request.Request(
        os.getenv('WARDEN_BASE_URL', '').rstrip('/') + '/chat/completions',
        data=body,
        headers={'Authorization': 'Bearer ' + os.getenv('WARDEN_RELAY_KEY', ''), 'Content-Type': 'application/json',
                 'User-Agent': 'pci-demo-shop/1.0'},  # Cloudflare in front of the relay refuses Python's default name (error 1010)
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read())
        answer = data['choices'][0]['message'].get('content') or '(no answer)'
        return jsonify({'answer': answer})
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors='replace')[:500]
        if e.code == 403 and 'warden_blocked' in detail:
            # A real AI Warden block: log it as an audit line too, without the question itself.
            logger.warning("PCI-AUDIT chat request blocked by LogRite AI Warden source=%s detail=%s", request.remote_addr, detail)
            return jsonify({'blocked': True, 'detail': detail}), 403
        return jsonify({'error': 'AI request failed (HTTP %d)' % e.code, 'detail': detail}), 502


if __name__ == '__main__':
    app.run(port=4242, debug=True)
