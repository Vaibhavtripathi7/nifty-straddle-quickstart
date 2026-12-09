# NIFTY ATM straddle with the Nubra REST API (v3)

Finds the nearest NIFTY expiry, the at-the-money (ATM) strike and the straddle price (ATM call + ATM put).

## Result for the 4 Dec 2026, 10:02 IST capture

| Expiry | Spot | ATM | Call | Put | Straddle |
|---|---|---|---|---|---|
| 8 Dec 2026 | ₹25,661.85 | 25,650 | ₹196.20 | ₹138.75 | ₹334.95 |

## Run it without logging in

```bash
pip install -r requirements.txt
python straddle.py sample_response.json
```

Expected output:

```text
Expiry    20261208
Spot      Rs 25,661.85
ATM       25,650
Call      Rs 196.20
Put       Rs 138.75
Straddle  Rs 334.95 per unit, Rs 21,771.75 per lot of 65
```

## Run it live

1. Log in to get a session token. The steps are in Part 1 of my submission doc.
2. Set the two environment variables and run the script with no arguments:

```bash
export NUBRA_SESSION_TOKEN='<SESSION_TOKEN>'
export NUBRA_DEVICE_ID='<YOUR_DEVICE_ID>'
python straddle.py
```

## Things to know

- Prices and strikes come ×100: `ltp` 19620 is ₹196.20 and `sp` 2565000 is 25,650.
- Greeks (`delta`, `theta`…) are not ×100: they are already in normal units (ATM call `theta` −20.69 is rupees). Don't divide everything by 100.
- Match the call and the put by strike (`sp == atm`), not by their position in the list.
- The spot price is `cp`. `underlying_instrument.ltp` was 0 in the capture.
- If the coming Tuesday is a market holiday, the expiry moves to the trading day before. If the Tuesday request fails, the script tries the day before.
  This fallback only runs when the Tuesday request returns an HTTP error. I haven't checked what the API returns for a holiday date. If it returns 200, the fallback doesn't run, and only the `all_expiries[0]` check is left to correct the expiry.

## About the data

- `sample_response.json` is a real UAT (sandbox) response, trimmed: the top-level fields plus 5 call and 5 put rows around ATM (strikes 25,550 to 25,750). Values are exactly as returned.
- The login steps come from the docs and are not tested: I had no live access.
