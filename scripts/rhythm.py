"""English layout in vector space. All distances except source coordinates are points."""
import numpy as np


def parameters(profile, aligned):
    m=profile.get('english',{}).get('estimates',{})
    speed=max(0.,((profile.get('cursiveness') or 0)-60)/40)
    gain=profile['strength']*(1+.50*speed)
    vertical=gain*profile['baseline']*(.25 if aligned else 1.)
    return dict(
        pitch=min(.19,vertical*(.065+1.15*m.get('pitch_spread',.04))),
        drift=min(.36,vertical*(.10+1.35*m.get('baseline_spread',.07))),
        height=min(.17,gain*profile['size']*(.045+.35*m.get('height_spread',.10))),
        spaces=min(.5,gain*profile['spacing']*(.095+.67*m.get('gap_spread',.18))),
        margin=min(1.4,gain*profile['spacing'])*(.25 if aligned else 1.))


def interval(rng, amount):
    return float(np.clip(rng.normal(),-1.55,1.55)*amount)


def pitch_steps(centers,paragraphs,params,seed):
    # Let longer paragraph transitions survive independently of ordinary line pitch.
    d=np.diff(centers)
    regular=[v for j,v in enumerate(d,2) if j not in paragraphs]
    median=np.median(regular or list(d) or [1.])
    rng=np.random.default_rng([seed,71])
    for j,v in enumerate(d,2):
        noise=interval(rng,params['pitch'])
        if j in paragraphs:
            yield max(1.40+noise,max(1.32,v/median))
        else:
            yield np.clip(1+.65*(v/median-1)+noise,.77,1.25)


def offsets(group,center,scale,body,axis,params,seed,row):
    """Detect whitespace on the slant axis. Never split a contour, even across a long join."""
    rng=np.random.default_rng([seed,row,97])
    parts=[(p[:,0]+(p[:,1]-center)*axis)*scale for p,_ in group]
    intervals=sorted((u.min(),u.max()) for u in parts)
    right=intervals[0][1]
    cuts=[]
    shifts=[0.]
    for a,b in intervals[1:]:
        gap=a-right
        if gap>.48*body:
            cuts.append((a+right)/2)
            change=interval(rng,params['spaces'])*min(gap,1.5*body)
            shifts.append(shifts[-1]+max(-.39*gap,change))
        right=max(right,b)
    u=np.concatenate(parts)
    # Constrain accumulated shifts so long lines do not run into the margin.
    shifts=np.asarray(shifts)
    if len(shifts)>2:
        shifts-=np.linspace(0,.78*shifts[-1],len(shifts))
        limits=np.diff(shifts)
        limits=np.maximum(limits,-.28*body)
        shifts=np.r_[0.,np.cumsum(limits)]
    dx=shifts[np.searchsorted(cuts,u)]
    # Slow irregular changes persist for several letters. No per-letter rotations.
    def field(length,amplitude):
        t=[u.min()-body]
        end=u.max()+body
        while t[-1]<end:
            t.append(t[-1]+length*body*rng.uniform(.65,1.4))
        values=np.clip(rng.normal(size=len(t)),-1.6,1.6)*amplitude
        i=np.searchsorted(t,u)-1
        t=np.asarray(t)
        f=(u-t[i])/(t[i+1]-t[i])
        return values[i]+(values[i+1]-values[i])*f*f*(3-2*f)
    drift=field(9,params['drift']*body)
    height=field(5,params['height'])
    return dx,drift,height


def clearance(previous,current):
    """Vertical separation of adjacent rows at local x positions using cubic control hulls."""
    top,bottom=previous[0],current[1]
    shared=top.keys() & bottom.keys()
    return min((top[i]-bottom[i] for i in shared),default=float('inf'))


def envelope(group,xx,yy):
    lower,upper={},{}
    end=0
    for _,commands in group:
        start=end
        for op in commands:
            begin=max(start,end-1)
            end+=3 if op=='c' else 1
            if op=='m': continue
            x=xx[begin:end]
            y=yy[begin:end]
            lo,hi=float(y.min()),float(y.max())
            for i in range(int(x.min()//4),int(x.max()//4)+1):
                lower[i]=min(lo,lower.get(i,lo))
                upper[i]=max(hi,upper.get(i,hi))
        # Include implicit straight closure.
        if end>start+1:
            for i in range(int(min(xx[start],xx[end-1])//4),int(max(xx[start],xx[end-1])//4)+1):
                lower[i]=min(yy[start],yy[end-1],lower.get(i,float('inf')))
                upper[i]=max(yy[start],yy[end-1],upper.get(i,-float('inf')))
    return lower,upper
