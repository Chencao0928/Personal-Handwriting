"""Local personal-handwriting jobs. A batch advances only on explicit approval."""
import argparse
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unicodedata

import pypdfium2 as pdfium
import style
import english
import paper
import proof
import providers

HERE=Path(__file__).resolve().parent
VERSION=json.loads((HERE.parent/"package.json").read_text(encoding="utf-8"))["version"]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def write(path,data):
    part=path.with_suffix('.part')
    part.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    part.replace(path)


def lines(text):
    return [x for x in text.splitlines() if x.strip()]


def split(text,cols,rows,language="zh"):
    if not 1<=rows<=60 or not 1<=cols<=300:
        raise ValueError("Use 1-60 rows and 1-300 characters per row")
    pages=[]
    for section in text.replace('\r\n','\n').split('\f'):
        page=[]
        count=0
        for row in section.split('\n'):
            if not row.strip():
                if page and page[-1]: page.append('')
                continue
            if language=='en':
                chunks=english.wrap(row,2*cols)
            else:
                chunks=[]
                curr=''
                width=0
                for char in row:
                    n=2 if unicodedata.east_asian_width(char) in ('W','F') else 1
                    if width+n>2*cols and curr.strip() and char not in '，。；：！？、,.!?）”》':
                        chunks.append(curr)
                        curr=''
                        width=0
                    curr+=char
                    width+=n
                if curr.strip(): chunks.append(curr)
            for chunk in chunks:
                if count==rows:
                    pages.append('\n'.join(page).strip('\n'))
                    count=0
                    page=[]
                page.append(chunk)
                count+=1
        if count: pages.append('\n'.join(page).strip('\n'))
    if not pages: raise ValueError("No target text")
    return pages


def plan(spec,n):
    if spec is None: return [1]+[min(3,n-k) for k in range(1,n,3)]
    items=list(map(int,spec.split(',')))
    if min(items)<1 or sum(items)!=n: raise ValueError(f"Batch counts must add up to {n}")
    return items


def snapshot(job):
    locked=[job['refs'],job['settings'],job['profile_hash'],
            [(p['number'],p['batch'],p['text']) for p in job['pages']]]
    return hashlib.sha256(json.dumps(locked,sort_keys=True).encode()).hexdigest()


def active(job):
    return min((p['batch'] for p in job['pages'] if not p['approved']),default=None)


def get_page(job,number,editing=True):
    if not 1<=number<=len(job['pages']): raise ValueError("Invalid page number")
    pg=job['pages'][number-1]
    if editing and (pg['batch']!=active(job) or pg['approved']):
        raise ValueError("Wait for approval of the earlier batch or explicitly reopen an approved page")
    return pg


def init(a):
    if a.text.suffix.lower() not in {'.txt','.md'}: raise ValueError('Use prepare.py first')
    text=a.text.read_text(encoding='utf-8-sig')
    if a.profile and (a.details or a.mode!='auto' or a.cursiveness is not None):
        raise ValueError('Edit the supplied profile instead of using style flags')
    profile=style.load(a.profile) if a.profile else None
    lang=a.language
    if lang=='auto' and profile: lang=profile.get('language','auto')
    if lang=='auto': lang=english.language(text)
    if not profile:
        profile=style.profile(a.samples,a.mode,a.details,a.cursiveness,lang)
    else:
        profile['language']=lang
        if lang=='en' and not profile.get('english'):
            profile['english']=english.analyze(a.samples)
    if a.cols is None: a.cols=22 if lang=='en' else 28
    if a.gap is None: a.gap=15.5 if lang=='en' else 11.2
    pages=split(text,a.cols,a.rows,lang)
    batches=plan(a.plan,len(pages))
    if a.template and a.template_page<1: raise ValueError('Template page starts at 1')
    if not 0<a.width<205 or not 0<a.top<297 or not 2<=a.gap<297 or not 0<=a.edge<100:
        raise ValueError('Check --width, --top, --gap or --edge')
    if a.left is not None and not 0<=a.left<=210-a.width:
        raise ValueError('Invalid left margin')
    root=a.job
    refs=[{'file':str(f.resolve()),'digest':digest(f)} for f in a.samples]
    if not 1<=len(refs)<=5: raise ValueError('Choose 1 to 5 original samples')
    if a.template and a.paper!='plain': raise ValueError("Choose a background or a template")
    settings=dict(paper=a.paper,width=a.width,top=a.top,left=a.left,gap=a.gap,
                  template_page=a.template_page,align=a.align,edge=a.edge)
    if a.template:
        settings.update(template=str(a.template.resolve()),template_hash=digest(a.template))
    root.mkdir(parents=True,exist_ok=False)
    (root/'incoming').mkdir()
    (root/'requests').mkdir()
    (root/'.gitignore').write_text('*\n',encoding='utf-8')
    write(root/'profile.json',profile)
    job=dict(version=VERSION,profile_hash=digest(root/'profile.json'),refs=refs,settings=settings,pages=[])
    for batch,count in enumerate(batches,1):
        for _ in range(count):
            index=len(job['pages'])
            job['pages'].append(dict(number=index+1,batch=batch,text=pages[index],revision=None,
                                     reviewed=False,approved=False))
    job['content_hash']=snapshot(job)
    write(root/'job.json',job)
    print("Language:",lang)
    print('Page count:',len(pages),'Batches:',batches)
    status(job)


