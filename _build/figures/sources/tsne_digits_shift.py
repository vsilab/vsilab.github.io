# Real t-SNE of ViT-B/16 class-token features: handwritten digits (scikit-learn), clean (source) vs blurred + noisy +
# low-contrast copies of other images of the same digits (target).
import torch, torch.nn.functional as F, numpy as np, json
from sklearn.datasets import load_digits
from sklearn.manifold import TSNE
from scipy.ndimage import gaussian_filter
torch.set_grad_enabled(False); torch.set_num_threads(2)
sd=torch.load('vitw/jx_vit_base_p16_224.pth',map_location='cpu'); D,Hh=768,12
def ln(x,p): return F.layer_norm(x,(D,),sd[p+'.weight'],sd[p+'.bias'])
def block(x,b):
    h=ln(x,b+'.norm1'); B,N,_=h.shape
    qkv=F.linear(h,sd[b+'.attn.qkv.weight'],sd[b+'.attn.qkv.bias']).reshape(B,N,3,Hh,D//Hh).permute(2,0,3,1,4)
    a=((qkv[0]@qkv[1].transpose(-2,-1))*(D//Hh)**-0.5).softmax(-1)
    x=x+F.linear((a@qkv[2]).transpose(1,2).reshape(B,N,D),sd[b+'.attn.proj.weight'],sd[b+'.attn.proj.bias'])
    h=ln(x,b+'.norm2'); return x+F.linear(F.gelu(F.linear(h,sd[b+'.mlp.fc1.weight'],sd[b+'.mlp.fc1.bias'])),sd[b+'.mlp.fc2.weight'],sd[b+'.mlp.fc2.bias'])
def feats(imgs):
    out=[]
    for i in range(0,len(imgs),24):
        x=torch.tensor(imgs[i:i+24],dtype=torch.float32)[:,None].repeat(1,3,1,1)
        x=F.interpolate(x,size=(224,224),mode='bilinear',align_corners=False); x=(x-.5)/.5
        t=F.conv2d(x,sd['patch_embed.proj.weight'],sd['patch_embed.proj.bias'],stride=16).flatten(2).transpose(1,2)
        z=torch.cat([sd['cls_token'].expand(len(t),-1,-1),t],1)+sd['pos_embed']
        for k in range(12): z=block(z,f'blocks.{k}')
        out.append(ln(z,'norm')[:,0].numpy())
    return np.concatenate(out)
d=load_digits(); rng=np.random.default_rng(0)
classes=[0,3,7]; per=55
src,tgt,ys,yt=[],[],[],[]
for c in classes:
    idx=rng.permutation(np.where(d.target==c)[0])
    for i in idx[:per]: src.append(1-d.images[i]/16); ys.append(c)          # dark digit on light ground
    for i in idx[per:2*per]:
        im=gaussian_filter(d.images[i]/16,.9); im=im*.55+rng.normal(0,.12,im.shape)   # blurred, low contrast, noisy
        tgt.append(np.clip(1-im,0,1)); yt.append(c)
F_=feats(np.array(src+tgt))
E=TSNE(2,perplexity=30,init='pca',random_state=0).fit_transform(F_)
n=len(src)
json.dump({'xy':np.round(E,3).tolist(),'cls':ys+yt,'dom':[0]*n+[1]*len(tgt),
           'ex_src':{str(c):np.round(src[ys.index(c)],3).tolist() for c in classes},'ex_tgt':{str(c):np.round(tgt[yt.index(c)],3).tolist() for c in classes}},open('tsne.json','w'))
# a simple check of what the shift does: nearest-centroid classifier fit on source features
cent={c:F_[:n][np.array(ys)==c].mean(0) for c in classes}
pred=lambda X:[classes[int(np.argmin([np.linalg.norm(x-cent[c]) for c in classes]))] for x in X]
print('source acc',np.mean(np.array(pred(F_[:n]))==np.array(ys)),'target acc',np.mean(np.array(pred(F_[n:]))==np.array(yt)))
