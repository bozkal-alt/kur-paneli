#!/usr/bin/env python3
"""Günlük kurları npm'deki @fawazahmed0/currency-api paketinden alır.

Kullanım:
  python scripts/update.py              eksik son günleri tamamlar
  python scripts/update.py --days 365   geçmişi de doldurur (90 günden eskisi haftalık)
Yalnızca Python standart kütüphanesini kullanır.
"""
import argparse
import io
import json
import tarfile
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data" / "rates.json"
URL = "https://registry.npmjs.org/@fawazahmed0/currency-api/-/currency-api-{v}.tgz"
MEMBER = "package/v1/currencies/try.min.json"
OUNCE_G = 31.1034768
CODES = {"USD": "usd", "EUR": "eur", "GBP": "gbp", "CHF": "chf"}


def fetch(day: date):
    """Bir günün TL karşılıklarını döndürür; o gün yayımlanmadıysa None."""
    url = URL.format(v=f"{day.year}.{day.month}.{day.day}")
    try:
        with urllib.request.urlopen(url, timeout=60) as r:
            raw = r.read()
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as t:
        rates = json.load(t.extractfile(MEMBER))["try"]
    row = {k: round(1 / rates[c], 4) for k, c in CODES.items()}
    row["XAU"] = round(1 / rates["xau"] / OUNCE_G, 2)  # gram altın (ons / 31,1035)
    if any(v <= 0 for v in row.values()):
        raise ValueError(f"{day}: geçersiz kur {row}")
    return row


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--days", type=int, default=7)
    days = p.parse_args().days
    old = json.loads(OUT.read_text("utf-8"))["rates"] if OUT.exists() else {}
    today = datetime.now(timezone.utc).date()
    wanted = [today - timedelta(n) for n in range(days + 1) if n <= 90 or n % 7 == 0]
    wanted = [d for d in wanted if d.isoformat() not in old]
    with ThreadPoolExecutor(6) as ex:
        new = {d.isoformat(): r for d, r in zip(wanted, ex.map(fetch, wanted)) if r}
    if not old and not new:
        raise SystemExit("Hiç veri alınamadı")
    if new:
        OUT.parent.mkdir(exist_ok=True)
        rates = dict(sorted({**old, **new}.items()))
        body = ",\n".join(f"  {json.dumps(k)}: {json.dumps(v)}" for k, v in rates.items())
        OUT.write_text('{"rates": {\n' + body + "\n}}\n", "utf-8")
    print(f"{len(new)} yeni gün, toplam {len(old) + len(new)}")


if __name__ == "__main__":
    main()
