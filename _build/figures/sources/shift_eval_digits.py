import torch, numpy as np, json
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
from scipy.ndimage import gaussian_filter
exec(open('tsne_feat.py').read().split("d=load_digits()")[0])   # ViT helpers: sd, ln, block, feats
d=load_digits(); rng=np.random.default_rng(1)
classes=[0,3,7]; idx={c:rng.permutation(np.where(d.target==c)[0]) for c in classes}
tr=[(1-d.images[i]/16,c) for c in classes for i in idx[c][:60]]
te=[(d.images[i]/16,c) for c in classes for i in idx[c][60:115]]
def degrade(im,sev,r):
    b=[0,.4,.7,.9,1.1,1.4][sev]; a=[1,.85,.7,.55,.45,.35][sev]; n=[0,.04,.08,.12,.16,.2][sev]
    im=gaussian_filter(im,b) if b else im
    return np.clip(1-(im*a+r.normal(0,n,im.shape)),0,1)
Xtr=feats(np.array([t[0] for t in tr])); ytr=np.array([t[1] for t in tr])
clf=LogisticRegression(max_iter=2000,C=1.0).fit(Xtr,ytr)
out={'sev':[],'acc':[],'rc':{}}
for sev in range(6):
    r=np.random.default_rng(100+sev)
    X=feats(np.array([degrade(t[0],sev,r) for t in te])); y=np.array([t[1] for t in te])
    P=clf.predict_proba(X); pred=clf.classes_[P.argmax(1)]; conf=P.max(1); err=(pred!=y).astype(float)
    out['sev'].append(sev); out['acc'].append(float(1-err.mean()))
    o=np.argsort(-conf); cov=np.arange(1,len(o)+1)/len(o); risk=np.cumsum(err[o])/np.arange(1,len(o)+1)
    out['rc'][sev]={'cov':cov.round(4).tolist(),'risk':risk.round(4).tolist(),'conf':float(conf.mean())}
    print(sev,'acc',round(1-err.mean(),3),'mean conf',round(conf.mean(),3))
json.dump(out,open('shift_eval.json','w'))
