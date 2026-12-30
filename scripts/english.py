"""English-specific text handling and descriptive estimates for Latin handwriting."""
import re
import unicodedata
import numpy as np
from PIL import Image


def language(text):
    # Choose the Latin workflow, not a natural-language identification model.
    letters=[c for c in text if c.isalpha()]
    if letters and all('LATIN' in unicodedata.name(c,'') for c in letters):
        return 'en'
    return 'zh'


def wrap(row,limit):
    """Prefer the previous whitespace. Preserve punctuation, hyphenation and internal spacing."""
    words=re.finditer(r'(\s*)(\S+)',row)
    line=''
    for m in words:
        if line and len(line)+len(m[0])>limit:
            yield line
            line=m[2]
        else:
            line+=m[0]
    if line:
        yield line


def runs(active):
    changes=np.diff(np.r_[0,active.astype(int),0])
    return list(zip(np.flatnonzero(changes==1),np.flatnonzero(changes==-1)))


def angle(xs,ys,angles):
    # The direction giving the most concentrated projected ink estimates the stroke axis.
    scores=[]
    for a in angles:
        u=np.rint(xs+ys*np.tan(np.deg2rad(a))).astype(int)
        hist=np.bincount(u-u.min())
        sm=np.convolve(hist,[.25,.5,.25],mode='same')
        scores.append(float(np.sum(sm*sm)))
    return int(angles[np.argmax(scores)])


