"""Merge one or more A4 ink pages. Optionally embed a high-resolution rendering in DOCX."""
from io import BytesIO
from pathlib import Path
import argparse
import pypdfium2 as pdfium
from pypdf import PdfReader, PdfWriter


def as_word(pages, path, dpi):
    from docx import Document
    from docx.shared import Mm, Pt
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    doc = Document()
    doc.core_properties.author = ''
    doc.core_properties.comments = 'Digitally generated handwriting-style notes'
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Mm(210), Mm(297)
    sec.top_margin = sec.bottom_margin = sec.left_margin = sec.right_margin = Mm(0)
    sec.footer_distance = sec.header_distance = Mm(0)
    for i, (src, index) in enumerate(pages):
        d = pdfium.PdfDocument(src)
        page = d[index]
        png = BytesIO()
        page.render(scale=dpi/72).to_pil().save(png, 'PNG', dpi=(dpi,dpi))
        d.close()
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        fmt = p.paragraph_format
        fmt.page_break_before = i > 0
        fmt.space_before = fmt.space_after = Pt(0)
        fmt.line_spacing = 1.0
        fmt.widow_control = False
        run = p.add_run()
        run.font.size = Pt(1)
        # Leave room for the paragraph mark and the inline image's baseline.
        run.add_picture(png, width=Mm(208), height=Mm(294.17))
    doc.save(str(path))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('pages', type=Path, nargs='+', help='Ordered A4 PDF inputs')
    p.add_argument('--pdf', type=Path)
    p.add_argument('--word', type=Path)
    p.add_argument('--dpi', type=int, choices=(300,450,600), default=600)
    args = p.parse_args()
    if not (args.pdf or args.word):
        p.error('Pass --pdf, --word or both')
    for path,ext in ((args.pdf,'.pdf'),(args.word,'.docx')):
        if path and (path.exists() or path.suffix.lower()!=ext):
            p.error('Choose a fresh '+ext+' filename')
    order = []
    writer = PdfWriter()
    for item in args.pages:
        for idx, page in enumerate(PdfReader(item).pages):
            if page.rotation or abs(float(page.mediabox.width)-595.276)>1 or abs(float(page.mediabox.height)-841.89)>1:
                p.error('Expected unrotated portrait A4 pages')
            order.append((item,idx))
            if args.pdf:
                writer.add_page(page)
    if not order:
        p.error('No pages')
    if args.word:
        as_word(order,args.word,args.dpi)
    if args.pdf:
        writer.add_metadata({'/Subject':'Digitally generated handwriting-style notes'})
        writer.write(str(args.pdf))
    print('Pages:',len(order))


if __name__ == '__main__':
    main()
