#!/usr/bin/env python3
"""Build a single-file Geoje Aikwang School notice HTML."""

from __future__ import annotations

import argparse
import base64
import json
import mimetypes
from html import escape
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]


def data_uri(path: Path) -> str:
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    payload = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{payload}"


def replace(template: str, values: dict[str, str]) -> str:
    for key, value in values.items():
        template = template.replace("{{ " + key + " }}", value)
        template = template.replace("{{" + key + "}}", value)
    return template


def paragraph(text: str) -> str:
    return f'      <p class="editable" contenteditable="false">{escape(text)}</p>'


def render_table(block: dict[str, Any], class_name: str = "") -> str:
    title = escape(str(block.get("title", "")))
    columns = [escape(str(c)) for c in block.get("columns", [])]
    rows = block.get("rows", [])
    css_class = f" {class_name}" if class_name else ""
    parts = [f'      <div class="table-wrap{css_class}">']
    if title:
        parts.append(f'        <p class="table-title editable" contenteditable="false">{title}</p>')
    parts.append("        <table>")
    if columns:
        parts.append("          <thead><tr>" + "".join(f"<th>{c}</th>" for c in columns) + "</tr></thead>")
    parts.append("          <tbody>")
    for row in rows:
        cells = row if isinstance(row, list) else [row]
        parts.append(
            "            <tr>"
            + "".join(f'<td class="editable" contenteditable="false">{escape(str(c))}</td>' for c in cells)
            + "</tr>"
        )
    parts.append("          </tbody>")
    parts.append("        </table>")
    parts.append("      </div>")
    return "\n".join(parts)


def render_body(blocks: list[dict[str, Any]]) -> str:
    rendered: list[str] = []
    for block in blocks:
        kind = block.get("type", "paragraph")
        if kind == "paragraph":
            rendered.append(paragraph(str(block.get("text", ""))))
        elif kind == "heading":
            rendered.append(f'      <h2 class="editable" contenteditable="false">{escape(str(block.get("text", "")))}</h2>')
        elif kind == "list":
            items = block.get("items", [])
            rendered.append('      <ol class="notice-list">')
            for item in items:
                rendered.append(f'        <li class="editable" contenteditable="false">{escape(str(item))}</li>')
            rendered.append("      </ol>")
        elif kind == "table":
            rendered.append(render_table(block))
        elif kind == "note":
            rendered.append(f'      <div class="notice-note editable" contenteditable="false">{escape(str(block.get("text", "")))}</div>')
        elif kind == "page_break":
            rendered.append('      <div class="page-break" aria-hidden="true"></div>')
        else:
            rendered.append(paragraph(str(block.get("text", ""))))
    return "\n".join(rendered)


def render_reply(data: dict[str, Any]) -> str:
    if data.get("type") != "reply" and not data.get("reply"):
        return ""

    reply = data.get("reply", {})
    title = escape(str(reply.get("title", f"{data.get('title', '')} 회신서")))
    options = reply.get("options", [])
    fields = reply.get("fields", [])
    student_line = escape(str(reply.get("student_line", "")))
    recipient = escape(str(reply.get("recipient", f"{data.get('school_name', '거제애광학교')}장 귀하")))
    force_new_page = " force-new-page" if reply.get("force_new_page") else ""

    parts = [f'    <section class="reply-section{force_new_page}">']
    parts.append(f'      <h2 class="reply-title editable" contenteditable="false">{title}</h2>')
    if options:
        parts.append('      <div class="reply-options">')
        for option in options:
            parts.append(f'        <div class="reply-option editable" contenteditable="false">{escape(str(option))}</div>')
        parts.append("      </div>")
    if fields:
        rows = [[field.get("label", ""), field.get("value", "")] for field in fields]
        parts.append(render_table({"columns": ["항목", "내용"], "rows": rows}, "reply-fields"))
    if student_line:
        parts.append(f'      <p class="reply-student-line editable" contenteditable="false">{student_line}</p>')
    parts.append(f'      <p class="reply-recipient editable" contenteditable="false">{recipient}</p>')
    parts.append("    </section>")
    return "\n".join(parts)


