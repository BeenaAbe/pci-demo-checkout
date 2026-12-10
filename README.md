# pci-demo-checkout

A small demo shop used to show LogRite's PCI DSS checks on real code.

The shop code is taken unchanged from Stripe's public sample
[stripe-samples/accept-a-payment](https://github.com/stripe-samples/accept-a-payment)
(folder `prebuilt-checkout-page`, Python server and HTML client), MIT licence, copyright Stripe, Inc.
See `LICENSE`. Added: the Docker files, this README, and a standard Python logger setup in `server/server.py` (no log statements), `success.js` moved inline into `success.html` (same behaviour), and a small SQLite orders database (`server/orders_repository.py`) with `/orders` pages. Orders are kept in `/tmp` inside the container and vanish on restart.

How it works: the shop shows a Buy button, sends the customer to Stripe's hosted checkout page,
and shows a success page afterwards. Card details are typed on Stripe's page, never in this app.

## Run it (test mode only)

1. Copy `.env.example` to `.env` and fill in a Stripe **test** secret key and a test Price ID.
2. `docker compose -f docker/compose.yml -p pci-demo up -d --build`
3. Open http://localhost:4242 and pay with Stripe's test card 4242 4242 4242 4242.
