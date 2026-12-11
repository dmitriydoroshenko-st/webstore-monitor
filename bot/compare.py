#!/usr/bin/env python3
"""Сравнение двух снимков вебшопа в едином формате (docs/snapshot-format.md) и отчёт по-русски.

Снимки лежат так: snapshots/<игра>/<страна>/<дата>/catalog.json
Сравниваются два последних снимка одной игры и одной страны.

Использование:
  python3 bot/compare.py --all                      # все игры и страны
  python3 bot/compare.py monopoly-bingo             # одна игра (все её страны)
  python3 bot/compare.py monopoly-bingo UA          # одна игра, одна страна
  python3 bot/compare.py old/catalog.json new/catalog.json
  python3 bot/compare.py --all --save               # + записать reports/<дата>/summary.md

--save пишет дневной отчёт reports/<дата последнего снимка>/summary.md: раздел «Итог» (заготовка — его
дописывает человек/Claude: что реально изменилось, что шум) и «Подробно» (вывод этого скрипта).
Если файл уже есть, «Итог» сохраняется, а «Подробно» перезаписывается.
По каждой игре с изменениями — заготовка reports/<дата>/<игра>/report.md (отчёт с картинками; готовый HTML — в «Reports for review/»).
"""
import json
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # карточки шопов нужны только для списка «не сняты»
    yaml = None

ROOT = Path(__file__).resolve().parent.parent
SNAP = ROOT / "snapshots"
REPORTS = ROOT / "reports"
DETAILS = "## Подробно (вывод compare.py)"

# Названия полей позиции — общие для всех игр (см. docs/snapshot-format.md).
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


def _sig_levels(it):
    """Признаки для сопоставления карточек без названия — от самого точного к грубому."""
    amt = (it.get("unit"), it.get("amount")) if it.get("amount") is not None else None
    cont = tuple(map(str, it.get("contents") or ())) or None
    return [json.dumps(it, sort_keys=True, ensure_ascii=False),  # карточка не изменилась
            amt and (amt, cont),                                     # та же награда и состав
            amt,                                                     # та же главная награда
            cont,                                                    # тот же состав
            it.get("price")]                                         # та же цена


def _pair_group(old, new, oi, nj, pair_of_new, used_old):
    """Сопоставить карточки old[oi] и new[nj]: сначала по содержимому (_sig_levels), остаток — по порядку."""
    for lvl in range(5):
        for j in nj:
            if j in pair_of_new:
                continue
            key = _sig_levels(new[j])[lvl]
            if key is None:
                continue
            for i in oi:
                if i not in used_old and _sig_levels(old[i])[lvl] == key:
                    pair_of_new[j] = i
                    used_old.add(i)
                    break
    rest = [i for i in oi if i not in used_old]
    for j in nj:
        if j not in pair_of_new and rest:
            i = rest.pop(0)
            pair_of_new[j] = i
            used_old.add(i)


def match_items(old, new):
    """Пары (старый, новый, позиция).
    Карточки с названием сопоставляются только с карточками того же названия; без названия — между собой.
    Внутри группы — по содержимому (_sig_levels), остаток — по порядку.
    Переименования не ищем: пропавшее название — «пропало», новое — «появилось» (решение Дмитрия 11.12.2026).
    Позиция — номер карточки в новом снимке (для пропавших — в старом)."""
    groups = {}
    for i, it in enumerate(old):
        groups.setdefault(it.get("name"), ([], []))[0].append(i)
    for j, it in enumerate(new):
        groups.setdefault(it.get("name"), ([], []))[1].append(j)
    pair_of_new, used_old = {}, set()
    for oi, nj in groups.values():
        _pair_group(old, new, oi, nj, pair_of_new, used_old)
    pairs = [(old[pair_of_new[j]] if j in pair_of_new else None, it, j + 1) for j, it in enumerate(new)]
    pairs += [(it, None, i + 1) for i, it in enumerate(old) if i not in used_old]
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
            lines.append(f"- ➕ Новый раздел «{title}»: {len(sn[sid]['items'])} поз.")
            continue
        if sid not in sn:
            lines.append(f"- ➖ Пропал раздел «{title}» (было {len(so[sid]['items'])} поз.)")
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


def run(args):
    """Возвращает список (игра, страна, дата нового снимка или None, текст, есть_изменения)."""
    if not args or args[0] == "--all":
        games = sorted(p for p in SNAP.iterdir() if p.is_dir() and not p.name.startswith("_"))
        country = None
    else:
        games = [SNAP / args[0]]
        country = args[1] if len(args) > 1 else None
    out = []
    for g in games:
        by_country = snapshots_of(g, country)
        if not by_country:
            out.append((g.name, None, None, f"### {g.name}\nСнимков нет.", False))
        for c, files in by_country.items():
            date = files[-1].parent.name
            if len(files) < 2:
                out.append((g.name, c, date, f"### {g.name} ({c})\nДля сравнения нужно минимум два снимка.", False))
            else:
                text = report(files[-2], files[-1])
                out.append((g.name, c, date, text, not text.endswith("Изменений нет.")))
    return out


