---
name: geoje-aikwang-notice-html
description: Use when creating, editing, or exporting Geoje Aikwang School family notices, Korean school notices, A4 print notices, reply/return slips, single-file HTML notices, or notice PDFs.
---

# Geoje Aikwang Notice HTML/PDF

Create Geoje Aikwang School family notices as A4-printable single-file HTML and, when possible, PDF. Keep the school form fixed: school mark, centered `가 정 통 신 문`, education mark, title/department row, body, issue date, and `거제애광학교장`.

## Minimum Requirement

Generating new HTML/PDF requires Python available as `python`. Existing generated HTML files can still be opened, edited, and printed without Python.

## Workflow

1. Collect or infer notice data from the user's request.
2. Draft missing connective prose in a formal Korean school-notice voice when facts are sparse.
3. Structure ambiguous content before rendering; show Markdown table or JSON rows for review when table content is complex.
4. Use only `normal` or `reply`.
   - `normal`: standard notice ending with issue date and `거제애광학교장`
   - `reply`: standard notice plus reply slip ending with `거제애광학교장 귀하`
5. Write a JSON data file, then run:
   - `scripts/build_single_html.py --data <data.json> --output notice.single.html`
   - `scripts/render_pdf.py --html notice.single.html --output notice.pdf`
6. If PDF rendering is unavailable, tell the user to open the HTML and print/save as PDF with A4 paper.

## Writing Rules

- Turn a short conversation into a complete, polite family notice.
- Begin the body with a brief natural Korean school-notice greeting; use neutral appreciation when no season is relevant.
- Do not invent factual details: dates, places, times, costs, departments, phone numbers, law names, student names, required items, or deadlines. Ask or use clear placeholders.
- Keep tone warm, formal, and practical. Avoid marketing language and casual wording.
- Prefer this normal flow: greeting, purpose, key details, parent/guardian cooperation request, issue date/principal.
- For reply notices, explain what guardians should return before rendering the reply slip.

## Data Shape

Use this compact schema. Omit optional fields only when truly absent.

```json
{
  "type": "normal|reply",
  "title": "",
  "department": "",
  "phone": "",
  "date": "",
  "school_name": "거제애광학교",
  "body_blocks": [],
  "reply": {}
}
```

Supported `body_blocks`: `paragraph`, `heading`, `list`, `table`, `note`, `page_break`.

For detailed examples, use `references/sample-reply-notice.json`.

## HTML Editing

Generated HTML includes screen-only controls: `수정하기`, `저장하기`, `인쇄하기`, font family, font size, bold, italic, underline, and `줄 삭제`.

- Hide toolbar and the red `A4 1페이지 끝` guide in print.
- Keep marks, borders, and structural layout non-editable unless explicitly asked.
- `줄 삭제` may remove current body paragraph, heading, note, list item, reply option/student line, or current table body row.
- `줄 삭제` must not remove title, department, phone, date, principal, header marks, or table header rows.
- Do not add image insertion unless explicitly requested.

## Layout Rules

- Target A4 print. Do not redesign the school form unless explicitly asked.
- Use `assets/images/school-mark.jpg` on the left and `assets/images/education-mark.jpg` on the right.
- Render the top header as a three-column bordered row: school mark cell, centered `가 정 통 신 문`, education mark cell.
- Render the entire notice, including reply slip, inside one visible outer form border.
- Keep 15px empty inner space at the bottom of the outer form border.
- Keep header and metadata rows attached to the outer form border; do not float them as separate cards.
- Center-align the title value cell. In the `담당` value cell, stack department above phone and center both.
- For short normal notices, keep issue date and `거제애광학교장` near the lower A4 area by expanding body whitespace. After `줄 삭제`, switch to compact flow so lower content moves upward.
- Keep title/department rows, reply sections, and signature blocks from splitting across pages.
- Long tables may split only between rows; repeat table headers in print.
- If content crosses the screen-only A4 guide, warn that it likely becomes a second printed page.
- For long reply notices, insert `page_break` before reply only when the reply would start awkwardly near the page bottom.
- On mobile, keep A4 styling but allow wide tables to scroll horizontally.

## Privacy

- Avoid unnecessary student names, phone numbers, addresses, disability details, or family details.
- Prefer placeholders for personal fields.
- If sensitive data is provided, include only what is necessary in the local HTML/PDF.
