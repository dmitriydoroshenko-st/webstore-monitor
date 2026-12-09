#!/usr/bin/env python3
"""Сравнение двух снимков вебшопа и отчёт об изменениях (по-русски, Markdown).

Использование:
  python3 bot/compare.py snapshots/monopoly-go            # два последних снимка в папке (одна страна)
  python3 bot/compare.py old.json new.json                # два конкретных файла
  python3 bot/compare.py --all                            # все игры в snapshots/

Снимки называются <ДАТА>_<СТРАНА>.json. Сравниваются снимки одной страны.
"""
import json
import sys
from pathlib import Path

# Поля, которые меняются сами по себе и изменением магазина не являются.
IGNORE = {"date", "note", "catalog_source", "login", "account", "ends_in", "tycoon_pass"}
# Поля, по которым узнаём «тот же» элемент списка, если порядок поменялся.
ID_KEYS = ("id", "name", "title", "label")

SECTION_NAMES = {
    "special_bundles": "Спецнаборы", "rolls": "Кубики (Rolls)", "money": "Деньги (Money)",
    "free_gift": "Бесплатный подарок", "first_time_offers": "Офферы первой покупки",
    "web_exclusive_offers": "Веб-эксклюзивные офферы", "cash_bundles": "Пакеты Cash",
    "gem_bundles": "Пакеты Gems", "loyalty": "Программа лояльности", "currency": "Валюта",
    "benefits_rewards_for_loyalty_points": "Награды за очки лояльности",
    "featured_offers": "Офферы на главной", "daily_gift": "Ежедневный подарок", "offer_trail": "Цепочка офферов",
    "chip_bundles": "Пакеты фишек", "webstore_bonuses": "Бонусы вебстора", "payment_methods_on_login_page": "Способы оплаты",
}


def fmt(v):
    if isinstance(v, dict):
        return ", ".join(f"{k}: {fmt(x)}" for k, x in v.items() if k not in IGNORE)
    if isinstance(v, list):
        return "[" + ", ".join(fmt(x) for x in v) + "]"
    if isinstance(v, bool):
        return "есть" if v else "нет"
    return str(v)


def item_key(item, idx):
    if isinstance(item, dict):
        for k in ID_KEYS:
            if k in item:
                return f"{k}={item[k]}"
    return None


def diff(old, new, path, out):
    if isinstance(old, dict) and isinstance(new, dict):
        for k in sorted(set(old) | set(new), key=lambda x: (list(new) + list(old)).index(x)):
            if k in IGNORE:
                continue
            p = path + [k]
            if k not in old:
                out.append(("added", p, None, new[k]))
            elif k not in new:
                out.append(("removed", p, old[k], None))
            else:
                diff(old[k], new[k], p, out)
    elif isinstance(old, list) and isinstance(new, list) and (
            any(isinstance(x, dict) for x in old + new)):
        keys_old = [item_key(x, i) for i, x in enumerate(old)]
        keys_new = [item_key(x, i) for i, x in enumerate(new)]
        # Ключ по имени есть и он уникален → сопоставляем по нему, иначе по позиции.
        if all(keys_old) and all(keys_new) and len(set(keys_old)) == len(old) and len(set(keys_new)) == len(new):
            mo = dict(zip(keys_old, old))
            mn = dict(zip(keys_new, new))
            for k in keys_new:
                if k not in mo:
                    out.append(("added", path + [f"#{k}"], None, mn[k]))
                else:
                    diff(mo[k], mn[k], path + [f"#{k}"], out)
            for k in keys_old:
                if k not in mn:
                    out.append(("removed", path + [f"#{k}"], mo[k], None))
        else:
            for i in range(max(len(old), len(new))):
                p = path + [f"#{i + 1}"]
                if i >= len(old):
                    out.append(("added", p, None, new[i]))
                elif i >= len(new):
                    out.append(("removed", p, old[i], None))
                else:
                    diff(old[i], new[i], p, out)
    elif old != new:
        out.append(("changed", path, old, new))


def path_str(p):
    parts = []
    for i, x in enumerate(p):
        if i == 0:
            parts.append(SECTION_NAMES.get(x, x))
        elif str(x).startswith("#"):
            parts.append(f"позиция {x[1:]}" if x[1:].isdigit() else x[1:].split("=", 1)[-1])
        else:
            parts.append(str(x))
    return " → ".join(parts)


def report(old_path, new_path):
    old = json.loads(Path(old_path).read_text(encoding="utf-8"))
    new = json.loads(Path(new_path).read_text(encoding="utf-8"))
    changes = []
    diff(old, new, [], changes)
    game = new.get("game", Path(new_path).parent.name)
    head = f"### {game} — {old.get('date', Path(old_path).stem)} → {new.get('date', Path(new_path).stem)}"
    if not changes:
        return head + "\nИзменений нет."
    lines = [head, f"Изменений: {len(changes)}"]
    sign = {"added": "➕ Появилось", "removed": "➖ Пропало", "changed": "✏️ Изменилось"}
    for kind, p, a, b in changes:
        if kind == "changed":
            lines.append(f"- {sign[kind]}: {path_str(p)}: {fmt(a)} → {fmt(b)}")
        elif kind == "added":
            lines.append(f"- {sign[kind]}: {path_str(p)}: {fmt(b)}")
        else:
            lines.append(f"- {sign[kind]}: {path_str(p)}: {fmt(a)}")
    return "\n".join(lines)


def latest_pairs(folder):
    files = sorted(Path(folder).glob("*.json"))
    by_country = {}
    for f in files:
        country = f.stem.split("_", 1)[1] if "_" in f.stem else ""
        by_country.setdefault(country, []).append(f)
    return [(fs[-2], fs[-1]) for fs in by_country.values() if len(fs) >= 2]


def main(args):
    if len(args) == 2 and all(a.endswith(".json") for a in args):
        print(report(*args))
        return
    folders = [args[0]] if args and args[0] != "--all" else sorted(
        p for p in (Path(__file__).resolve().parent.parent / "snapshots").iterdir() if p.is_dir())
    for folder in folders:
        pairs = latest_pairs(folder)
        if not pairs:
            print(f"### {Path(folder).name}\nДля сравнения нужно минимум два снимка одной страны.\n")
        for a, b in pairs:
            print(report(a, b) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
