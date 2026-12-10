#!/usr/bin/env python3
"""Сравнение двух снимков вебшопа в едином формате (bot/snapshot-format.md) и отчёт по-русски.

Снимки лежат так: snapshots/<игра>/<страна>/<дата>/catalog.json
Сравниваются два последних снимка одной игры и одной страны.

Использование:
  python3 bot/compare.py --all                      # все игры и страны
  python3 bot/compare.py monopoly-bingo             # одна игра (все её страны)
  python3 bot/compare.py monopoly-bingo UA          # одна игра, одна страна
  python3 bot/compare.py old/catalog.json new/catalog.json
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SNAP = ROOT / "snapshots"

# Названия полей позиции — общие для всех игр (см. bot/snapshot-format.md).
FIELDS = {
    "name": "название", "label": "ярлык", "amount": "количество", "unit": "ед.", "old_amount": "было без бонуса",
    "bonus": "бонус", "price": "цена", "old_price": "старая цена", "discount": "скидка", "contents": "состав",
    "badges": "бейджи", "limit": "лимит", "loyalty_points": "очки лояльности",
}
SIGN = {"added": "➕ Появилось", "removed": "➖ Пропало"}


def fmt(v):
    if isinstance(v, dict):
        return ", ".join(f"{FIELDS.get(k, k)}: {fmt(x)}" for k, x in v.items())
    if isinstance(v, list):
        return "[" + ", ".join(fmt(x) for x in v) + "]"
    if isinstance(v, bool):
        return "да" if v else "нет"
    return str(v)


def item_title(it, pos):
    return it.get("name") or it.get("label") or f"позиция {pos}"


def match_items(old, new):
    """Пары (старый, новый, позиция). По названию — если названия есть у всех, уникальны
    и хотя бы половина совпадает; иначе по порядку (переименовали всё или названий нет)."""
    no = [it.get("name") for it in old]
    nn = [it.get("name") for it in new]
    common = set(no) & set(nn) - {None}
    by_name = (all(no) and all(nn) and len(set(no)) == len(no) and len(set(nn)) == len(nn)
               and len(common) * 2 >= max(len(old), len(new), 1))
    pairs = []
    if by_name:
        mo = {it["name"]: it for it in old}
        for i, it in enumerate(new, 1):
            pairs.append((mo.get(it["name"]), it, i))
        for i, it in enumerate(old, 1):
            if it["name"] not in set(nn):
                pairs.append((it, None, i))
    else:
        for i in range(max(len(old), len(new))):
            pairs.append((old[i] if i < len(old) else None, new[i] if i < len(new) else None, i + 1))
    return pairs


def item_changes(a, b):
    parts = []
    for k in list(dict.fromkeys(list(b) + list(a))):
        if k == "extra":
            ea, eb = a.get("extra", {}), b.get("extra", {})
            for ek in list(dict.fromkeys(list(eb) + list(ea))):
                if ea.get(ek) != eb.get(ek):
                    parts.append(change_str(ek, ea.get(ek), eb.get(ek)))
            continue
        if a.get(k) != b.get(k):
            parts.append(change_str(FIELDS.get(k, k), a.get(k), b.get(k)))
    return parts


def change_str(field, x, y):
    if x is None:
        return f"+{field}: {fmt(y)}"
    if y is None:
        return f"−{field} (было {fmt(x)})"
    return f"{field}: {fmt(x)} → {fmt(y)}"


def report(old_path, new_path):
    old = json.loads(Path(old_path).read_text(encoding="utf-8"))
    new = json.loads(Path(new_path).read_text(encoding="utf-8"))
    m_old, m_new = old["meta"], new["meta"]
    head = f"### {m_new['game']} ({m_new['country']}) — {m_old['date']} → {m_new['date']}"
    lines = []

    if m_old.get("currency") != m_new.get("currency"):
        lines.append(f"- ✏️ Валюта: {m_old.get('currency')} → {m_new.get('currency')}")

    io, inew = old.get("info", {}), new.get("info", {})
    for k in list(dict.fromkeys(list(inew) + list(io))):
        if io.get(k) != inew.get(k):
            if k not in io:
                lines.append(f"- {SIGN['added']}: {k}: {fmt(inew[k])}")
            elif k not in inew:
                lines.append(f"- {SIGN['removed']}: {k} (было {fmt(io[k])})")
            else:
                lines.append(f"- ✏️ {k}: {fmt(io[k])} → {fmt(inew[k])}")

    so = {s["id"]: s for s in old.get("sections", [])}
    sn = {s["id"]: s for s in new.get("sections", [])}
    for sid in list(dict.fromkeys(list(sn) + list(so))):
        title = (sn.get(sid) or so.get(sid))["title"]
        if sid not in so:
            lines.append(f"- {SIGN['added']} раздел «{title}»: {len(sn[sid]['items'])} поз.")
            continue
        if sid not in sn:
            lines.append(f"- {SIGN['removed']} раздел «{title}» (было {len(so[sid]['items'])} поз.)")
            continue
        for a, b, pos in match_items(so[sid]["items"], sn[sid]["items"]):
            if a is None:
                lines.append(f"- {SIGN['added']}: {title} → {item_title(b, pos)}: {fmt(b)}")
            elif b is None:
                lines.append(f"- {SIGN['removed']}: {title} → {item_title(a, pos)} (было {fmt(a)})")
            else:
                parts = item_changes(a, b)
                if parts:
                    lines.append(f"- ✏️ {title} → {item_title(b, pos)}: " + "; ".join(parts))

    if not lines:
        return head + "\nИзменений нет."
    return "\n".join([head, f"Изменений: {len(lines)}"] + lines)


def snapshots_of(game_dir, country=None):
    """{страна: [catalog.json по датам]}"""
    out = {}
    for cdir in sorted(p for p in Path(game_dir).iterdir() if p.is_dir()):
        if country and cdir.name != country:
            continue
        files = sorted(cdir.glob("*/catalog.json"))
        if files:
            out[cdir.name] = files
    return out


def main(args):
    if len(args) == 2 and all(a.endswith(".json") for a in args):
        print(report(*args))
        return
    if not args or args[0] == "--all":
        games = sorted(p for p in SNAP.iterdir() if p.is_dir() and not p.name.startswith("_"))
        country = None
    else:
        games = [SNAP / args[0]]
        country = args[1] if len(args) > 1 else None
    for g in games:
        by_country = snapshots_of(g, country)
        if not by_country:
            print(f"### {g.name}\nСнимков нет.\n")
        for c, files in by_country.items():
            if len(files) < 2:
                print(f"### {g.name} ({c})\nДля сравнения нужно минимум два снимка.\n")
            else:
                print(report(files[-2], files[-1]) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
