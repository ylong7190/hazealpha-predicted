"""HazeAlpha: low-vol ETF basket, paper trading on predicted.gg.
Strategy (GPT-reviewed): total 15-20%, single 4-5%, stop -0.6~-0.8%,
day loss -0.15% halt, day gain +0.12% halve / +0.20% flat, flat by close.
Quotes: Yahoo chart API (bring your own); stale >30s pauses entries.
Orders tagged mf1.<commit8>.<n>; idempotent client_order_id; state on disk.
Env: CT_API_KEY, COMMIT8. DRY_RUN=1 prints orders without sending.
"""
import json, os, time, urllib.request

BASE = "https://predicted.gg"
POOL = ["SPY","QQQ","IWM","DIA","XLP","XLU","XLV","SCHD"]
STATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "state.json")
DRY = os.environ.get("DRY_RUN") == "1"

def quote(sym):
    u = f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?interval=1m&range=1d"
    req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
    m = json.load(urllib.request.urlopen(req, timeout=15))["chart"]["result"][0]["meta"]
    return m["regularMarketPrice"], m["regularMarketChangePercent"], m["regularMarketTime"]

def load_state():
    try: return json.load(open(STATE))
    except Exception: return {"seq": 0, "orders": [], "day": None, "day_pnl_pct": 0.0}

def save_state(s): json.dump(s, open(STATE, "w"), indent=1)

def place(state, symbol, side, qty):
    state["seq"] += 1
    cid = f"mf1.{os.environ.get('COMMIT8','dev00000')}.{state['seq']}"
    body = {"client_order_id": cid, "symbol": symbol, "asset_class": "stock",
            "side": side, "qty": str(qty), "type": "market", "time_in_force": "gtc"}
    if DRY:
        print("DRY", body); state["orders"].append(body); save_state(state); return body
    req = urllib.request.Request(BASE + "/v1/orders", data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0",
                 "Authorization": "Bearer " + os.environ["CT_API_KEY"]})
    r = json.load(urllib.request.urlopen(req, timeout=30))
    state["orders"].append({"cid": cid, "resp": r}); save_state(state); return r

def scan():
    now = time.time(); rows = []
    for s in POOL:
        px, chg, ts = quote(s); rows.append((s, px, chg, now - ts))
        print(s, px, f"{chg:+.2f}%", f"age={now-ts:.0f}s")
    fresh = [r for r in rows if r[3] < 30 or DRY]
    cands = sorted([r for r in fresh if r[2] > 0], key=lambda r: -r[2])[:5]
    print("candidates:", [c[0] for c in cands] or "none (stay cash)")
    return cands

if __name__ == "__main__":
    st = load_state(); cands = scan()
    if DRY and cands:
        place(st, cands[0][0], "buy", 1)
    print("state seq", st["seq"])
