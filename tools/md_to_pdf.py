#!/usr/bin/env python3
"""รวมไฟล์ Markdown หลายไฟล์เป็น PDF เดียว (ใช้ Google Chrome แบบ headless)
ใช้: python3 tools/md_to_pdf.py OUT.pdf "ชื่อเอกสาร" FILE1.md FILE2.md ..."""
import sys, re, subprocess, tempfile, pathlib, markdown

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
CSS = """
@page { size: A4; margin: 18mm 16mm 18mm 16mm; }
body { font-family: "Sarabun", "Thonburi", "Tahoma", sans-serif; font-size: 11.5pt; line-height: 1.6; color: #1F2A44; }
h1 { font-size: 20pt; margin: 0 0 6pt; color: #1F2A44; }
h2 { font-size: 14pt; margin: 18pt 0 6pt; color: #B8481A; break-after: avoid; }
h3 { font-size: 12pt; margin: 14pt 0 4pt; break-after: avoid; }
p, li { margin: 4pt 0; }
table { border-collapse: collapse; width: 100%; margin: 8pt 0; font-size: 10.5pt; break-inside: avoid; }
th, td { border: 0.5pt solid #C9C2B4; padding: 4pt 7pt; text-align: left; vertical-align: top; }
th { background: #F1EBE1; }
pre { background: #F1EBE1; border-radius: 4pt; padding: 8pt 10pt; white-space: pre-wrap; word-break: break-word;
      font-family: "Sarabun", "Thonburi", monospace; font-size: 10.5pt; break-inside: avoid; }
code { font-family: Menlo, monospace; font-size: 9.5pt; background: #F1EBE1; padding: 0 2pt; border-radius: 2pt; }
pre code { background: none; padding: 0; font-family: inherit; font-size: inherit; }
blockquote { border-left: 3pt solid #B8481A; margin: 8pt 0; padding: 2pt 10pt; color: #4A5468; }
hr { border: 0; border-top: 0.5pt solid #C9C2B4; margin: 14pt 0; }
a { color: #1F6F78; text-decoration: none; }
img { max-width: 100%; height: auto; border: 0.5pt solid #C9C2B4; border-radius: 3pt; margin: 6pt 0; }
section.doc { break-before: page; } section.doc:first-of-type { break-before: auto; }
"""

def main():
    out, title, files = pathlib.Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3:]
    parts = []
    for f in files:
        text = pathlib.Path(f).read_text(encoding="utf-8")
        text = re.sub(r"\[([^\]]+)\]\((?!https?://)[^)]*\.md\)", r"\1", text)   # ลิงก์ข้ามไฟล์ใช้ไม่ได้ใน PDF เหลือไว้แต่ข้อความ
        text = text.replace("- [ ]", "- ☐")
        html = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"])
        base = pathlib.Path(f).resolve().parent                      # รูปภาพอ้างอิงแบบ relative กับไฟล์ .md
        html = re.sub(r'(<img[^>]*\bsrc=")(?!https?:|file:|data:)([^"]+)"',
                      lambda m: m.group(1) + (base / m.group(2)).as_uri() + '"', html)
        parts.append(f'<section class="doc">{html}</section>')
    page = f'<!doctype html><html lang="th"><meta charset="utf-8"><title>{title}</title><style>{CSS}</style>{"".join(parts)}</html>'
    with tempfile.TemporaryDirectory() as d:
        src = pathlib.Path(d) / "doc.html"; src.write_text(page, encoding="utf-8")
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={out}", f"file://{src}"], check=True, capture_output=True)
    print("wrote", out)

if __name__ == "__main__":
    main()
