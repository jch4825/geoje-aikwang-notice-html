---
name: geoje-aikwang-notice-html
description: Use when creating, editing, or exporting Geoje Aikwang School family notices, Korean school notices, A4 print notices, reply/return slips, single-file HTML notices, or notice PDFs.
---

# Geoje Aikwang Notice HTML/PDF

## Overview

Create Geoje Aikwang School family notices as A4-printable single-file HTML and, when possible, PDF. Keep layout decisions fixed: school mark on the left, `가 정 통 신 문` centered, Gyeongnam education mark on the right, title/department metadata below, body content, issue date, and `거제애광학교장`.

## Workflow

1. Collect or infer the notice data from the user's natural-language request.
2. If the user gives only sparse facts, draft the missing connective prose in a natural Korean school-notice voice before rendering.
3. Convert ambiguous content into structured data before rendering. For tables, show a Markdown table or JSON rows for review when the content is complex.
4. Use only two notice types:
   - `normal`: standard notice ending with issue date and `거제애광학교장`
   - `reply`: standard notice plus separator, reply table, and `거제애광학교장 귀하`
5. Write a JSON data file that matches the schema below.
6. Run `scripts/build_single_html.py --data <data.json> --output notice.single.html`.
7. Run `scripts/render_pdf.py --html notice.single.html --output notice.pdf`. If automatic PDF generation is unavailable, tell the user to open the HTML in a browser and print/save as PDF with A4 paper.

Generated HTML includes a beginner-friendly edit toolbar:

- `수정하기`: makes title, department, phone, date, body text, tables, and reply fields directly editable in the browser.
- `저장하기`: downloads a new edited single HTML file.
- `인쇄하기`: opens the browser print dialog.
- Hide the toolbar automatically in print.
- Show a screen-only red dashed `A4 1페이지 끝` guide at the first printed page boundary to help manual editing; hide it in print.
- Keep marks, borders, and structural layout non-editable unless the user explicitly asks to change the template.

## Writing Rules

- Treat the skill's main purpose as turning a short conversation into a complete, polite family notice.
- When facts are sparse, add ordinary school-notice prose: greeting, purpose, request for cooperation, closing thanks, and smooth transitions.
- Do not invent factual details such as dates, places, times, costs, departments, phone numbers, law names, student names, required items, or deadlines. Ask for them or use clear placeholders.
- Keep the tone warm, formal, and practical. Avoid marketing language, exaggerated praise, and casual chatty wording.
- Prefer this default flow for normal notices:
  1. Greeting or seasonal greeting
  2. Purpose of the notice
  3. Key details as paragraphs, list, or table
  4. Parent/guardian cooperation request
  5. Issue date and principal line
- For reply notices, explain what the guardian should return, then render the reply slip after the dashed separator.

Seasonal greeting examples to adapt:

| Season | Example |
|---|---|
| Spring | `따뜻한 봄기운이 느껴지는 계절입니다. 학부모님의 가정에 건강과 평안이 함께하시길 바랍니다.` |
| Summer | `무더위가 이어지는 계절입니다. 학부모님의 가정에 건강과 평안이 함께하시길 바랍니다.` |
| Autumn | `선선한 바람이 반가운 계절입니다. 학부모님의 가정에 건강과 평안이 함께하시길 바랍니다.` |
| Winter | `차가운 날씨가 이어지는 계절입니다. 학부모님의 가정에 건강과 평안이 함께하시길 바랍니다.` |
| Neutral | `안녕하십니까? 늘 학교 교육활동에 관심과 협조를 보내주시는 학부모님께 감사드립니다.` |

Useful closing sentences:

- `학부모님의 관심과 협조를 부탁드립니다.`
- `학생들이 안전하고 의미 있게 참여할 수 있도록 가정에서도 함께 지도해 주시기 바랍니다.`
- `궁금하신 사항은 담당 부서로 문의해 주시기 바랍니다.`

## Data Schema

Use this shape. Omit optional fields only when truly absent.

```json
{
  "type": "reply",
  "title": "2026. 장애청소년 진로직업박람회 신청 안내",
  "department": "진로교육부",
  "phone": "055-681-7526",
  "date": "2026년 5월 18일",
  "school_name": "거제애광학교",
  "body_blocks": [
    {"type": "paragraph", "text": "안녕하십니까?..."},
    {"type": "list", "items": ["사업명: ...", "일시: ..."]},
    {
      "type": "table",
      "title": "세부 일정",
      "columns": ["시간", "내용", "장소"],
      "rows": [["13:00", "도착", "복지관"]]
    }
  ],
  "reply": {
    "title": "2026. 장애청소년 진로직업박람회 참가 신청 여부",
    "options": ["신청함", "신청하지 않음"],
    "fields": [
      {"label": "체험 및 귀가 인솔자 연락처", "value": "010-"},
      {"label": "학생-인솔자 관계", "value": ""}
    ],
    "student_line": "(           )과정 (    )학년 (    )반   이름 (           )",
    "recipient": "거제애광학교장 귀하"
  }
}
```

Supported `body_blocks`:

| Type | Required fields | Notes |
|---|---|---|
| `paragraph` | `text` | Use for normal prose. Preserve paragraph intent, not arbitrary line breaks. |
| `heading` | `text` | Use sparingly for section titles. |
| `list` | `items` | Use for numbered or bullet-like notice details. |
| `table` | `columns`, `rows` | Use for schedules, costs, reply options, preparation lists. |
| `note` | `text` | Use for emphasized guidance. |
| `page_break` | none | Force the following content to a new printed page. |

## Layout Rules

- Target A4 print. Do not redesign the school form unless the user explicitly asks.
- Place `assets/images/school-mark.jpg` on the left and `assets/images/education-mark.jpg` on the right.
- Render the entire notice, including header, title row, body, footer, and reply slip, inside one visible outer form border.
- Keep the header and metadata rows attached to the outer form border; do not float them as separate cards.
- Center-align the actual title value cell, not only the `제목` label cell.
- In the `담당` value cell, place the department name above the phone number and center-align both lines.
- For short normal notices, keep the issue date and `거제애광학교장` near the lower part of the A4 form by letting body whitespace expand; do not add filler facts just to push the signature down.
- Keep title/department rows, reply sections, and signature blocks from splitting across pages.
- Long tables may split across pages only between rows; repeat table headers in print.
- Treat content crossing the screen-only `A4 1페이지 끝` guide as a warning that the notice is likely becoming a second printed page.
- For long reply notices, insert a `page_break` block before the reply only when the reply area would otherwise start awkwardly at the page bottom.
- For mobile viewing, keep A4 styling but allow wide tables to scroll horizontally.

## Privacy Rules

- Avoid sending unnecessary student names, phone numbers, addresses, disability details, or family details to external AI services.
- Prefer placeholders for personal fields in the generated notice.
- If the user provides sensitive data, include only what is necessary in the final local HTML/PDF.

## Scripts

- `scripts/build_single_html.py`: embeds the template, CSS, and mark images into one HTML file.
- `scripts/render_pdf.py`: attempts Playwright/Chromium PDF rendering; falls back with manual print instructions when unavailable.