def editor_script() -> str:
    return r"""
(function () {
  var editing = false;
  var initialized = false;
  var toggle = null;
  var save = null;
  var printButton = null;

  function setEditing(next) {
    editing = next;
    document.body.classList.toggle("editing", editing);
    document.querySelectorAll(".editable").forEach(function (node) {
      node.setAttribute("contenteditable", editing ? "true" : "false");
      node.setAttribute("spellcheck", "false");
    });
    if (toggle) {
      toggle.textContent = editing ? "수정 끝내기" : "수정하기";
    }
  }

  function toggleEditing() {
    setEditing(!editing);
  }

  function saveHtml() {
    setEditing(false);
    var clone = document.documentElement.cloneNode(true);
    clone.querySelectorAll(".editable").forEach(function (node) {
      node.setAttribute("contenteditable", "false");
    });
    clone.querySelector("body").classList.remove("editing");
    var html = "<!doctype html>\n" + clone.outerHTML;
    var blob = new Blob([html], { type: "text/html;charset=utf-8" });
    var a = document.createElement("a");
    var title = document.querySelector(".meta-title");
    var base = title ? title.textContent.trim().replace(/[\\/:*?\"<>|]+/g, "-") : "notice";
    a.href = URL.createObjectURL(blob);
    a.download = (base || "notice") + ".edited.html";
    document.body.appendChild(a);
    a.click();
    URL.revokeObjectURL(a.href);
    a.remove();
  }

  function printNotice() {
    setEditing(false);
    window.print();
  }

  function init() {
    if (initialized) {
      return;
    }
    initialized = true;
    toggle = document.querySelector("[data-edit-toggle]");
    save = document.querySelector("[data-save-html]");
    printButton = document.querySelector("[data-print]");

    if (toggle) {
      toggle.addEventListener("click", toggleEditing);
    }
    if (save) {
      save.addEventListener("click", saveHtml);
    }
    if (printButton) {
      printButton.addEventListener("click", printNotice);
    }
    setEditing(false);
    window.__geojeAikwangNoticeEditorReady = true;
  }

  window.geojeAikwangNoticeEditor = {
    setEditing: setEditing,
    toggleEditing: toggleEditing,
    saveHtml: saveHtml,
    printNotice: printNotice
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
}());
""".strip()


def build(data_path: Path, output_path: Path) -> Path:
    data = json.loads(data_path.read_text(encoding="utf-8"))
    template = (ROOT / "assets" / "templates" / "notice.html").read_text(encoding="utf-8")
    style = (ROOT / "assets" / "styles" / "notice.css").read_text(encoding="utf-8")

    department = str(data.get("department", ""))
    phone = str(data.get("phone", ""))
    school_name = str(data.get("school_name", "거제애광학교"))

    html = replace(
        template,
        {
            "style": style,
            "title": escape(str(data.get("title", "가정통신문"))),
            "school_mark_src": data_uri(ROOT / "assets" / "images" / "school-mark.jpg"),
            "education_mark_src": data_uri(ROOT / "assets" / "images" / "education-mark.jpg"),
            "department": escape(department),
            "phone": escape(phone),
            "body_html": render_body(data.get("body_blocks", [])),
            "date": escape(str(data.get("date", ""))),
            "principal": escape(str(data.get("principal", f"{school_name}장"))),
            "reply_html": render_reply(data),
            "editor_script": editor_script(),
        },
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html, encoding="utf-8", newline="\n")
    return output_path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", required=True, type=Path, help="Notice JSON data file")
    parser.add_argument("--output", default=Path("notice.single.html"), type=Path, help="Output HTML path")
    args = parser.parse_args()
    out = build(args.data, args.output)
    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