def status(job):
    print("Active batch:", active(job) or "finished")
    for pg in job["pages"]:
        state=('approved' if pg['approved'] else 'reviewed' if pg['reviewed'] else
               pg.get('ocr','waiting'))
        print("batch",pg['batch'],"page",pg['number'],state,pg['revision'] or '-')


def page_dir(root,pg):
    path=(root/pg['revision']).resolve()
    if path.parent!=root.resolve(): raise ValueError("Invalid revision path")
    return path


def verify(root,pg):
    if not pg['revision']: raise ValueError('Page has not been built')
    folder=page_dir(root,pg)
    for name,value in pg['checks'].items():
        if digest(folder/name)!=value: raise ValueError('Changed page artifact: '+name)
    return folder


def create_request(a,job,profile):
    pg=get_page(job,a.page)
    text=pg['text']
    if a.line is not None:
        if not pg['revision'] or not 1<=a.line<=len(lines(text)): raise ValueError('Invalid line')
        text=lines(text)[a.line-1]
    refs=[Path(f['file']) for f in job['refs']]
    if any(digest(f)!=r['digest'] for f,r in zip(refs,job['refs'])):
        raise ValueError('Reference changed. Create a new job.')
    prompt=providers.prompt(text,profile)
    stem=f"{a.page:03}"+(f"-line{a.line}" if a.line else "")
    dest=a.job/'requests'/(stem+'.json')
    write(dest,dict(prompt=prompt,reference_paths=[str(f) for f in refs],
                    expected_lines=len(lines(text)),provider=a.provider,model=a.model))
    print(dest)
    if a.provider=='host':
        return
    if not a.model or not a.output or a.output.exists() or a.output.suffix.lower()!='.png':
        raise ValueError("Specify --model and a fresh --output image.png")
    if not a.output.parent.is_dir(): raise ValueError('Output folder missing')
    plate=providers.remote(a.provider,a.model,prompt,refs,a.allow_upload)
    with a.output.open('xb') as f: f.write(plate)


def run(script,*args):
    cmd=['node' if script.endswith('.cjs') else sys.executable,str(HERE/script)]
    subprocess.run(cmd+list(map(str,args)),check=True)


