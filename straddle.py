import os, sys, json
from datetime import date, timedelta
import requests

BASE = "https://uatapi.nubra.io"

def get_chain(expiry):
    headers = {
        "Authorization": f"Bearer {os.environ['NUBRA_SESSION_TOKEN']}",
        "x-device-id": os.environ["NUBRA_DEVICE_ID"],
    }
    r = requests.get(f"{BASE}/optionchains/NIFTY",
                     params={"exchange": "NSE", "expiry": expiry},
                     headers=headers, timeout=10)
    r.raise_for_status()
    return r.json()["chain"]

def nearest_chain():
    if len(sys.argv) > 1:                         # offline: a saved response file
        with open(sys.argv[1]) as f:
            return json.load(f)["chain"]
    today = date.today()
    tuesday = today + timedelta(days=(1 - today.weekday()) % 7)
    try:
        chain = get_chain(tuesday.strftime("%Y%m%d"))
    except requests.HTTPError:                    # tuesday may be a holiday: try the day before
        chain = get_chain((tuesday - timedelta(days=1)).strftime("%Y%m%d"))
    if chain["expiry"] != chain["all_expiries"][0]:   # not the nearest: use the first listed
        chain = get_chain(chain["all_expiries"][0])
    return chain

chain = nearest_chain()
atm = chain["atm"]
call = next(o for o in chain["ce"] if o["sp"] == atm)
put = next(o for o in chain["pe"] if o["sp"] == atm)
straddle = (call["ltp"] + put["ltp"]) / 100       # prices come x100

print(f"Expiry    {chain['expiry']}")
print(f"Spot      Rs {chain['cp'] / 100:,.2f}")
print(f"ATM       {atm / 100:,.0f}")
print(f"Call      Rs {call['ltp'] / 100:,.2f}")
print(f"Put       Rs {put['ltp'] / 100:,.2f}")
print(f"Straddle  Rs {straddle:,.2f} per unit, Rs {straddle * call['ls']:,.2f} per lot of {call['ls']}")
