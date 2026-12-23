"""Pictures added to the Research page in December 2026, in the style of make_works.py (same canvas, themes, labels).
  fundus-concepts    IDRiD_46 (CC BY 4.0, doi 10.21227/H25W98) with the data set's lesion annotations
  affect             dialogue schematic; the four neutral subtypes
  evidence-recovery  a study question of the IJCARS 2026 paper (Table S1, github.com/vsi-lab/GER) and its answer yields, Table 2
  token-pruning      accuracy changes of the Asilomar 2026 paper, Table I and Fig. 3
  zebrafish-shift    sections and mean Dice of the SPIE BiOS 2027 paper
  efficient-segmentation  predictions of Lightweight TransUNet; mean Dice over three datasets against throughput
Run from the repository root:  python3 _build/figures/make_works_evidence.py
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image
from matplotlib.patches import Circle, Rectangle
import make_works as m


def fundus():
    # one eye with diabetic retinopathy (IDRiD_46, CC BY 4.0) and close-ups of the four lesion types; the outlines are the
    # data set's own pixel annotations, not output of our models
    fig,ax=m.tile(); d=46; c=45; S=m.SRC
    ph=plt.imread(os.path.join(S,'idrid46.jpg'))/255.; n=len(ph); yy,xx=np.mgrid[-1:1:n*1j,-1:1:n*1j]
    m.show(ax,np.dstack([ph,np.clip((.995-np.hypot(xx,yy))*150,0,1)]),1,c-d/2,d,d)
    J=json.load(open(os.path.join(S,'idrid46-contours.json'))); w=26
    for k,(key,name) in enumerate((('MA','microaneurysms'),('HE','hemorrhages'),('EX','hard exudates'),('SE','soft exudates'))):
        x=67-w/2+(k%2)*35; y=(50.5 if k<2 else 13.5)
        im=plt.imread(os.path.join(S,f'idrid46-{key}.jpg'))/255.; m.show(ax,im,x,y,w,w)
        for q in J[key]:
            q=np.array(q+q[:1],float)/480; inner=(q>.004).all(1)&(q<.996).all(1); q[~inner]=np.nan
            ax.plot(x+q[:,0]*w,y+(1-q[:,1])*w,color='white',lw=1.0,zorder=4)
        m.text(ax,x+w/2,y-1.6,name)
    m.save(fig,'fundus-concepts')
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
    # above, one study question (Table S1, PMC9297612) with its propositions (filled) and qualifications (open);
    # below, complete and citation-supported answers of 15, Table 2, at three evidence limits
    fig,ax=m.tile()
    m.text(ax,4,88,'How much carbohydrate drink is\nallowed before surgery, and when?',color=m.INK,ha='left',size=17,linespacing=1.25)
    for y,p,x1,Q in((66,'800 mL',27,[(66,'the night before')]),(53.5,'at most 400 mL',41,[(57.5,'the day of surgery'),(49.5,'until 2 h before surgery')])):
        ax.add_patch(Circle((6,y),1.6,fc=m.GREEN,ec='none')); m.text(ax,10.5,y,p,color=m.INK,ha='left',va='center')
        for yq,q in Q:
            ax.plot([x1,57.9],[y,yq],color=m.MID,lw=1.1,zorder=1); ax.add_patch(Circle((59.6,yq),1.6,fc=m.GROUND,ec=m.GREEN,lw=1.4,zorder=4)); m.text(ax,64,yq,q,ha='left',va='center')
    ax.plot([4,116],[42.5,42.5],color=m.RULE,lw=1)
    m.text(ax,4,36.5,'complete, supported answers of 15',color=m.INK,ha='left',va='center')
    R=[('lexical',(11,13,15)),('text plan',(14,15,15)),('graph',(13,15,15))]
    X=(27,58,89); w=20
    for x,h in zip(X,('800','1,600','3,200')): m.text(ax,x,6.5,h,ha='left',va='center')
    m.text(ax,4,6.5,'characters',ha='left',va='center')
    for k,(n,v) in enumerate(R):
        y=28.5-k*7
        m.text(ax,4,y,n,color=m.INK if k==2 else m.GREY,ha='left',va='center')
        for x,c in zip(X,v):
            ax.add_patch(Rectangle((x,y-1.6),w,3.2,fc=m.TRACK,ec='none')); ax.add_patch(Rectangle((x,y-1.6),w*c/15,3.2,fc=m.GREEN if k==2 else m.MID,ec='none'))
            m.text(ax,x+w+1.8,y,str(c),color=m.INK if k==2 else m.GREY,ha='left',va='center')
    m.save(fig,'evidence-recovery')
def prune():
    # two photographs under ImageNet-C corruptions (Python package imagecorruptions, 224 x 224, severity 3, numpy seed 3):
    # shift-car, Udacity CarND-Advanced-Lane-Lines (MIT), project_video.mp4 at 11 s, cropped, colour softened, plate blanked;
    # shift-sea, photograph by EJL. The numbers are the paper's, at severity 5: the two largest gains and both losses of eight
    fig,ax=m.tile(); w,g=21.6,2
    im=lambda a,n:np.asarray(Image.open(os.path.join(m.SRC,f'shift-{a}-{n}.png')).convert('RGB'))
    for k,(f,n,v) in enumerate((('clean','Original',None),('contrast','Contrast',7.99),('fog','Fog',5.32),('jpeg','JPEG',-1.32),('brightness','Brightness',-2.86))):
        x=2+k*(w+g)
        m.text(ax,x+w/2,72.5,n,color=m.INK if v is None else m.GREY,va='center')
        m.show(ax,im('car',f),x,47,w,w); m.show(ax,im('sea',f),x,47-g-w,w,w)
        if v is not None: m.text(ax,x+w/2,18.5,f'{v:+.1f}'.replace('-','\u2212'),color=m.INK,va='center')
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


def segmentation():
    # Dice on Synapse, ACDC and Cataract-1K, then images per second
    T={'TransUNet':(77.23,89.53,93.12,238.88),
     'SwinUNet':(76.24,89.81,90.60,149.84),
     'MISSFormer':(71.38,86.66,90.38,239.90),
     'H2Former':(78.68,89.47,93.02,203.45),
     'TransCASCADE':(77.32,89.54,90.47,195.85),
     'VM-UNet':(78.61,90.00,79.02,240.49),
     'AD2Former':(80.96,90.57,94.14,49.81),
     'ours':(79.19,90.04,93.36,457.41),
     '4-bit':(78.83,90.15,93.25,487.50)}
    f,ax=m.tile(); w,h=31,21.5
    for k,(p,n) in enumerate((('ct','abdominal CT'),('mr','cardiac MR'),('cataract','cataract surgery'))):
        y=66-k*28.7
        m.show(ax,np.asarray(Image.open(os.path.join(m.SRC,f'segmentation-{p}.png')).convert('RGB')),2,y,w,h); m.text(ax,2+w/2,y-1.2,n)
    x0,x1,y0,y1=53,114,17,76
    X=lambda t:x0+t/500*(x1-x0); Y=lambda d:y0+(d-82)/8*(y1-y0)
    ax.plot([x0,x1],[y0]*2,color=m.MID,lw=1); ax.plot([x0]*2,[y0,y1],color=m.MID,lw=1)
    for d in(82,84,86,88,90): m.text(ax,x0-2,Y(d),str(d),ha='right',va='center')
    for t in(0,250,500): m.text(ax,X(t),y0-2,str(t))
    m.text(ax,(x0+x1)/2,y0-9,'images per second'); m.text(ax,x0-7,y1+7,'mean Dice (%)',color=m.INK,ha='left',va='center')
    pts={n:(X(v[3]),Y(sum(v[:3])/3)) for n,v in T.items()}
    ax.plot(*zip(*[pts[n] for n in('AD2Former','ours','4-bit')]),color=m.GREEN,lw=1,ls=(0,(4,3)),zorder=2)
    for n,(x,y) in pts.items():
        o=n in('ours','4-bit'); ax.scatter([x],[y],s=95 if o else 60,color=m.GREEN if o else m.MID,edgecolors='none',zorder=3)
    x,y=pts['AD2Former']; m.text(ax,x-1,y+4.5,'AD2Former',ha='left',va='center')
    x,y=pts['TransUNet']; m.text(ax,x+2.5,y-.5,'TransUNet',ha='left',va='center')
    x,y=pts['4-bit']; m.text(ax,x1+3,y+8,'Lightweight',color=m.INK,ha='right',va='center')
    m.save(f,'efficient-segmentation')


if __name__ == '__main__':
    for t in ('light', 'dark'):
        m.use(t); fundus(); affect(); ger(); prune(); zebra(); segmentation()
