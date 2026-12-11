"""Собирает из отчёта по игре reports/<дата>/<игра>/report.md самодостаточный HTML с картинками внутри
и кладёт его в папку для людей: «Reports for review/<дата>/<Игра> <ДД.ММ.ГГГГ>.html» (только готовые отчёты по играм).

  python3 bot/render_report.py 2026-12-11      # все игры дня
  python3 bot/render_report.py reports/2026-12-11/huuuge/report.md

HTML — окончательный вид отчёта: открывается двойным щелчком, можно переслать одним файлом.
"""
import base64
import re
import sys
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
VIEW = ROOT / "Reports for review"  # папка для людей: только готовые HTML-отчёты по играм
CSS = ("body{font:15px/1.5 system-ui,sans-serif;max-width:900px;margin:32px auto;padding:0 16px;color:#222}"
       "img{max-width:100%;border:1px solid #ddd;border-radius:6px;margin:6px 0 18px}h1{font-size:24px}"
       "h2{margin-top:32px;border-bottom:1px solid #eee}h3{margin-top:28px}table{border-collapse:collapse;margin:8px 0 18px;font-size:14px}th,td{border:1px solid #ddd;padding:4px 8px;text-align:left;vertical-align:top}th{background:#f6f6f6}code{background:#f4f4f4;padding:1px 4px}")


def render(md_path: Path) -> Path:
    md = re.sub(r"<!--.*?-->", "", md_path.read_text(encoding="utf-8"), flags=re.S)

    def embed(m):
        img = (md_path.parent / m.group(2)).resolve()
        if not img.exists():
            return m.group(0)
        kind = "jpeg" if img.suffix.lower() in (".jpg", ".jpeg") else "png"
        return f"![{m.group(1)}](data:image/{kind};base64,{base64.b64encode(img.read_bytes()).decode()})"

    md = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", embed, md)
    title = md.lstrip().split("\n", 1)[0].lstrip("# ").strip()
    slug, day = md_path.parent.name, md_path.parent.parent.name
    name = slug
    card = ROOT / "registry" / "shops" / f"{slug}.yaml"
    if card.exists():
        m = re.search(r"^game:\s*(.+)$", card.read_text(encoding="utf-8"), re.M)
        name = m.group(1).strip() if m else slug
    y, mo, d = day.split("-")
    out = VIEW / day / f"{name} {d}.{mo}.{y}.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(f'<!DOCTYPE html><html lang="ru"><meta charset="utf-8"><title>{title}</title>'
                   f"<style>{CSS}</style><body>{markdown.markdown(md, extensions=['tables'])}</body></html>", encoding="utf-8")
    return out


def main(args):
    for a in args:
        p = Path(a)
        paths = [p] if p.suffix == ".md" else sorted((ROOT / "reports" / a).glob("*/report.md"))
        for m in paths:
            print(f"Сохранено: {render(m.resolve()).relative_to(ROOT)}")


if __name__ == "__main__":
    main(sys.argv[1:])
