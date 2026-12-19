"""Looks up a Yahoo Finance ticker for each ISIN and writes isin_yahoo_tickers.csv.
Usage:  pip install requests   then   python yahoo_lookup.py
Run it on your own computer (needs internet access to Yahoo)."""
import csv, time, requests

PREFERRED = [".AS", ".DE", ".PA", ".MI", ".L", ".SW"]  # EUR lines first; change the order if you like
URL = "https://query2.finance.yahoo.com/v1/finance/search"
HEADERS = {"User-Agent": "Mozilla/5.0"}

def lookup(isin):
    for attempt in range(3):
        r = requests.get(URL, params={"q": isin, "quotesCount": 10, "newsCount": 0}, headers=HEADERS, timeout=15)
        if r.status_code == 429:
            time.sleep(5 * (attempt + 1)); continue
        r.raise_for_status()
        quotes = [q for q in r.json().get("quotes", []) if q.get("quoteType") in ("ETF", "MUTUALFUND", "EQUITY")]
        symbols = [q["symbol"] for q in quotes]
        for suffix in PREFERRED:
            for s in symbols:
                if s.endswith(suffix):
                    return s, ", ".join(symbols)
        return (symbols[0] if symbols else ""), ", ".join(symbols)
    return "", ""

isins = [l.strip() for l in open("isins.txt") if l.strip()]
with open("isin_yahoo_tickers.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["ISIN", "Yahoo ticker", "All Yahoo matches"])
    for isin in dict.fromkeys(isins):
        try:
            best, allm = lookup(isin)
        except Exception as e:
            best, allm = "", f"error: {e}"
        w.writerow([isin, best or "NOT FOUND", allm])
        print(isin, best or "NOT FOUND")
        time.sleep(1)