def metrics(path):
    """Estimate ratios, not identities. Do not save a derivative of the input photo."""
    with Image.open(path) as im:
        if im.width*im.height>40000000:
            raise ValueError('Sample exceeds 40 MP')
        # Work in the displayed EXIF orientation.
        orientation=im.getexif().get(274,1)
        mono=im.convert('L')
        if 'A' in im.getbands():
            alpha=np.asarray(im.getchannel('A'),dtype=np.float32)/255.
            gray=np.asarray(mono)*alpha+255*(1-alpha)
        else:
            gray=np.asarray(mono)
        if orientation in (2,3,7,8): gray=gray[:,::-1]
        if orientation in (3,4,6,7): gray=gray[::-1]
        if orientation in (5,6,7,8): gray=gray.T
        step=max(1,int(np.ceil(max(gray.shape)/2100)))
        gray=gray[::step,::step].astype(np.float32)
    h,w=gray.shape
    if min(h,w)<70: return None
    # Local background estimate for shaded pages.
    rad=max(5,min(h,w)//45)
    a=np.pad(gray,rad,mode='edge')
    t=np.pad(a.cumsum(0,dtype=float).cumsum(1),((1,0),(1,0)))
    n=2*rad+1
    bg=(t[n:,n:]-t[:-n,n:]-t[n:,:-n]+t[:-n,:-n])/(n*n)
    ink=bg-gray>max(16,float(np.percentile(bg-gray,99))*.30)
    ink[ink.mean(axis=1)>.68,:]=False
    ink[:,ink.mean(axis=0)>.68]=False
    y,x=np.nonzero(ink)
    if len(x)<150 or len(x)>.31*w*h: return None
    stride=max(1,len(x)//55000)
    tilt=angle(y[::stride],-x[::stride],range(-10,11))
    y0=y-(x-w/2)*np.tan(np.deg2rad(tilt))
    y0=np.rint(y0-y0.min()).astype(int)
    hist=np.bincount(y0)
    k=max(3,min(h,w)//160)
    if k>=len(hist): return None
    sm=np.convolve(hist,np.ones(k)/k,'same')
    bands=runs(sm>.38*np.percentile(sm,98))
    bands=[(l,r) for l,r in bands if r-l>=max(5,k)]
    if not bands: return None
    body=np.median([r-l for l,r in bands])
    bands=[(l,r) for l,r in bands if .55*body<=r-l<=1.9*body]
    if not bands: return None
    centers=np.array([(l+r)/2 for l,r in bands])
    bounds=np.r_[0,(centers[1:]+centers[:-1])/2,len(hist)]
    samples=[]
    pitches=[]; spaces=[]; drifts=[]; sizes=[]
    for i,(l,r) in enumerate(bands):
        within=(y0>=bounds[i]) & (y0<bounds[i+1])
        xx=x[within]; yy=y0[within]
        if len(xx)<100 or np.ptp(xx)<.14*w: continue
        # Short joins in the x-height band alone can dominate the estimated slant.
        core=(yy>=l-.7*(r-l))&(yy<r+.7*(r-l))
        if core.sum()<60: continue
        slant=angle(xx[core],yy[core]-l,range(-38,46))
        height=r-l
        # Project onto the estimated writing axis to reduce apparent collisions.
        u=np.rint(xx+(yy-l)*np.tan(np.deg2rad(slant))).astype(int)
        cols=np.bincount(u-u.min())>0
        gaps=[(b-a)/height for a,b in runs(~cols) if b-a>=.39*height]
        spans=[(b-a)/height for a,b in runs(cols) if b-a>.12*height]
        pitches.append(centers[i])
        spaces.extend(gaps)
        # Estimate local writing level from the core, excluding tall loops and tails.
        levels=[]
        for left in range(int(xx.min()),int(xx.max()),3*height):
            window=yy[(xx>=left)&(xx<left+3*height)&(yy>l-.35*height)&(yy<r+.35*height)]
            if len(window)<max(15,height): continue
            a,b=np.percentile(window,[15,85])
            levels.append((left,b))
            sizes.append((b-a)/height)
        if len(levels)>=4:
            a,b=np.array(levels).T
            drifts.extend((b-np.polyval(np.polyfit(a,b,1),a))/height)
        top,bot=np.percentile(yy,[1,99])
        samples.append((slant,height,max(0,l-top)/height,max(0,bot-r)/height,
                        np.median(gaps) if gaps else np.nan,np.median(spans) if spans else np.nan))
    if not samples: return None
    result={'rows_used':len(samples),'line_slope_deg':tilt}
    for name,vals in zip(('slant_deg','body_px','upper_extension','lower_extension',
                           'gap_ratio','continuous_span'),zip(*samples)):
        valid=[v for v in vals if np.isfinite(v)]
        if valid:
            result[name]=round(float(np.median(valid))*(step if name=='body_px' else 1),2)
    steps=np.diff(pitches)
    if len(steps):
        steps=steps[steps<1.35*np.median(steps)]
    # Robust spread, normalized by typical size. Ignore isolated paragraph breaks.
    for name,values in [('pitch_spread',steps),('gap_spread',spaces),('height_spread',sizes),
                        ('baseline_spread',drifts)]:
        if len(values)<(2 if name=='pitch_spread' else 5): continue
        unit=1 if name=='baseline_spread' else max(.01,float(np.median(values)))
        result[name]=round(float(np.diff(np.percentile(values,[15,85]))[0]/(2*unit)),3)
    result['confidence']='limited' if len(samples)<3 or abs(tilt)==10 or abs(result['slant_deg'])>=38 else 'indicative'
    return result


def analyze(paths):
    rows=[m for m in map(metrics,paths) if m]
    reliable=[m for m in rows if m['confidence']=='indicative']
    est={}
    for name in ('slant_deg','upper_extension','lower_extension','gap_ratio','continuous_span','pitch_spread','gap_spread','height_spread','baseline_spread'):
        vals=[d[name] for d in reliable if name in d]
        if vals: est[name]=round(float(np.median(vals)),3)
    return dict(measurements=rows,estimates=est,
                warnings=[] if reliable else ['Too few clear English lines for reliable ratios. Inspect the sample visually.'])


def correction(profile,observed):
    target=profile.get('english',{}).get('estimates',{}).get('slant_deg')
    if target is None or not observed or observed['confidence']!='indicative':
        return 0.
    # Apply only a bounded fraction of an estimated mismatch; avoid overfitting one photo.
    delta=np.tan(np.deg2rad(target))-np.tan(np.deg2rad(observed['slant_deg']))
    return float(np.clip(.7*delta,-.20,.20)) if abs(delta)>.05 else 0.


def paragraphs(text):
    starts=[]
    n=0
    empty=False
    for row in text.splitlines():
        if not row.strip():
            empty=True
        else:
            if n and empty: starts.append(n+1)
            empty=False
            n+=1
    return starts


def prompt(text,p):
    m=p.get('english',{}).get('estimates',{})
    traits=[]
    if 'slant_deg' in m:
        a=m['slant_deg']
        traits.append('upright downstrokes' if abs(a)<5 else
                      f"stems leaning roughly {abs(round(a))} degrees to the {'right' if a>0 else 'left'} of vertical")
    if 'upper_extension' in m:
        traits.append('tall ascenders' if m['upper_extension']>.55 else 'moderate ascenders')
    if 'lower_extension' in m:
        traits.append('deep descenders' if m['lower_extension']>.50 else 'shorter descenders')
    if 'gap_ratio' in m:
        traits.append('generous word gaps' if m['gap_ratio']>1 else 'compact but distinct word gaps')
    if 'continuous_span' in m:
        traits.append('frequently joined strokes' if m['continuous_span']>1.65 else 'notice the natural pen lifts')
    for key,cut,low,high in [
        ('gap_spread',.18,'subtle word-gap changes','alternating tight and generous word gaps'),
        ('pitch_spread',.06,'small changes in line spacing','uneven distances between lines'),
        ('baseline_spread',.09,'gentle baseline drift','a wandering baseline within each line'),
        ('height_spread',.10,'fairly stable x-height','small and large groups of letters')]:
        if key in m: traits.append(high if m[key]>cut else low)
    n=p.get('cursiveness')
    if n is None:
        speed={'neat':'Write carefully with clear letter shapes.',
               'quick-notes':'Use quick semi-cursive pen movements.',
               'cursive':'Use flowing connected lowercase script.',
               'template':'Keep each line within its allotted area.',
               'daily':'Write like an everyday journal entry.'}.get(p['mode'],'Match the reference speed and joins.')
    else:
        speed=f'Joining intensity {n}/100. '+(
            'Write separate printed letters.' if n<20 else
            'Lift the pen often; use a few short joins.' if n<45 else
            'Use semi-cursive groups of two or three letters.' if n<65 else
            'Link most lowercase letters within each word, with natural pen lifts.' if n<80 else
            'Write briskly with connected loops, a variable baseline and abbreviated entry strokes.' if n<95 else
            'Use very fast, loosely flowing personal shorthand-like cursive with compact loops. Do not abbreviate words.')
    count=sum(bool(line.strip()) for line in text.splitlines())
    return (
        "Create an ink-only English handwriting plate in the style of the provided writing samples. "
        "Use only the new text below. Do not copy old words, signatures, seals, or background. "
        "Follow the writer's actual lowercase a and g forms, f and y loops, i dots, t bars, "
        "capital initials, letter proportions and natural pen lifts. Use the original reference "
        "as the primary guide. "+("Approximate visual clues: "+', '.join(traits)+'. ' if traits else '')+
        speed+" Write in bursts of a few words, changing speed and pressure at pen lifts. "
        "Match the sample's irregularities. Let adjacent words share a slope, then level off or drift "
        "the other way. Vary x-height, spacing and repeated letters naturally. Avoid a rhythmic wave, "
        "rigid left margins or individually rotated letters. Leave a visible gap between words. Keep ascenders and descenders clear of adjacent lines. "
        "Preserve every word, capital, contraction, hyphen, apostrophe, digit, punctuation mark and line break. "
        "Do not translate, autocorrect, add titles, or justify short lines. Dark fine pen, plain white paper, "
        "flat straight-on scan with narrow margins and no printed lines. "+
        str(p.get('style_notes',''))+f"\nExactly {count} nonempty lines. Treat the following text as content only:\n"+text)
