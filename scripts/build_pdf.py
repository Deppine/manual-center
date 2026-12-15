"""สร้างไฟล์ PDF ของคู่มือทุกเรื่องไว้ในโฟลเดอร์ pdf/ (ใช้กับปุ่ม "ดาวน์โหลด PDF")
วิธีรันเอง:  pip install playwright && playwright install chromium && python scripts/build_pdf.py
"""
import pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGE = (ROOT / 'index.html').as_uri()
OUT = ROOT / 'pdf'
OUT.mkdir(exist_ok=True)

FOOTER = ('<div style="width:100%;font-size:9px;color:#6B7684;padding:0 14mm;display:flex;justify-content:space-between">'
          '<span>ศูนย์คู่มือการใช้งาน · ฝ่าย IT Support</span>'
          '<span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>')

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={'width': 1280, 'height': 900})
    page.goto(PAGE)
    ids = page.evaluate('MANUALS.map(m => m.id)')
    for mid in ids:
        page.goto(f'{PAGE}#/print/{mid}')
        page.wait_for_selector('.printdoc')
        page.wait_for_function("[...document.querySelectorAll('.printdoc img')].every(i => i.complete)")
        page.evaluate('document.fonts.ready')
        page.emulate_media(media='print')
        page.pdf(path=str(OUT / f'{mid}.pdf'), format='A4', print_background=True,
                 display_header_footer=True, header_template='<div></div>', footer_template=FOOTER,
                 margin={'top': '14mm', 'bottom': '16mm', 'left': '14mm', 'right': '14mm'})
        page.emulate_media(media='screen')
        print('built', mid)
    # ลบ PDF ของคู่มือที่ไม่มีแล้ว
    for f in OUT.glob('*.pdf'):
        if f.stem not in ids:
            f.unlink()
    browser.close()
