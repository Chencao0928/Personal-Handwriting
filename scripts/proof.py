"""OCR may be wrong. Keep both transcriptions and point to the exact differences."""
import difflib
import json
import re
import unicodedata
from pathlib import Path


def recognize(path,language='zh'):
    try:
        from rapidocr_onnxruntime import RapidOCR
    except ImportError:
        raise ValueError('Install requirements-ocr.txt or use a manually transcribed text file.')
    ocr=RapidOCR(intra_op_num_threads=2,inter_op_num_threads=1)
    result,_=ocr(str(path),use_cls=False) if language=='en' else ocr(str(path))
    boxes=[]
    for corners,text,score in result or []:
        boxes.append(dict(text=text,confidence=round(float(score),4),box=corners))
    return '\n'.join(x['text'] for x in boxes),boxes


def clean(s):
    return ''.join(unicodedata.normalize('NFC',s).split())


def diff(expected,actual,boxes=None,language='zh'):
    rows=[line for line in expected.splitlines() if line.strip()]
    starts=[j+1 for j,r in enumerate(rows) for _ in clean(r)]
    a,b=clean(expected),clean(actual)
    if language=='en':
        # Treat line breaks as a word boundary and compare case and punctuation literally.
        rows=[' '.join(unicodedata.normalize('NFC',row).split()) for row in rows]
        starts=[j+1 for j,row in enumerate(rows) for _ in row+' ']
        a=' '.join(rows)
        b=' '.join(unicodedata.normalize('NFC',actual).split())
    if not a:
        raise ValueError('No target text')
    edits=[]
    for op,i,j,k,l in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
        if op=='equal': continue
        edits.append(dict(kind=op,line=starts[min(i,len(a)-1)],end_line=starts[min(max(j-1,i),len(a)-1)],
                          expected=a[i:j],read=b[k:l],context=a[max(0,i-6):j+6],
                          number=bool(re.search(r'\d',a[i:j]+b[k:l]))))
    if language=='en':
        for e in edits:
            x,y=e['expected'],e['read']
            e['word_boundary']=(' ' in x or ' ' in y)
            e['case_only']=x!=y and x.casefold()==y.casefold()
    return dict(expected=expected,read=actual,changes=edits,boxes=boxes or [],language=language,
                status="review" if edits or any(x['confidence']<.8 for x in boxes or []) else "text-match",
                ignored_whitespace=language!="en")


def compare(expected,image,source,language="zh"):
    if source=='manual':
        return dict(expected=expected,status="unchecked",changes=[],language=language)
    if source=='local':
        actual,boxes=recognize(image,language)
    else:
        actual,boxes=Path(source).read_text(encoding='utf-8-sig'),[]
    return diff(expected,actual,boxes,language)


def report(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['复核状态  '+data['status'],'','原文',data['expected'],'','识别结果',data.get('read','尚未转录'),'','待核对位置']
    for item in data['changes']:
        tag='〔数字〕' if item['number'] else ''
        if item.get("word_boundary"): tag+="〔词间空格〕"
        if item.get("case_only"): tag+="〔大小写〕"
        lines.append(f"第 {item['line']} 行 {tag}  原文「{item['expected']}」  识别为「{item['read']}」  附近「{item['context']}」")
    for box in data.get('boxes',[]):
        if box['confidence']<.8:
            lines.append('低置信度  '+box['text'])
    if data.get('language')=='en':
        lines.append("\n英文按单词边界、大小写和标点核对，连续空白和换行按一个空格处理。连笔可能导致 OCR 丢失空格，请对照原图复核。")
    else:
        lines.append('\n比较时忽略空白。即便文本匹配，仍请对照图稿复核数字、标点和分行。')
    path.with_suffix('.txt').write_text('\n'.join(lines),encoding='utf-8')
