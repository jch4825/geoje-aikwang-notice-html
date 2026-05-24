# geoje-aikwang-notice-html

Codex skill for creating Geoje Aikwang School family notices as A4-printable single-file HTML, with optional PDF rendering when Playwright/Chromium is available.

## What It Creates

- Standard Geoje Aikwang School family notices
- Reply/return-slip notices
- Single-file HTML with embedded CSS and mark images
- Browser-editable notices with `수정하기`, `저장하기`, and `인쇄하기`
- A4 print layout with a screen-only first-page guide

## Install For Codex

Clone this repository into your Codex skills directory:

```powershell
git clone https://github.com/jch4825/geoje-aikwang-notice-html.git "$env:USERPROFILE\.codex\skills\geoje-aikwang-notice-html"
```

Then restart Codex or start a new session so the skill list refreshes.

## Basic Usage

Create a notice data file:

```json
{
  "type": "normal",
  "title": "부처님 오신 날 대체공휴일 휴업 안내",
  "department": "교무부",
  "phone": "055-681-7526",
  "date": "2026년 5월 21일",
  "school_name": "거제애광학교",
  "body_blocks": [
    {
      "type": "paragraph",
      "text": "안녕하십니까? 늘 학교 교육활동에 관심과 협조를 보내주시는 학부모님께 감사드립니다."
    }
  ]
}
```

Build the single HTML:

```powershell
python scripts\build_single_html.py --data notice.json --output notice.single.html
```

Try PDF rendering:

```powershell
python scripts\render_pdf.py --html notice.single.html --output notice.pdf
```

If PDF rendering is unavailable, open the HTML in a browser and print/save as PDF with A4 paper.

## Layout Notes

- School mark appears on the left.
- Gyeongnam education mark appears on the right.
- The whole notice sits inside one visible form border.
- The title cell is centered.
- The department cell places department name above phone number.
- For short notices, the issue date and `거제애광학교장` stay near the lower part of the A4 form.
