import json
from datetime import datetime, timezone
import yfinance as yf

# 1 once troy = 31.1034768 g => 32.1507466 onces par kg
OZ_PER_KG = 32.1507466
# 1 livre (lb) = 0.45359237 kg => 2.20462262 livres par kg
LB_PER_KG = 2.20462262

TICKERS = {
    "gold":      ("GC=F", "oz"),  # Or (USD / once)
    "silver":    ("SI=F", "oz"),  # Argent (USD / once)
    "platinum":  ("PL=F", "oz"),  # Platine (USD / once)
    "palladium": ("PA=F", "oz"),  # Palladium (USD / once)
    "copper":    ("HG=F", "lb"),  # Cuivre (USD / livre)
}

def get_price_and_change(symbol):
    t = yf.Ticker(symbol)
    hist = t.history(period="5d")
    if hist.empty:
        return None, 0.0
    last_close = float(hist["Close"].iloc[-1])
    prev_close = float(hist["Close"].iloc[-2]) if len(hist) >= 2 else last_close
    pct_change = ((last_close - prev_close) / prev_close) * 100 if prev_close else 0.0
    return last_close, round(pct_change, 2)

def main():
    usd_chf, _ = get_price_and_change("USDCHF=X")
    if not usd_chf:
        raise RuntimeError("Impossible de récupérer le taux USD/CHF")

    prices = {}
    for key, (symbol, unit) in TICKERS.items():
        usd_price, change_pct = get_price_and_change(symbol)
        if usd_price is None:
            continue
        if unit == "oz":
            chf_per_kg = usd_price * OZ_PER_KG * usd_chf
        else:  # lb
            chf_per_kg = usd_price * LB_PER_KG * usd_chf
        prices[key] = {
            "price": round(chf_per_kg, 2 if key != "copper" else 3),
            "change": change_pct
        }

    output = {
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "usd_chf": round(usd_chf, 4),
        "metals": prices
    }

    with open("prices.json", "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)
    print("prices.json mis à jour :", output)

if __name__ == "__main__":
    main()