def shops():
    if yaml is None:
        return []
    return [yaml.safe_load(f.read_text(encoding="utf-8")) for f in sorted((ROOT / "registry" / "shops").glob("*.yaml"))]


GAME_SUMMARY = "## Что изменилось"


def save_game_reports(raw, day, names):
    """Для каждой игры с изменениями за день — заготовка reports/<день>/<игра>/report.md.
    Раздел «Что изменилось» и вырезки карточек (в подпапку images/) делает Claude; потом
    bot/render_report.py собирает готовый HTML для людей в «Reports for review/<день>/<Игра> <ДД.ММ.ГГГГ>.html». Готовую заготовку не трогает."""
    by_game = {}
    for slug, c, date, text, changed in raw:
        if date and date[:10] == day and changed:
            by_game.setdefault(slug, []).append(c)
    d = day.split("-")
    for slug in by_game:
        src = REPORTS / day / slug
        path = src / "report.md"
        if path.exists():
            print(f"Уже есть, не трогаю: {path.relative_to(ROOT)}")
            continue
        (src / "images").mkdir(parents=True, exist_ok=True)
        game = names.get(slug, slug)
        head = "\n".join([f"# {game} — изменения {d[2]}.{d[1]}.{d[0]}", "",
                          GAME_SUMMARY, "",
                          "<!-- Пишет Claude по правилам docs/report-rules.md (только то, что видно на странице; без аккаунтов, VPN, метода и догадок). "
                          "По каждому изменению — текст (цены обеих стран) и картинка из подпапки images/ "
                          "(чёткая вырезка карточки «стало», при наличии — «было»; скриншоты снимков — snapshots/<игра>/<страна>/<дата>/screens/). "
                          "Подробный вывод compare.py сюда не копировать — он в summary.md. -->", ""])
        path.write_text(head.rstrip() + "\n", encoding="utf-8")
        print(f"Сохранено: {path.relative_to(ROOT)}")


def save(results):
    dates = [r[2] for r in results if r[2]]
    if not dates:
        print("Нечего сохранять: снимков нет.")
        return
    day = max(dates)[:10]
    names = {s["slug"]: s["game"] for s in shops()}
    raw = results
    results = [(names.get(r[0], r[0]),) + tuple(r[1:]) for r in results]
    today = [r for r in results if r[2] and r[2][:10] == day]
    changed = [f"{r[0]} ({r[1]})" for r in today if r[4]]
    same = [f"{r[0]} ({r[1]})" for r in today if not r[4] and "минимум два" not in r[3]]
    first = [f"{r[0]} ({r[1]})" for r in today if "минимум два" in r[3]]
    shot = {r[0] for r in today}
    missed = []
    for s in shops():
        if s.get("game") not in shot and (s.get("in_test") or s.get("status") == "active"):
            why = "; ".join(s.get("blockers") or []) or s.get("status", "")
            missed.append(f"{s['game']} — {why[:90]}")
    d = day.split("-")
    path = REPORTS / day / "summary.md"
    summary_auto = ["## Итог", "",
                    "<!-- Пишет Claude после чтения раздела «Подробно»: что реально изменилось по каждой игре "
                    "и стране, что — шум метода. Затем отчёт по игре reports/<дата>/<игра>/ (с картинками) и строка в reports/history/<игра>.md. -->", "",
                    f"- Есть изменения: {', '.join(changed) or '—'}",
                    f"- Без изменений: {', '.join(same) or '—'}"]
    if first:
        summary_auto.append(f"- Первый снимок (сравнивать не с чем): {', '.join(first)}")
    summary_auto.append(f"- Не сняты: {'; '.join(missed) or '—'}")
    if path.exists():
        old = path.read_text(encoding="utf-8")
        head = old.split(DETAILS)[0].rstrip()
    else:
        head = "\n".join([f"# Вебшопы — {d[2]}.{d[1]}.{d[0]}", ""] + summary_auto)
    body = "\n\n".join(r[3] for r in today)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(head + "\n\n" + DETAILS + "\n\n" + body.replace("\n### ", "\n#### ").replace("### ", "#### ", 1) + "\n",
                    encoding="utf-8")
    print(f"Сохранено: {path.relative_to(ROOT)}")
    save_game_reports(raw, day, names)


def main(args):
    if len(args) == 2 and all(a.endswith(".json") for a in args):
        print(report(*args))
        return
    do_save = "--save" in args
    args = [a for a in args if a != "--save"]
    results = run(args)
    for r in results:
        print(r[3] + "\n")
    if do_save:
        save(results)


if __name__ == "__main__":
    main(sys.argv[1:])
