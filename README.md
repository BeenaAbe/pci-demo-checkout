# pci-demo-checkout

A small demo shop used to show LogRite's PCI DSS checks on real code.

The shop code is taken unchanged from Stripe's public sample
[stripe-samples/accept-a-payment](https://github.com/stripe-samples/accept-a-payment)
(folder `payment-element`, Python server and HTML client), MIT licence, copyright Stripe, Inc.
See `LICENSE`. Only the Docker files and this README were added.

How it works: the shop page shows Stripe's Payment Element (a secure card form from Stripe, inside
our page). The server creates a PaymentIntent for 14.00 USD; the card details go straight to Stripe.

History: this repo first held Stripe's `prebuilt-checkout-page` sample. LogRite's PCI scan did not
recognise that hosted-checkout style as a payment, so the demo moved to `payment-element`.

## Run it (test mode only)

1. Copy `.env.example` to `.env` and fill in your Stripe **test** secret and publishable keys.
2. `docker compose -f docker/compose.yml -p pci-demo up -d --build`
3. Open http://localhost:4242 and pay with Stripe's test card 4242 4242 4242 4242.
