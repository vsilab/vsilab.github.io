# Token pruning on the home banner, computed: ViT-B/16 (ImageNet-21k+1k, timm release jx_vit_base_p16_224-80ecf9dd.pth),
# EViT-style keep rate 0.7 after layers 4, 7 and 10, ranked by class-token attention averaged over heads.
# Run from the repository root: python3 _build/pruning/evit.py path/to/jx_vit_base_p16_224-80ecf9dd.pth
import sys, torch, torch.nn.functional as F, numpy as np, json
from PIL import Image
torch.set_grad_enabled(False)
sd=torch.load(sys.argv[1],map_location='cpu')
D,Hh,L=768,12,12
def ln(x,p): return F.layer_norm(x,(D,),sd[p+'.weight'],sd[p+'.bias'])
def attn(x,b):
    B,N,_=x.shape
    qkv=F.linear(x,sd[b+'.attn.qkv.weight'],sd[b+'.attn.qkv.bias']).reshape(B,N,3,Hh,D//Hh).permute(2,0,3,1,4)
    q,k,v=qkv[0],qkv[1],qkv[2]
    a=(q@k.transpose(-2,-1))*(D//Hh)**-0.5; a=a.softmax(-1)
    o=(a@v).transpose(1,2).reshape(B,N,D)
    return F.linear(o,sd[b+'.attn.proj.weight'],sd[b+'.attn.proj.bias']), a
def mlp(x,b): return F.linear(F.gelu(F.linear(x,sd[b+'.mlp.fc1.weight'],sd[b+'.mlp.fc1.bias'])),sd[b+'.mlp.fc2.weight'],sd[b+'.mlp.fc2.bias'])
im=Image.open('assets/home/tokens-victory.webp').convert('RGB').resize((192,256),Image.BICUBIC)
x=torch.tensor(np.array(im),dtype=torch.float32).permute(2,0,1)[None]/255; x=(x-.5)/.5
t=F.conv2d(x,sd['patch_embed.proj.weight'],sd['patch_embed.proj.bias'],stride=16)  # 1,768,16,12
gh,gw=t.shape[2],t.shape[3]; t=t.flatten(2).transpose(1,2)
pe=sd['pos_embed']; cls_pe,grid=pe[:,:1],pe[:,1:].reshape(1,14,14,D).permute(0,3,1,2)
grid=F.interpolate(grid,size=(gh,gw),mode='bicubic',align_corners=False).permute(0,2,3,1).reshape(1,gh*gw,D)
x=torch.cat([sd['cls_token']+cls_pe,t+grid],1)
idx=torch.arange(gh*gw)           # which original patches are still present
drop_stage=np.zeros(gh*gw,int); drop_score=np.zeros(gh*gw)
first_cls=None
for i in range(L):
    b=f'blocks.{i}'
    o,a=attn(ln(x,b+'.norm1'),b); x=x+o; x=x+mlp(ln(x,b+'.norm2'),b)
    cls_att=a[0,:,0,1:].mean(0)    # attention from the class token to each remaining patch, averaged over heads
    if i in (3,6,9):               # EViT: keep the top 70% of patches by class-token attention after layers 4, 7, 10
        n=cls_att.numel(); k=int(np.ceil(0.7*n))
        order=torch.argsort(cls_att,descending=True)
        keep,gone=order[:k],order[k:]
        st={3:1,6:2,9:3}[i]
        g=idx[gone].numpy(); drop_stage[g]=st
        sc=cls_att[gone].numpy(); drop_score[g]=(sc-sc.min())/(np.ptp(sc)+1e-9)
        keep_sorted=torch.sort(keep).values
        x=torch.cat([x[:,:1],x[:,1:][:,keep_sorted]],1); idx=idx[keep_sorted]
logits=F.linear(ln(x,'norm')[:,0],sd['head.weight'],sd['head.bias'])
print('top5 classes',logits.topk(5).indices.tolist())
print('kept to the end',(drop_stage==0).sum(),'dropped per stage',[(drop_stage==s).sum() for s in (1,2,3)])
for r in range(gh): print(''.join('#' if drop_stage[r*gw+c]==0 else str(drop_stage[r*gw+c]) for c in range(gw)))
json.dump({'stage':drop_stage.tolist(),'order':np.round(1-drop_score,3).tolist()},open('_build/pruning/evit.json','w'))
