"""Local analysis of reference photos. Never serialize the image or absolute path in a profile."""
import json
from pathlib import Path
import numpy as np
from PIL import Image

MODES = {
    "auto": ("按原始样本的结字和书写速度", .75),
    "daily": ("日常书写，保留自然停顿", .65),
    "quick-notes": ("随手速记，保留简写和短收笔", .92),
    "neat": ("字形清楚，行列相对整齐", .28),
    "cursive": ("沿用样本的省笔和连带关系，文字应能辨认", 1.0),
    "template": ("按指定书写范围安排内容，保留边界", .38),
}


def inspect_sample(path):
    with Image.open(path) as im:
        w,h = im.size
        if w*h>40000000 or min(w,h)<16:
            raise ValueError('Sample must be at least 16 px per side and <=40 MP')
        orientation = im.getexif().get(274,1)
        # Only compute statistics. No derivative photo is written or sent anywhere.
        gray = np.asarray(im.convert('L'))
        if 'A' in im.getbands():
            alpha=np.asarray(im.getchannel('A'),dtype=np.float32)/255.
            gray=gray*alpha+255*(1-alpha)
    if orientation in (5,6,7,8):
        gray = gray.T
    stride = max(1, min(gray.shape)//1200)
    a = gray[::stride,::stride].astype('float32')
    black, paper = np.percentile(a,[2,90])
    contrast = float(paper-black)
    mask = a < (paper-.53*max(contrast,45))
    coverage = float(mask.mean())
    sharp = float(np.mean(np.abs(np.diff(a,axis=1))) + np.mean(np.abs(np.diff(a,axis=0))))
    # Estimate line spacing from horizontal ink density; grid lines can bias the result.
    y = mask.mean(axis=1)
    y[y>.72]=0
    radius=max(1,len(y)//250)
    y=np.convolve(y,np.ones(radius)/radius,'same')
    active=y>max(.008,.55*np.mean(y))
    start,end=np.where(np.diff(np.r_[0,active,0])==1)[0],np.where(np.diff(np.r_[0,active,0])==-1)[0]
    good=(end-start)>max(2,len(y)*.004)
    centers=(start[good]+end[good])/2
    gaps=np.diff(centers)
    cv=float(np.std(gaps)/np.mean(gaps)) if len(gaps)>=2 else None
    flags=[]
    if min(w,h)<480: flags.append("分辨率偏低")
    if contrast<45: flags.append("对比度低或样本稀疏")
    if coverage<.007: flags.append("可见墨迹很少")
    if coverage>.32: flags.append("强阴影、深色背景或墨迹过密")
    if sharp<3: flags.append("边缘较弱，检查失焦或空白")
    if len(centers)<3: flags.append("可辨行数少，请确认样本足够")
    if cv is not None and cv>.55: flags.append("行距估算不稳定，检查表格或多栏")
    if orientation!=1: flags.append("请检查照片方向")
    return dict(size=[w,h],contrast=round(contrast,1),ink_fraction=round(coverage,4),
                edge_energy=round(sharp,2),estimated_rows=len(centers),
                pitch_cv=round(cv,3) if cv is not None else None, warnings=flags)


def writing_direction(p):
    """Generated stroke forms are controlled before tracing, independently from layout."""
    n=p.get("cursiveness")
    if n is None:
        return MODES[p['mode']][0]+"。"
    if type(n) is not int or not 0<=n<=100:
        raise ValueError("cursiveness must be an integer from 0 to 100")
    if n<20:
        action="落笔从容，字形完整，单字之间自然分开，尽量收住牵丝。"
    elif n<45:
        action="轻松日常手写，仅字内偶尔连两笔，保留清晰的偏旁和字间停顿。"
    elif n<65:
        action="加快速度，字内多用顺势连带，偶尔两字相接，适当简写常见偏旁。"
    elif n<80:
        action="匆忙记录，简略行书，两三个字一小组，快速连带，多处缩小偏旁，长短与疏密自由切换。"
    elif n<95:
        action=("写得很潦草的私人课堂速记，像边听边抢记的第一遍草稿，仓促、带点歪斜。"
                "书写者按短语不停笔，常把二至四个字挤成紧密的一组，前字的末笔直接带入下一字的起笔，"
                "组间突然停笔、留白再继续。偏旁常简化成钩和回环，点横几笔一带而过。"
                "小字紧缩，大字放开，忽左忽右，行内字脚有明显起伏。不要写成单字排列的工整行楷或字帖。")
    else:
        action=("极其潦草的中文私人随手草稿，仿佛一边打电话一边飞快地在纸角记下，只为自己能回看。"
                "一眼看去是乱中能辨的急速连绵行草，切忌漂亮端正、字字完整、字字独立、均匀排列或书法字帖。"
                "有些三至五字一口气连成紧缩的一团，有些字笔画骤然放大伸出，大小和左右倾斜反差很大。"
                "常用偏旁高度省写为短折、弧圈和提钩，横竖快速带过，许多相邻字之间有细牵丝、前后搭接。"
                "每行有斜坡、跳动和突然的空隙。想象在纸角一边听一边记，毫无修饰。挤成团的小瘦字和偶尔突然冒出来的宽大的字散乱交错，各行行首错落，行尾参差不齐。笔迹细而急，有轻重，断连交替，避免所有字都拖出相同长尾。")
    return (f"连写与省笔强度 {n}/100。"+action+
            "参考样本的运笔习惯和字形特征，书写速度以本次要求为准。省笔仅限写法，逐字保留原文，数字和标点要能核对。")


def profile(samples,mode="auto",details="",cursiveness=None,language="auto"):
    stats=[inspect_sample(f) for f in samples]
    if not stats or all(m['ink_fraction']<.001 or m['contrast']<2 for m in stats):
        raise ValueError("No usable sample. Supply a clear page of handwriting.")
    values=[m["pitch_cv"] for m in stats if m["pitch_cv"] is not None and not m["warnings"]]
    strength=MODES[mode][1]
    if values and mode=='auto':
        strength=round(float(np.clip(.48+np.median(values),.5,.95)),2)
    if cursiveness is None and mode=="cursive":
        cursiveness=85
    if cursiveness is not None:
        strength=round(.18+.0096*cursiveness,3)
    p=dict(schema=1,mode=mode,style_notes=details,strength=strength,cursiveness=cursiveness,
                size=1.,spacing=1.,baseline=1.,slant=1.,threshold=80,seed=4516,
                samples=stats)
    p["language"]=language
    if language=="en":
        import english
        p["english"]=english.analyze(samples)
    return check(p)


def check(p):
    if p.get("language","auto") not in ("auto","en","zh"): raise ValueError("Invalid profile language")
    writing_direction(p)
    if p['mode'] not in MODES or p['schema']!=1:
        raise ValueError("Unknown profile mode or version")
    for k in ('strength','size','spacing','baseline','slant'):
        if not 0<=p[k]<=1.2:
            raise ValueError(k+' must be between 0 and 1.2')
    if not isinstance(p['seed'],int) or p['seed']<0 or not isinstance(p['threshold'],int) or not 1<=p['threshold']<=254:
        raise ValueError('Invalid seed or threshold')
    return p


def load(path):
    return check(json.loads(Path(path).read_text(encoding='utf-8-sig')))
