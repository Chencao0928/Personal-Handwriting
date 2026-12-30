"""Place ink on a plain, ruled, squared or user-provided A4 background."""
from io import BytesIO
from pathlib import Path
from pypdf import PdfReader, PdfWriter



def background(kind, template, index, width, top, gap):
    from reportlab.pdfgen.canvas import Canvas
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.utils import ImageReader
    from reportlab.lib.units import mm
    if template and Path(template).suffix.lower()=='.pdf':
        if index < 1:
            raise ValueError("Template page starts at 1")
        page=PdfReader(template).pages[index-1]
        if page.rotation or any(abs(float(a)-b)>1 for a,b in zip(page.mediabox,[0,0,*A4])):
            raise ValueError("Use a portrait A4 PDF template without rotation")
        return page
    f=BytesIO()
    c=Canvas(f,pagesize=A4)
    if template:
        art=ImageReader(str(template))
        w,h=art.getSize()
        if abs(w/h-210/297)>.015:
            raise ValueError('Use an A4-proportioned template image')
        c.drawImage(art,0,0,*A4,mask='auto')
    else:
        if gap<2: raise ValueError("Paper pitch must be >= 2 mm")
        left=(210-width)*mm/2
        step=gap*mm
        y=A4[1]-top*mm+step/2
        first=y
        if y>A4[1]: raise ValueError("Increase --top")
        c.setLineWidth(.35)
        c.setStrokeColorRGB(.73,.79,.83)
        while y>12*mm:
            c.line(left,y,A4[0]-left,y)
            y-=step
        if kind=='grid':
            n=round(width/gap)
            if n<1: raise ValueError('Width too small for grid')
            for k in range(n+1):
                x=left+k*width*mm/n
                c.line(x,first,x,y+step)
    c.showPage()
    c.save()
    return PdfReader(f).pages[0]


def compose(ink,target,kind='plain',template=None,index=1,width=174,top=30,gap=11.2):
    from shutil import copyfile
    if kind=='plain' and not template:
        copyfile(ink,target)
        return
    base=background(kind,template,index,width,top,gap)
    page=PdfReader(ink).pages[0]
    # Only merge printable artwork; exclude form objects, actions and links.
    if '/Annots' in base: del base['/Annots']
    page.merge_page(base,over=False)
    w=PdfWriter()
    w.add_page(page)
    w.add_metadata({'/Subject':'Digitally generated handwriting-style notes'})
    with Path(target).open('xb') as f: w.write(f)
