"""Compile the 17 chapters into a self-contained, read-only study page."""
from __future__ import annotations

import base64
import json
import re
import sys
from pathlib import Path

from markdown_it import MarkdownIt
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import PythonLexer

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CHAPTERS = sorted(ROOT.glob("s[01][0-9]_*"))
MD = MarkdownIt("commonmark", {"html": False}).enable(["table", "strikethrough"])
LEXER = PythonLexer()
FORMAT = HtmlFormatter(nowrap=True)


def render_notes(folder: Path) -> str:
    """Adapt repository links and embed each chapter's own diagrams."""
    source = (folder / "README.md").read_text(encoding="utf-8")
    source = "\n".join(source.splitlines()[3:])
    body = MD.render(source)
    for chapter in CHAPTERS:
        body = body.replace(f'href="../{chapter.name}/"', f'href="#{chapter.name[:3]}/read"')
    for image in folder.glob("images/*.svg"):
        data = base64.b64encode(image.read_bytes()).decode("ascii")
        body = body.replace(f'src="images/{image.name}"', f'src="data:image/svg+xml;base64,{data}"')
    if re.search(r'(?:src|href)="(?!#s\d\d/read|data:image/svg\+xml;)', body):
        raise ValueError(f"{folder.name}: unexpected reference in reader")
    return body.replace("<table>", '<div class="table"><table>').replace("</table>", "</table></div>")


def attach_code(lesson: dict, folder: Path) -> None:
    """Find the function that anchors the chapter's source viewer."""
    pattern = re.compile(r"^\s*(?:(?:async )?def |class )?" + re.escape(lesson["entry"]) + r"(?:\(|:| =)")
    files = [folder / "code.py"]
    lesson["files"] = []
    for path in files:
        source = path.read_text(encoding="utf-8")
        lines = source.splitlines()
        hit = next((i for i, line in enumerate(lines) if pattern.match(line)), None)
        if hit is not None and "focus" not in lesson:
            lesson["focus"] = [len(lesson["files"]), hit]
            lesson["ref"] = f"{path.relative_to(ROOT).as_posix()}#L{hit + 1}"
        code = highlight(source, LEXER, FORMAT).rstrip("\n")
        lesson["files"].append({"name": path.name, "html": code})
    if "focus" not in lesson:
        raise ValueError(f"Missing code entry in {folder.name}")


def compile_book() -> str:
    lessons = json.loads((HERE / "lessons.json").read_text(encoding="utf-8"))
    if not len(CHAPTERS) == len(lessons) == 17:
        raise ValueError("Expected 17 chapters")
    for i, (lesson, folder) in enumerate(zip(lessons, CHAPTERS), 1):
        if folder.name[:3] != lesson["id"] or lesson["id"] != f"s{i:02d}":
            raise ValueError(f"Lesson order mismatch at {folder}")
        if len(lesson["steps"]) != 4 or lesson["quiz"][3] not in (0, 1):
            raise ValueError(f"Malformed lesson at {folder}")
        lesson["notes"] = render_notes(folder)
        attach_code(lesson, folder)
    payload = json.dumps(lessons, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    template = (HERE / "template.html").read_text(encoding="utf-8")
    logo = base64.b64encode((ROOT / "assets/logo.svg").read_bytes()).decode("ascii")
    template = template.replace("__LOGO__", "data:image/svg+xml;base64," + logo)
    license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
    return template.replace("__LICENSE__", license_text).replace("__LESSONS__", payload)


if __name__ == "__main__":
    target = Path(sys.argv[1] if len(sys.argv) > 1 else "SparkLens.html")
    target.write_text(compile_book(), encoding="utf-8")
    print(f"Built {target} · 17 lessons · {target.stat().st_size:,} bytes")
