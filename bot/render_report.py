"""Собирает из отчёта по игре reports/<дата>/<игра>/_src/report.md самодостаточный HTML с картинками внутри.

  python3 bot/render_report.py 2026-12-11      # все игры дня → reports/2026-12-11/<игра>/<игра>_2026-12-11.html
  python3 bot/render_report.py reports/2026-12-11/huuuge/_src/report.md

HTML — окончательный вид отчёта: открывается двойным щелчком, можно переслать одним файлом.
"""
import base64
import re
import sys
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
CSS = ("body{font:15px/1.5 system-ui,sans-serif;max-width:900px;margin:32px auto;padding:0 16px;color:#222}"
       "img{max-width:100%;border:1px solid #ddd;border-radius:6px;margin:6px 0 18px}h1{font-size:24px}"
       "h2{margin-top:32px;border-bottom:1px solid #eee}h3{margin-top:28px}code{background:#f4f4f4;padding:1px 4px}")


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
    game_dir = md_path.parent.parent
    out = game_dir / f"{game_dir.name}_{game_dir.parent.name}.html"
    out.write_text(f'<!DOCTYPE html><html lang="ru"><meta charset="utf-8"><title>{title}</title>'
                   f"<style>{CSS}</style><body>{markdown.markdown(md)}</body></html>", encoding="utf-8")
    return out


def main(args):
    for a in args:
        p = Path(a)
        paths = [p] if p.suffix == ".md" else sorted((ROOT / "reports" / a).glob("*/_src/report.md"))
        for m in paths:
            print(f"Сохранено: {render(m.resolve()).relative_to(ROOT)}")


if __name__ == "__main__":
    main(sys.argv[1:])
