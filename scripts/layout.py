"""Layout a multi-line plate on a blank sheet. Units are PDF points unless specified."""
import argparse
import style
import rhythm
import json
from pathlib import Path
import numpy as np
from pypdf import PdfWriter
from pypdf.generic import NameObject, DecodedStreamObject
import pypdfium2 as pdfium

PAGE = np.array([595.276, 841.890])
MM = 72 / 25.4


def unpack(contour):
    points, commands = [], []
    for op, *xy in contour:
        if op not in ('M', 'C', 'L') or len(xy) != (6 if op == 'C' else 2):
            raise ValueError("Expected absolute cubic paths")
        points.extend(xy)
        commands.append(op.lower())
    p = np.asarray(points, float).reshape(-1, 2)
    if not np.isfinite(p).all():
        raise ValueError('Invalid coordinates')
    return p, commands


def detect(segments, n, h):
    # Smooth the projection of contour centres. Suppress nearby peaks, then refine.
    y = np.array([p[:, 1].mean() for p, _ in segments])
    weights = np.array([len(p)**.5 for p, _ in segments])
    pitch = h/n
    t = np.arange(-int(.45*pitch), int(.45*pitch)+1)
    hist = np.histogram(y, bins=h, range=(0,h), weights=weights)[0]
    score = np.convolve(hist, np.exp(-.5*(t/(.135*pitch))**2), 'same')
    peaks = []
    for k in np.argsort(-score):
        if score[k] <= 0:
            break
        if all(abs(k-v) > .52*pitch for v in peaks):
            peaks.append(int(k))
        if len(peaks) == n:
            break
    if len(peaks) != n:
        raise ValueError('Cannot separate lines. Supply --centers in source pixels.')
    c = np.array(sorted(peaks), float)
    for _ in range(5):
        ids = np.argmin(abs(y[:, None]-c), axis=1)
        for j in range(n):
            mask = ids == j
            if not mask.any():
                raise ValueError('Empty line. Check --lines or --centers.')
            c[j] = np.average(y[mask], weights=weights[mask])
    return c


def draw(group, center, left, baseline, scale, rise, amp, rng, profile, flow=None):
    points = np.concatenate([p for p, _ in group])
    # Normalize wavelength so the profile stays comparable across input resolutions.
    x, y = points.T
    u, v = (x-x.min())*scale/.35, (y-center)*scale/.35
    ph = rng.uniform(0, 2*np.pi, 9)
    sn = np.sin
    if profile.get("language")=="en":
        # A slower deformation field protects counters, dot placement and joined words.
        amp *= .40
    xx = .35*u + amp*profile['spacing']*(1.99*sn(u/53+ph[0]) + 1.13*sn(u/21+ph[1])
                       + .55*sn(u/11+ph[6])) + amp*profile['slant']*.048*v*sn(u/27+ph[8])
    # Anchor the variation to physical distances, preserving local stroke continuity.
    fast = max(0., ((profile.get("cursiveness") or 0) - 65) / 35) * min(amp, 1.)
    if fast:
        xx += fast * (profile["spacing"]*(4.4*sn(u/93+ph[2]) + 1.8*sn(u/35+ph[7]))
                      + profile["slant"]*.09*v*sn(u/64+ph[4]))
        xx *= 1 + fast * profile['spacing'] * (.052*sn(ph[3])-.028)
    if profile.get("language")=="en":
        xx -= .35*v*profile.get("shear",0.)
    if flow:
        dx,drift,height=rhythm.offsets(group,center,scale,flow['body'],flow['axis'],
                                      flow['params'],flow['seed'],flow['row'])
        xx+=dx
        left=np.clip(left,1,max(1,PAGE[0]-np.ptp(xx)-1))
    xx = xx-xx.min()+left
    yy = baseline + rise*u/max(1, np.ptp(u)) + amp*profile['baseline']*(
        2.9*sn(u/187+ph[2]) + 1.56*sn(u/56+ph[3]) + 1.43*sn(u/19+ph[4]))
    yy -= v*(.352 + amp*profile['size']*(.045*sn(u/25+ph[5]) + .027*np.cos(u/12+ph[7])))
    if fast:
        yy += fast * (profile["baseline"]*(2.5*sn(u/86+ph[4])+1.17*sn(u/26+ph[8]))
                      + profile["size"]*.036*v*sn(u/51+ph[6]))
    if flow:
        yy+=drift-.35*v*height
        bounds=rhythm.envelope(group,xx,yy)
        if flow['previous']:
            extra=max(0.,.9-rhythm.clearance(flow['previous'],bounds))
            if extra and flow['aligned']:
                raise ValueError("Overlapping aligned lines. Increase --gap or reduce --width.")
            if extra:
                yy+=-extra
                flow['drop']+=extra
                bounds=tuple({k:q-extra for k,q in side.items()} for side in bounds)
        flow['previous']=bounds
    if xx.min()<0 or yy.min()<0 or xx.max()>PAGE[0] or yy.max()>PAGE[1]:
        raise ValueError("Path exceeds page. Reduce --width or --gap, or change --top.")
    coords = iter(zip(xx, yy))
    out = []
    for _, commands in group:
        for op in commands:
            vals = ['%.3f %.3f' % next(coords) for _ in range(3 if op=='c' else 1)]
            out.append(' '.join(vals)+' '+op)
        out.append('h')
    return '\n'.join(out)+'\nf*\n'


