# -*- coding: utf-8 -*-
"""Сравнить несколько цен сайта с ответом WB API (если доступен)."""
from __future__ import annotations

import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JS = ROOT / "js"
DEST = -1257786
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
SAMPLE = 12


def load_products():
    raw = (JS / "products.data.js").read_text(encoding="utf-8")
    raw = re.sub(r"/\*.*?\*/", "", raw, flags=re.S)
    raw = raw.replace("const PRODUCTS_DATA = ", "", 1).rstrip().rstrip(";")
    return json.loads(raw)


def fetch(ids):
    nm = ";".join(str(i) for i in ids)
    url = f"https://card.wb.ru/cards/v2/detail?appType=1&curr=rub&dest={DEST}&nm={nm}"
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": UA,
            "Accept": "application/json",
            "Referer": "https://www.wildberries.ru/",
            "Origin": "https://www.wildberries.ru",
        },
    )
    with urllib.request.urlopen(req, timeout=40) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    out = {}
    for p in data.get("data", {}).get("products") or []:
        sz = (p.get("sizes") or [{}])[0].get("price") or {}
        price = round((sz.get("product") or p.get("salePriceU") or 0) / 100)
        basic = round((sz.get("basic") or p.get("priceU") or 0) / 100)
        out[str(p["id"])] = price or basic or 0
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    data = load_products()
    products = data["products"]
    sample = products[:SAMPLE]
    ids = [int(p.get("wbId") or p["id"]) for p in sample]
    print(f"syncedAt в файле: {data.get('syncedAt')}")
    print(f"Проверяю {len(ids)} позиций…")
    try:
        live = fetch(ids)
    except Exception as e:
        print(f"WB недоступен: {e}")
        print("Запустите обновить-цены.bat вне Cursor (нужен IP России).")
        raise SystemExit(2)

    diffs = 0
    for p in sample:
        wid = str(p.get("wbId") or p["id"])
        site_wb = int(p.get("price") or 0)
        live_wb = int(live.get(wid) or 0)
        site_retail = round(site_wb * 0.85)
        mark = "OK" if site_wb == live_wb else "DIFF"
        if site_wb != live_wb:
            diffs += 1
        print(
            f"{mark} {wid}: файл WB={site_wb} / live WB={live_wb} / сайт −15%={site_retail} | {p['name'][:48]}"
        )
    print(f"Расхождений в выборке: {diffs}/{len(sample)}")
    raise SystemExit(1 if diffs else 0)


if __name__ == "__main__":
    main()
