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
  var fontFamily = null;
  var fontSize = null;
  var formatButtons = [];
  var deleteBlockButton = null;
  var savedRange = null;

  function editableAncestor(node) {
    while (node && node !== document) {
      if (node.nodeType === 1 && node.classList && node.classList.contains("editable")) {
        return node;
      }
      node = node.parentNode;
    }
    return null;
  }

  function selectionInsideEditable() {
    var selection = window.getSelection();
    if (!selection || selection.rangeCount === 0) {
      return false;
    }
    return Boolean(editableAncestor(selection.anchorNode) && editableAncestor(selection.focusNode));
  }

  function rememberSelection() {
    var selection = window.getSelection();
    if (!selection || selection.rangeCount === 0 || !selectionInsideEditable()) {
      return;
    }
    savedRange = selection.getRangeAt(0).cloneRange();
  }

  function restoreSelection() {
    if (!savedRange) {
      return false;
    }
    var selection = window.getSelection();
    selection.removeAllRanges();
    selection.addRange(savedRange);
    return true;
  }

  function normalizeLegacyFontTags(root) {
    root.querySelectorAll("font").forEach(function (font) {
      var span = document.createElement("span");
      var face = font.getAttribute("face");
      var color = font.getAttribute("color");
      var size = font.getAttribute("size");
      if (face) {
        span.style.fontFamily = face;
      }
      if (color) {
        span.style.color = color;
      }
      if (font.style.fontSize) {
        span.style.fontSize = font.style.fontSize;
      } else if (size === "7") {
        span.style.fontSize = "18pt";
      }
      while (font.firstChild) {
        span.appendChild(font.firstChild);
      }
      font.replaceWith(span);
    });
  }

  function convertFontSize(value) {
    document.querySelectorAll('.editable font[size="7"]').forEach(function (font) {
      font.style.fontSize = value;
      font.removeAttribute("size");
    });
  }

  function runCommand(command, value) {
    if (!editing) {
      return;
    }
    restoreSelection();
    document.execCommand(command, false, command === "fontSize" ? "7" : value || null);
    if (command === "fontSize" && value) {
      convertFontSize(value);
    }
    rememberSelection();
  }

  function selectedNode() {
    var selection = window.getSelection();
    if (selection && selection.rangeCount > 0 && selectionInsideEditable()) {
      return selection.anchorNode;
    }
    if (savedRange) {
      return savedRange.startContainer;
    }
    return document.activeElement;
  }

  function closestElement(node, selector) {
    if (!node) {
      return null;
    }
    if (node.nodeType !== 1) {
      node = node.parentNode;
    }
    if (!node || !node.closest) {
      return null;
    }
    return node.closest(selector);
  }

  function deletionTargetFrom(node) {
    var cell = closestElement(node, "td, th");
    var row = cell ? cell.closest("tbody tr") : null;
    if (row) {
      return row;
    }

    var listItem = closestElement(node, ".notice-list li");
    if (listItem) {
      return listItem;
    }

    return closestElement(
      node,
      ".notice-body p, .notice-body h2, .notice-body .notice-note, .reply-section .reply-option, .reply-section .reply-student-line"
    );
  }

  function removeEmptyList(listItem) {
    var list = listItem ? listItem.closest(".notice-list") : null;
    if (list && list.children.length === 0) {
      list.remove();
    }
  }

  function deleteSelectedBlock() {
    if (!editing) {
      return false;
    }
    restoreSelection();
    var target = deletionTargetFrom(selectedNode());
    if (!target) {
      return false;
    }
    var listItem = target.matches && target.matches(".notice-list li") ? target : null;
    target.remove();
    removeEmptyList(listItem);
    document.body.classList.add("compact-flow");
    savedRange = null;
    return true;
  }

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
    normalizeLegacyFontTags(clone);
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
    fontFamily = document.querySelector("[data-font-family]");
    fontSize = document.querySelector("[data-font-size]");
    formatButtons = Array.prototype.slice.call(document.querySelectorAll("[data-format]"));
    deleteBlockButton = document.querySelector("[data-delete-block]");

    if (toggle) {
      toggle.addEventListener("click", toggleEditing);
    }
    if (save) {
      save.addEventListener("click", saveHtml);
    }
    if (printButton) {
      printButton.addEventListener("click", printNotice);
    }
    if (fontFamily) {
      fontFamily.addEventListener("mousedown", rememberSelection);
      fontFamily.addEventListener("change", function () {
        if (fontFamily.value) {
          runCommand("fontName", fontFamily.value);
          fontFamily.value = "";
        }
      });
    }
    if (fontSize) {
      fontSize.addEventListener("mousedown", rememberSelection);
      fontSize.addEventListener("change", function () {
        if (fontSize.value) {
          runCommand("fontSize", fontSize.value);
          fontSize.value = "";
        }
      });
    }
    formatButtons.forEach(function (button) {
      button.addEventListener("mousedown", function (event) {
        event.preventDefault();
        rememberSelection();
      });
      button.addEventListener("click", function () {
        runCommand(button.getAttribute("data-format"));
      });
    });
    if (deleteBlockButton) {
      deleteBlockButton.addEventListener("mousedown", function (event) {
        event.preventDefault();
        rememberSelection();
      });
      deleteBlockButton.addEventListener("click", deleteSelectedBlock);
    }
    document.addEventListener("selectionchange", function () {
      if (editing) {
        rememberSelection();
      }
    });
    setEditing(false);
    window.__geojeAikwangNoticeEditorReady = true;
  }

  window.geojeAikwangNoticeEditor = {
    setEditing: setEditing,
    toggleEditing: toggleEditing,
    deleteSelectedBlock: deleteSelectedBlock,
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
