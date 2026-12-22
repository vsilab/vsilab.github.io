"""Pictures added to the Research page in December 2026, in the style of make_works.py (same canvas, themes, labels).
  fundus-eye-kidney  skimage.data.retina (CC0), ICDR grades, KDIGO GFR categories
  affect             dialogue schematic; the four neutral subtypes
  evidence-recovery  answer yields of the IJCARS 2026 paper, Table 2
  token-pruning      accuracy changes of the Asilomar 2026 paper, Table I and Fig. 3
  zebrafish-shift    sections and mean Dice of the SPIE BiOS 2027 paper
Run from the repository root:  python3 _build/figures/make_works_evidence.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from matplotlib.patches import Circle, Rectangle
import make_works as m


def fundus():
    fig,ax=m.tile(); d=50
    m.show(ax,m.mf.real_fundus(800),2,22,d,d)
    sh=['#e4e6ea','#c9d0da','#97a4b8','#58698a','#1b2a44'] if m.SUFFIX=='' else ['#3a3d43','#56606f','#7c8aa1','#a8b6cd','#d6dfee']
    for x,h,L in((61,'Eye',['None','Mild','Moderate','Severe','PDR']),(94,'Kidney',['G1','G2','G3','G4','G5'])):
        m.text(ax,x,77,h,color=m.INK,ha='left',va='center')
        for k,(s,c) in enumerate(zip(L,sh)):
            y=66-k*10.4
            ax.add_patch(Rectangle((x,y-3.6),4.4,7.2,fc=c,ec='none')); m.text(ax,x+7,y,s,ha='left',va='center')
    m.text(ax,27,16,'fundus photograph'); m.text(ax,61,16,'retinopathy\ngrade',ha='left'); m.text(ax,94,16,'disease\nstage',ha='left')
    m.save(fig,'fundus-eye-kidney')
def affect():
    fig,ax=m.tile()
    def dot(x,y,s):
        c={'+':m.GREEN,'\u2212':m.AMBER}.get(s)
        ax.add_patch(Circle((x,y),4,fc='none' if c else m.TRACK,ec=c or 'none',lw=1.4)); m.text(ax,x,y-.2,s,color=c or m.GREY,va='center')
    for x,s in((14,'T'),(25,'A'),(36,'V'),(92,'T'),(103,'A'),(114,'V')): m.text(ax,x,80,s,color=m.INK,va='center')
    for k in range(4):
        y=68-k*14
        for x in(14,25,36): ax.add_patch(Circle((x,y),4,fc=m.GREEN if k==3 else m.TRACK,ec='none'))
        if k<3: m.arrow(ax,(25,y-4.8),(25,y-9.4))
    ax.plot([47,47],[12,83],color=m.RULE,lw=1)
    for k,(n,v) in enumerate((('Absence','000'),('Localized','+00'),('Cancellation','+\u22120'),('Suppression','+++'))):
        y=68-k*14; m.text(ax,53,y,n,color=m.INK,ha='left',va='center')
        for x,s in zip((92,103,114),v): dot(x,y,s)
    m.text(ax,25,16,'an utterance read\nin its dialogue'); m.text(ax,85,16,'four kinds of neutral')
    m.save(fig,'affect')


def ger():
    fig,ax=m.tile()
    m.text(ax,4,84,'complete, citation-supported answers of 15',color=m.INK,ha='left',va='center')
    D=[('800',11,14,13),('1,600',13,15,15),('3,200',15,15,15)]
    for g,(lim,*v) in enumerate(D):
        y0=72-g*23
        m.text(ax,4,y0-6,lim,color=m.INK,ha='left',va='center')
        for k,(n,c) in enumerate(zip(('lexical','text plan','graph'),v)):
            y=y0-k*6
            m.text(ax,47,y,n,ha='right',va='center')
            ax.add_patch(Rectangle((50,y-1.5),58,3,fc=m.TRACK,ec='none'))
            ax.add_patch(Rectangle((50,y-1.5),58*c/15,3,fc=m.GREEN if k==2 else m.MID,ec='none'))
            m.text(ax,111,y,str(c),color=m.INK if k==2 else m.GREY,ha='left',va='center')
    m.text(ax,4,5,'evidence limit, in characters',ha='left',va='center')
    m.save(fig,'evidence-recovery')
def prune():
    fig,ax=m.tile()
    R=[('Contrast',38.55,46.54),('Fog',54.22,59.54),('Snow',47.53,49.61),('Frost',53.16,54.23),('Elastic',34.75,35.48),('Pixelate',29.87,30.42),('JPEG',52.72,51.40),('Brightness',70.25,67.39)]
    d=[7.99,5.32,2.08,1.08,.73,.55,-1.32,-2.86]
    m.text(ax,4,84,'change in top-1 accuracy (points)',color=m.INK,ha='left',va='center')
    z=62; s=5.2
    for k,((n,a,b),v) in enumerate(zip(R,d)):
        assert abs((b-a)-v)<.02
        y=74-k*7.4
        m.text(ax,4,y,n,ha='left',va='center')
        ax.add_patch(Rectangle((min(z,z+v*s),y-1.7),abs(v)*s,3.4,fc=m.GREEN if v>0 else m.AMBER,ec='none'))
        m.text(ax,z+v*s+(1.5 if v>0 else -1.5),y,f'{v:+.1f}'.replace('-','\u2212'),color=m.INK,ha='left' if v>0 else 'right',va='center')
    ax.plot([z,z],[19,77],color=m.MID,lw=1)
    m.text(ax,4,9,'25% fewer GFLOPs than with all tokens',ha='left',va='center')
    m.save(fig,'token-pruning')
def zebra():
    fig,ax=m.tile()
    V=[(.850,.506),(.789,.618),(.691,.448)]
    for k,(a,b) in enumerate(V):
        x=2+k*39.5; w=37
        im=np.asarray(Image.open(os.path.join(m.SRC, f'zebrafish-day{3+k}.png')).convert('L')).astype(float)/255
        m.show(ax,im,x,49,w,37)
        m.text(ax,x+w/2,46,f'Day {3+k}',color=m.INK)
        for j,(v,c) in enumerate(((a,m.GREEN),(b,m.MID))):
            y=33-j*8
            ax.add_patch(Rectangle((x,y-1.6),25,3.2,fc=m.TRACK,ec='none')); ax.add_patch(Rectangle((x,y-1.6),25*v,3.2,fc=c,ec='none'))
            m.text(ax,x+27,y,f'{v:.2f}',color=m.INK if j==0 else m.GREY,ha='left',va='center')
    # one line, centred: what the bars measure, then the two keys, spaced by their measured widths
    r=fig.canvas.get_renderer(); inv=ax.transData.inverted()
    def width(t):
        b=t.get_window_extent(r); return inv.transform((b.x1,0))[0]-inv.transform((b.x0,0))[0]
    parts=[(None,'mean Dice'),(m.GREEN,'day in training'),(m.MID,'day held out')]
    key,pad,gap=3.2,1.8,6
    T=[m.text(ax,0,9,t,color=m.INK if c is None else m.GREY,ha='left',va='center') for c,t in parts]
    W=[width(t)+(0 if c is None else key+pad) for t,(c,_) in zip(T,parts)]
    x=m.CX-(sum(W)+gap*2)/2
    for t,w,(c,_) in zip(T,W,parts):
        if c is not None: ax.add_patch(Rectangle((x,9-key/2),key,key,fc=c,ec='none'))
        t.set_x(x+(0 if c is None else key+pad)); x+=w+gap
    m.save(fig,'zebrafish-shift')


if __name__ == '__main__':
    for t in ('light', 'dark'):
        m.use(t); fundus(); affect(); ger(); prune(); zebra()
