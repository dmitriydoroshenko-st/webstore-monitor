#!/usr/bin/env python3
"""Сводка по шопам: что снимается, что заблокировано, когда последний снимок.

Берёт карточки registry/shops/*.yaml и папки snapshots/<игра>/<страна>/<дата>/.
  python3 bot/status.py          # все шопы
  python3 bot/status.py --test   # только тестовый набор (in_test: true)
  python3 bot/status.py --plan   # план съёмки по странам (порядок — docs/capture-procedure.md)
"""
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
STATUS = {"active": "✅ снимается", "blocked": "⛔ заблокировано", "paused": "⏸ на паузе", "candidate": "• кандидат"}


def last_snapshots(slug):
    d = ROOT / "snapshots" / slug
    if not d.is_dir():
        return {}
    out = {}
    for c in sorted(p for p in d.iterdir() if p.is_dir()):
        dates = sorted(x.parent.name for x in c.glob("*/catalog.json"))
        if dates:
            out[c.name] = (dates[-1], len(dates))
    return out


CURRENCY = {"UA": "UAH (₴), Surfshark: Ukraine — Kyiv", "US": "USD ($), Surfshark: United States"}


def plan(rows):
    by_country = {}
    for s in rows:
        if s.get("status") != "active":
            continue
        for c in s.get("countries", []):
            by_country.setdefault(c, []).append(s)
    for c, shops in by_country.items():
        print(f"## {c} — {CURRENCY.get(c, '?')}")
        for i, s in enumerate(shops, 1):
            extra = f"; доп. страницы: {', '.join(s['extra_pages'])}" if s.get("extra_pages") else ""
            print(f"  {i}. {s['game']} — {s['url']} (вход: {s.get('login')}{extra})")
    skipped = [s for s in rows if s.get("status") != "active"]
    if skipped:
        print("## Не снимаем: " + "; ".join(f"{s['game']} ({s.get('status')})" for s in skipped))


def main(args):
    only_test = "--test" in args
    rows = []
    for f in sorted((ROOT / "registry" / "shops").glob("*.yaml")):
        s = yaml.safe_load(f.read_text(encoding="utf-8"))
        if only_test and not s.get("in_test"):
            continue
        rows.append(s)
    order = list(STATUS)
    rows.sort(key=lambda s: (order.index(s.get("status", "candidate")), s["game"]))
    if "--plan" in args:
        plan(rows)
        return
    for s in rows:
        snaps = last_snapshots(s["slug"])
        snap = ", ".join(f"{c}: {d} (всего {n})" for c, (d, n) in snaps.items()) or "снимков нет"
        test = "" if s.get("in_test") else " · вне теста"
        print(f"{STATUS.get(s.get('status'), s.get('status'))} — {s['game']}{test}")
        print(f"    вход: {s.get('login')}, аккаунт: {s.get('account')}, браузер: {s.get('browser')}, страны: {', '.join(s.get('countries', []))}")
        print(f"    последний снимок: {snap}")
        for b in s.get("blockers") or []:
            print(f"    ⚠ {b}")


if __name__ == "__main__":
    main(sys.argv[1:])