def build(root,job,profile,pg,src,ocr,patch=None,centers=None,threshold=None):
    """Commit an immutable revision only after layout, OCR and preview succeed."""
    n=pg['number']
    settings=job['settings']
    tpl=settings.get('template')
    if tpl and digest(Path(tpl))!=settings['template_hash']: raise ValueError('Template changed')
    level=pg.get('threshold',profile['threshold']) if threshold is None else threshold
    count=len(lines(pg['text']))
    if patch is not None and not 1<=patch<=count: raise ValueError("Invalid line number")
    if centers and len(centers)!=count: raise ValueError('Center count mismatch')
    old=verify(root,pg) if patch is not None else None
    prev=pg.get('patches',[]) if old else []
    patches=sorted(set(prev+[patch])) if old else []
    centers=centers or (pg.get('centers') if old else None)
    with tempfile.TemporaryDirectory(dir=root) as temp:
        folder=Path(temp)/'stage'
        folder.mkdir()
        plate=folder/'plate.json'
        if old:
            shutil.copyfile(old/'plate.json',plate)
            for row in prev:
                if row!=patch: shutil.copyfile(old/f'row{row}.json',folder/f'row{row}.json')
        run('trace.cjs',src,folder/f'row{patch}.json' if old else plate,level)
        ink=folder/'ink.pdf'
        opts=['--lines',count,'--profile',root/'profile.json','--seed',profile['seed']+n-1]
        for key in ['width','top','gap','edge','left']:
            if settings.get(key) is not None: opts+=['--'+key,settings[key]]
        if settings['paper']!='plain' or settings['align']: opts+=['--align']
        if centers: opts+=['--centers',*centers]
        if profile.get('language')=='en':
            breaks=english.paragraphs(pg['text'])
            if breaks: opts+=['--paragraphs',*breaks]
            if old:
                calibration=read(old/'calibration.json') if (old/'calibration.json').exists() else {'shear':0}
            else:
                observed=english.metrics(src)
                calibration={'plate':observed,'shear':english.correction(profile,observed)}
            opts+=['--shear',calibration['shear']]
            metrics=calibration.get('plate') or {}
            if metrics.get('confidence')=='indicative':
                opts+=['--body',metrics['body_px'],'--axis',metrics['slant_deg']]
        for row in patches: opts+=['--patch',row,folder/f'row{row}.json']
        run('layout.py',plate,ink,*opts)
        if profile.get('language')=='en':
            calibration['output']=english.metrics(folder/'ink.png')
            write(folder/'calibration.json',calibration)
        # Check the full ink-only render after all replacements, not the template text.
        result=proof.compare(pg['text'],folder/'ink.png',ocr,profile.get('language','zh'))
        proof.report(folder/'review.json',result)
        dest=folder/'page.pdf'
        paper.compose(ink,dest,settings['paper'],tpl,settings['template_page'],
                      settings['width'],settings['top'],settings['gap'])
        with pdfium.PdfDocument(dest) as d:
            d[0].render(scale=2).to_pil().save(folder/'preview.png')
        rev=pg.get('counter',0)+1
        destdir=root/f'p{n:03}-v{rev:03}'
        while destdir.exists():
            rev+=1
            destdir=root/f'p{n:03}-v{rev:03}'
        checks={p.name:digest(p) for p in folder.iterdir()}
        folder.rename(destdir)
    pg.update(counter=rev,revision=destdir.name,reviewed=False,approved=False,patches=patches,
              centers=centers,threshold=level,ocr=result['status'],checks=checks)
    write(root/'job.json',job)
    print(destdir,'OCR',result['status'],'differences',len(result['changes']))

@contextmanager
def lock(root):
    path=root/'.busy'
    with path.open('x') as f: f.write('Active operation. Do not edit this folder.\n')
    try:
        yield
    finally:
        path.unlink()


def handle(a):
    root=a.job
    job=read(root/'job.json')
    if job['version'] not in (VERSION,'0.0.1','1.0.0','1.1.0','1.2.0'): raise ValueError('Job version mismatch')
    if snapshot(job)!=job['content_hash']: raise ValueError('Job inputs changed. Initialize a new job.')
    if a.cmd=='status':
        status(job)
        return
    if digest(root/'profile.json')!=job['profile_hash']:
        raise ValueError("Profile changed. Start a new job to keep revisions consistent.")
    profile=style.load(root/'profile.json')
    if a.cmd=='request':
        create_request(a,job,profile)
    elif a.cmd=='render':
        pg=get_page(job,a.page)
        build(root,job,profile,pg,a.plate,a.ocr,a.line,a.centers,a.threshold)
    elif a.cmd=='resume':
        batch=active(job)
        for pg in job['pages']:
            if pg['batch']!=batch or pg['revision']: continue
            src=root/'incoming'/('%03d.png'%pg['number'])
            if src.is_file(): build(root,job,profile,pg,src,a.ocr)
            else: print("Waiting for",src)
        status(job)
    elif a.cmd=='review':
        pg=get_page(job,a.page)
        verify(root,pg)
        if pg['ocr']!='text-match' and not a.accept_diff:
            raise ValueError("Check preview.png and review.txt, then correct or acknowledge with --accept-diff")
        pg['reviewed']=True
        write(root/'job.json',job)
    elif a.cmd=='approve':
        if a.batch!=active(job): raise ValueError('Not the active batch')
        for pg in job['pages']:
            if pg['batch']==a.batch:
                verify(root,pg)
                if not pg['reviewed']: raise ValueError("Review all pages before approval")
                pg['approved']=True
        write(root/'job.json',job)
        status(job)
    elif a.cmd=='reopen':
        pg=get_page(job,a.page,False)
        if not pg['approved']: raise ValueError('Page already open')
        pg.update(approved=False,reviewed=False)
        write(root/'job.json',job)
    elif a.cmd=='export':
        if a.batch is None and active(job) is not None:
            raise ValueError('Full export needs all approvals. Use --batch N for a preview.')
        group=[p for p in job['pages'] if a.batch is None or p['batch']==a.batch]
        if not group: raise ValueError('Unknown batch')
        out=[]
        if a.pdf: out+=['--pdf',a.pdf]
        if a.word: out+=['--word',a.word]
        if not out: raise ValueError('Supply --pdf or --word')
        run('export.py',*[verify(root,p)/'page.pdf' for p in group],*out,'--dpi',a.dpi)


