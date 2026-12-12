"""Make PDF copies of the documents (needs the markdown and playwright packages)."""
from pathlib import Path

import markdown
from playwright.sync_api import sync_playwright

DOCS = Path("docs").resolve()
CSS = """<meta charset="utf-8"><style>
body{font:10.5pt/1.45 'DejaVu Sans',Arial,sans-serif;color:#111}
h1{font-size:18pt} h2{font-size:13.5pt;margin-top:18pt;break-after:avoid} h3{font-size:11.5pt;break-after:avoid}
table{border-collapse:collapse;width:100%;font-size:8.5pt;margin:8pt 0}
td,th{border:1px solid #999;padding:3px 5px;vertical-align:top;text-align:left} tr{break-inside:avoid}
img{display:block;max-width:100%;max-height:200mm;margin:6pt auto;break-inside:avoid}
pre{font-size:8pt;background:#f3f3f3;padding:6px} p:has(+p>img){break-after:avoid}
</style>"""
NAMES = ["requirements", "models", "test-report", "traceability", "reflection",
         "change-request-CR-01", "code-review-checklist"]

(DOCS / "pdf").mkdir(exist_ok=True)
with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    for name in NAMES:
        body = markdown.markdown((DOCS / f"{name}.md").read_text(encoding="utf-8"),
                                 extensions=["tables", "fenced_code"])
        temp = DOCS / "_print.html"
        temp.write_text(CSS + body, encoding="utf-8")
        page.goto(temp.as_uri())
        page.pdf(path=str(DOCS / "pdf" / f"{name}.pdf"), format="A4",
                 margin={k: "16mm" for k in ("top", "bottom", "left", "right")},
                 landscape=name in ("test-report", "traceability"))
        temp.unlink()
    browser.close()
