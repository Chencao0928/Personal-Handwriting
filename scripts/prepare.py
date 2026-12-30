"""Read the main text of a target file or render selected scan pages for visual reading."""
from pathlib import Path
import argparse


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path)
    p.add_argument('dest',type=Path, help='Fresh output folder')
    p.add_argument('--scan',action='store_true',help='Render a PDF for visual reading, without OCR')
    p.add_argument('--pages',type=int,nargs='+',help='PDF page numbers, starting at 1')
    args = p.parse_args()
    ext = args.source.suffix.lower()
    if ext not in ('.md','.txt','.docx','.pdf') or ((args.scan or args.pages) and ext!='.pdf'):
        p.error('Use MD, TXT, DOCX, or PDF. Page selection and scan mode require PDF.')
    if args.dest.exists():
        p.error('Use a new output directory.')
    args.dest.mkdir(parents=True)
    (args.dest/'.gitignore').write_text('*\n',encoding='utf-8')
    if ext in ('.md','.txt'):
        text = args.source.read_text(encoding='utf-8-sig')
    elif ext=='.docx':
        from docx import Document
        from docx.text.paragraph import Paragraph
        blocks = []
        for item in Document(str(args.source)).iter_inner_content():
            if isinstance(item, Paragraph):
                blocks.append(item.text)
            else:
                for row in item.rows:
                    blocks.append('\t'.join(cell.text for cell in row.cells))
        text = '\n'.join(blocks)
        print('Check lists, equations, merged cells and embedded images against the original.')
    else:
        import pypdfium2 as pdfium
        doc = pdfium.PdfDocument(args.source)
        numbers = args.pages or list(range(1,len(doc)+1))
        if any(i<1 or i>len(doc) for i in numbers):
            p.error('Invalid page number')
        parts = []
        for i in numbers:
            page = doc[i-1]
            if args.scan:
                scale = min(3,2400/max(page.get_size()))
                page.render(scale=scale).to_pil().save(args.dest / ('page-%04d.png'%i))
            else:
                value = page.get_textpage().get_text_bounded()
                if not value.strip():
                    print('Page',i,'has no text. Inspect with --scan.')
                parts.append(value)
        doc.close()
        if args.scan:
            return
        text = '\n\f\n'.join(parts)
    (args.dest/'text.txt').write_text(text, encoding='utf-8')
    print('Extracted characters:',len(text))


if __name__=='__main__':
    main()