def render(path):
    doc = pdfium.PdfDocument(path)
    page = doc[0]
    page.render(scale=2).to_pil().save(path.with_suffix('.png'))
    bmp = page.render(scale=600/72, grayscale=True)
    mask = bmp.to_numpy().squeeze() < 128
    def dist(a, b):
        return np.count_nonzero(a != b)
    edges = dist(mask[1:],mask[:-1])+dist(mask[:,1:],mask[:,:-1])
    diag = dist(mask[1:,1:],mask[:-1,:-1])+dist(mask[1:,:-1],mask[:-1,1:])
    perimeter = (edges+diag/np.sqrt(2))*np.pi/8
    if perimeter == 0:
        raise ValueError('Empty render')
    width=float(2*mask.sum()/perimeter*25.4/600)
    print('Apparent ink width at 600 dpi (mm): %.3f' % width)
    doc.close()
    return width


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--lines', type=int, required=True)
    parser.add_argument('--centers', type=float, nargs='+', help='Source y positions in pixels')
    parser.add_argument('--edge', type=float, default=0, help='Ignore contours wholly inside this edge strip in pixels')
    parser.add_argument('--seed', type=int, default=4516)
    parser.add_argument('--width', type=float, default=174, help='Ink plate width in mm')
    parser.add_argument('--top', type=float, default=30, help='First baseline from top in mm')
    parser.add_argument('--gap', type=float, default=11.2, help='Median line pitch in mm')
    parser.add_argument('--strength', type=float, default=.8)
    parser.add_argument('--profile',type=Path)
    parser.add_argument('--align',action='store_true',help='Center successive text rows on paper rules')
    parser.add_argument('--patch',nargs=2,action='append',metavar=('LINE','JSON'),default=[])
    parser.add_argument('--left',type=float,help='Left edge of the ink canvas in mm')
    parser.add_argument('--paragraphs',type=int,nargs='+',default=[])
    parser.add_argument('--shear',type=float,default=0.)
    parser.add_argument('--body',type=float,default=0.)
    parser.add_argument('--axis',type=float,default=0.)
    a = parser.parse_args()
    profile = style.load(a.profile) if a.profile else dict(size=1,spacing=1,baseline=1,slant=1)
    if a.profile: a.strength=profile['strength']
    profile['shear']=float(np.clip(a.shear,-.20,.20))
    centered=a.left is None
    if a.left is None: a.left=(210-a.width)/2
    if not 0<=a.left<=210-a.width: parser.error('Invalid left margin')
    if a.output.suffix.lower() != '.pdf' or a.output.exists() or a.output.with_suffix('.png').exists():
        parser.error('Choose a fresh .pdf name with an unused .png sibling')
    if not (1 <= a.lines <= 60 and 0 <= a.strength <= 1.2 and
            0 < a.width < 205 and 0 < a.top < 297 and 0 < a.gap < 297):
        parser.error('Invalid size, line count or strength')
    data = json.loads(a.source.read_text(encoding='utf-8'))
    w,h = data['width'],data['height']
    if not (0 < w <= 16000 and 0 < h <= 16000):
        parser.error('Invalid canvas size')
    segments = [unpack(seg) for seg in data['contours']]
    if a.edge:
        segments = [(p,cmd) for p,cmd in segments if p[:,0].max()>a.edge and p[:,0].min()<w-a.edge
                    and p[:,1].max()>a.edge and p[:,1].min()<h-a.edge]
    if not segments:
        parser.error('No contours left')
    c = np.array(a.centers) if a.centers else detect(segments,a.lines,h)
    if len(c)!=a.lines or not np.isfinite(c).all() or (np.diff(c)<=0).any() or c[0]<0 or c[-1]>h:
        parser.error('One increasing y coordinate required per line')
    print('Source centers:', *np.round(c,1))
    groups = [[] for _ in c]
    for p,cmd in segments:
        groups[np.argmin(abs(c-p[:,1].mean()))].append((p,cmd))
    if not all(groups):
        parser.error('A line is empty. Inspect centers.')
    original_groups=groups.copy()
    for line,src in a.patch:
        j=int(line)-1
        if not 0<=j<len(groups): raise ValueError('Invalid replacement line')
        rows=[unpack(seg) for seg in json.loads(Path(src).read_text(encoding='utf-8'))['contours']]
        # Fit a newly generated line into the old line's box, without modifying other rows.
        new=np.concatenate([pts for pts,_ in rows])
        old=np.concatenate([pts for pts,_ in groups[j]])
        factor=np.ptp(old,axis=0)/np.maximum(.01,np.ptp(new,axis=0))
        if not .45<factor[0]/factor[1]<2.2:
            raise ValueError('New line aspect differs too much. Regenerate the whole page.')
        groups[j]=[((pts-new.min(axis=0))*factor+old.min(axis=0),cmd) for pts,cmd in rows]
    rng = np.random.default_rng(a.seed)
    scale = a.width*MM/w
    med = np.median(np.diff(c)) if len(c)>1 else h
    baseline = PAGE[1]-a.top*MM
    out = ['q 0 g\n']
    english=profile.get("language")=="en"
    if english:
        # Keep one scale for the whole page; leave room for tall loops on tightly spaced lines.
        extents=[np.concatenate([p for p,_ in g])[:,1] for g in original_groups]
        ratios=[]
        for j in range(1,len(groups)):
            gap=1 if a.align else max(.96,(c[j]-c[j-1])/med)
            extent=extents[j-1].max()-c[j-1]+c[j]-extents[j].min()
            if extent>0: ratios.append(.91*gap*a.gap*MM/extent)
        if ratios: scale=min(scale,min(ratios))
        if len(c)==1:
            scale=min(scale,.85*a.gap*MM/max(1,np.ptp(extents[0])))
        if centered:
            a.left=(210-w*scale/MM)/2
    flow=None
    if english:
        params=rhythm.parameters(profile,a.align)
        steps=list(rhythm.pitch_steps(c,a.paragraphs,params,a.seed))
        flow=dict(params=params,seed=a.seed,previous=None,aligned=a.align,drop=0.,
                  axis=np.tan(np.deg2rad(np.clip(a.axis,-45,45))),
                  body=max(1.,scale*(a.body if a.body>0 else med*.23)))
    for j,g in enumerate(groups):
        if j:
            spacing = (c[j]-c[j-1])/med
            if a.align:
                baseline -= a.gap*MM
            elif english:
                baseline -= a.gap*MM*steps[j-1]
            else:
                step = spacing+rng.uniform(-.07,.07)*a.strength
                # Reserve space for ascenders and descenders at high writing speeds.
                if (profile.get('cursiveness') or 0)>65:
                    step=max(step,.96)
                baseline -= a.gap*MM*step
        xmin = min(p[:,0].min() for p,_ in g)
        left = a.left*MM+xmin*scale+rng.uniform(-3,3)*a.strength
        rise = rng.uniform(-1,7)*a.strength*profile["baseline"]
        if profile.get('language')=='en':
            flow['row']=j
            local=np.random.default_rng([a.seed,j,37])
            left+=rhythm.interval(local,params['margin']*.64*flow['body'])
            rise=.25*rise+rhythm.interval(local,params['drift']*1.7*flow['body'])
        elif not a.align and (profile.get('cursiveness') or 0)>65:
            speed=(profile['cursiveness']-65)/35*min(a.strength,1.)
            offset=np.random.default_rng([a.seed,j,14]).uniform(-10,12)
            indent=15 if j==0 or c[j]-c[j-1]>1.25*med else 0
            left+=speed*profile['spacing']*(offset+indent)
            left=np.clip(left,1,max(1,PAGE[0]-1.04*scale*np.ptp(np.concatenate([v[:,0] for v,_ in g]))-6))
            rise+=speed*profile['baseline']*np.sin(j*4.2+.5)*6
        out.append(draw(g,c[j],left,baseline-(flow['drop'] if flow else 0.),scale,rise,a.strength*(.35 if a.align else 1),rng,profile,flow))
    out.append('Q\n')
    writer = PdfWriter()
    page = writer.add_blank_page(width=float(PAGE[0]),height=float(PAGE[1]))
    stream = DecodedStreamObject()
    stream.set_data(''.join(out).encode('ascii'))
    page[NameObject('/Contents')] = writer._add_object(stream.flate_encode())
    writer.add_metadata({'/Subject':'Digitally generated handwriting-style notes'})
    with a.output.open('xb') as f:
        writer.write(f)
    render(a.output)


if __name__ == '__main__':
    main()
