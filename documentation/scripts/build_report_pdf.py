#!/usr/bin/env python3
"""Render a Markdown report to PDF: pandoc -> self-contained HTML -> headless Chromium (Playwright) print-to-PDF.
Usage: build_report_pdf.py documentation/TECHNICAL_REPORT.md [out.pdf]
Needs pandoc >= 3 and the Python 'playwright' package with its Chromium (playwright install chromium)."""
import os, subprocess, sys, tempfile
from playwright.sync_api import sync_playwright
src = os.path.abspath(sys.argv[1]); out = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else src[:-3] + ".pdf")
css = """body{font-family:'DejaVu Sans',Arial,sans-serif;font-size:10pt;line-height:1.4;max-width:none;margin:0}
h1{font-size:15pt;border-bottom:1px solid #999;margin-top:1.4em} h2{font-size:12.5pt} h3{font-size:11pt}
table{border-collapse:collapse;margin:.6em 0;font-size:8.6pt} th,td{border:1px solid #bbb;padding:2px 5px;vertical-align:top}
th{background:#eee} code{font-size:8.6pt;word-break:break-all} img{max-width:100%} blockquote{border-left:3px solid #999;margin-left:0;padding-left:.8em;color:#333}
header#title-block-header{text-align:center} .subtitle{font-size:11pt} figure{margin:.6em 0;text-align:center} figcaption{font-size:8.6pt}"""
with tempfile.TemporaryDirectory() as td:
    cssf = os.path.join(td, "r.css"); open(cssf, "w").write(css)
    html = os.path.join(td, "r.html")
    subprocess.run(["pandoc", src, "-f", "markdown+lists_without_preceding_blankline", "-s", "--embed-resources", "--resource-path", os.path.dirname(src), "--css", cssf,
                    "--metadata", "lang=en", "-o", html], check=True)
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(); pg.goto("file://" + html); pg.wait_for_load_state("networkidle")
        pg.pdf(path=out, format="A4", margin={"top": "16mm", "bottom": "16mm", "left": "14mm", "right": "14mm"},
               print_background=True, display_header_footer=True, header_template="<span></span>",
               footer_template="<div style='font-size:7pt;width:100%;text-align:center'><span class='pageNumber'></span> / <span class='totalPages'></span></div>")
        b.close()
print("written:", out)