def parser():
    base=argparse.ArgumentParser(description=__doc__)
    base.add_argument("--version", action="version", version=f"personal-handwriting v{VERSION}")
    subs=base.add_subparsers(dest="cmd",required=True)
    for name in ['profile','init','request','render','resume','review','approve','reopen','status','export']:
        p=subs.add_parser(name)
        if name!='profile': p.add_argument('job',type=Path)
        if name=='profile':
            p.add_argument("output",type=Path)
        if name in ('profile','init'):
            p.add_argument('--samples',type=Path,nargs='+',required=True)
            p.add_argument('--language',choices=['auto','zh','en'],default='auto')
            p.add_argument('--mode',choices=list(style.MODES),default='auto')
            p.add_argument('--details',default='')
            p.add_argument('--cursiveness',type=int,help='0-100; cursive defaults to 85; overrides mode speed')
        if name=='init':
            p.add_argument('--profile',type=Path)
            p.add_argument('--text',type=Path,required=True)
            p.add_argument('--rows',type=int,default=12)
            p.add_argument('--cols',type=int,help='Half the nominal Latin characters per line (en 22, zh 28)')
            p.add_argument('--plan')
            p.add_argument('--paper',choices=['plain','ruled','grid'],default='plain')
            p.add_argument('--template',type=Path)
            p.add_argument('--template-page',type=int,default=1)
            p.add_argument('--width',type=float,default=174)
            p.add_argument('--gap',type=float,help='Line pitch in mm (en 15.5, zh 11.2)')
            p.add_argument('--left',type=float)
            p.add_argument('--top',type=float,default=30.)
            p.add_argument('--align',action='store_true')
            p.add_argument('--edge',type=float,default=0)
        if name in ('request','render','review','reopen'):
            p.add_argument('--page',type=int,required=True)
        if name in ('request','render'):
            p.add_argument('--line',type=int)
        if name=='request':
            p.add_argument('--provider',choices=['host','openai','gemini'],default='host')
            p.add_argument('--model')
            p.add_argument('--output',type=Path)
            p.add_argument('--allow-upload',action='store_true')
        if name=='render':
            p.add_argument('--plate',type=Path,required=True)
            p.add_argument('--centers',type=float,nargs='+')
            p.add_argument('--threshold',type=int)
        if name in ('render','resume'):
            p.add_argument('--ocr',default='manual',choices=['manual','local'] if name=='resume' else None)
        if name=='review':
            p.add_argument('--accept-diff',action='store_true')
        if name in ('approve','export'):
            p.add_argument('--batch',type=int,required=name=='approve')
        if name=='export':
            p.add_argument('--word',type=Path)
            p.add_argument('--pdf',type=Path)
            p.add_argument('--dpi',type=int,choices=[300,450,600],default=600)
    return base


def main():
    a=parser().parse_args()
    if a.cmd=='profile':
        if a.output.exists(): raise FileExistsError(a.output)
        data=style.profile(a.samples,a.mode,a.details,a.cursiveness,a.language)
        write(a.output,data)
        print(json.dumps(data,ensure_ascii=False,indent=2))
    elif a.cmd=='init':
        init(a)
    else:
        with lock(a.job):
            handle(a)


if __name__=='__main__':
    try:
        main()
    except (KeyError,ValueError,IndexError,FileNotFoundError,FileExistsError,OSError,subprocess.CalledProcessError) as exc:
        sys.exit('Cannot complete operation: '+str(exc))
