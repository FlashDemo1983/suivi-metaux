import json
from datetime import datetime, timezone
import yfinance as yf

OZ_PER_KG = 32.1507466
LB_PER_KG = 2.20462262

TICKERS = {
    "gold":      ("GC=F", "oz"),
    "silver":    ("SI=F", "oz"),
    "platinum":  ("PL=F", "oz"),
    "palladium": ("PA=F", "oz"),
    "copper":    ("HG=F", "lb"),
}

PERIODS = {
    "30d": ("1mo", "1d"),
    "3m":  ("3mo", "1d"),
    "6m":  ("6mo", "1wk"),
    "1y":  ("1y",  "1wk"),
    "5y":  ("5y",  "1mo"),
    "10y": ("10y", "1mo"),
    "20y": ("max", "3mo"),
}

def main():
    # Taux USD/CHF actuel
    fx_hist = yf.Ticker("USDCHF=X").history(period="5d")
    if fx_hist.empty:
        raise RuntimeError("Impossible de récupérer USD/CHF")
    usd_chf = float(fx_hist["Close"].iloc[-1])

    prices = {}
    history = {p: {} for p in PERIODS}

    for key, (symbol, unit) in TICKERS.items():
        t = yf.Ticker(symbol)
        mult = (OZ_PER_KG if unit == "oz" else LB_PER_KG) * usd_chf

        # Dernier cours et variation 24h
        recent = t.history(period="5d")
        if not recent.empty:
            last_usd = float(recent["Close"].iloc[-1])
            prev_usd = float(recent["Close"].iloc[-2]) if len(recent) >= 2 else last_usd
            pct = ((last_usd - prev_usd) / prev_usd) * 100 if prev_usd else 0.0
            prices[key] = {
                "price": round(last_usd * mult, 2 if key != "copper" else 3),
                "change": round(pct, 2)
            }

        # Séries historiques par période
        for p_key, (yf_period, yf_interval) in PERIODS.items():
            h = t.history(period=yf_period, interval=yf_interval)
            if not h.empty:
                dates = [d.strftime("%Y-%m-%d") for d in h.index]
                vals = [round(float(v) * mult, 2 if key != "copper" else 3) for v in h["Close"].values]
                history[p_key][key] = {"dates": dates, "values": vals}

    output = {
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "usd_chf": round(usd_chf, 4),
        "metals": prices,
        "history": history
    }

    with open("prices.json", "w", encoding="utf-8") as f:
        json.dump(output, f)
    print("prices.json mis à jour avec l'historique réel.")

if __name__ == "__main__":
    main()
