import cv2, numpy as np, json, os
from PIL import Image
S='/home/claude/site/site/img/cast/'
RAW='/home/claude/work/fig/raw/'
OW,OH=2396,1757; s=OW/1597
M={'kurama':'eb59770a','kanoko':'82ee3767','zarasha':'1bad1778','ikaruga':'bd393ca8','zeno':'57c4c28a','iroha':'53b3a9d8','kagari':'bfa1cd8f','shirou':'a7a27215','mizuki':'269a06ae','tsumugi':'900fde55'}
AL=json.load(open('/home/claude/work/up/align.json')); RIM=json.load(open('/home/claude/work/up/rim.json'))
PRESET={'kurama':(255,246,247,207/255),'kagari':(218,218,218,185/255)}
os.makedirs('/home/claude/work/up/out',exist_ok=True)
def raw_fg(k):
    im=Image.open(RAW+k+'.png').convert('RGBA'); W=3194
    return np.array(im.crop((2*(W+40),0,2*(W+40)+W,2342)).resize((OW,OH),Image.LANCZOS))
yy,xx=np.mgrid[0:OH,0:OW]
d=np.abs(xx-384)/179+np.abs(yy-511)/165
inner=np.clip((0.775-d)/0.03,0,1)[...,None]   # 菱形の内側（白地の部分）だけ
def put_inner(base,src):
    b=base.astype(float); sr=src.astype(float)
    # src側も不透明として扱う（白地は不透明）
    out=b*(1-inner)+sr*inner
    return out.round().astype(np.uint8)
fgcache={}
def fg_for(k):
    if k=='kagari': return 'img/cast/matsuyuki/fg.webp'
    if k in('shirou','mizuki','tsumugi'): return 'img/cast/natsume/fg.webp'
    if k in('zeno','iroha'):
        p='img/cast/zeno/fg.webp'
        if p not in fgcache:
            out=put_inner(raw_fg('kyou'),raw_fg('shion'))
            Image.fromarray(out).save('/home/claude/site/site/'+p,quality=86,method=6,alpha_quality=100); fgcache[p]=1
        return p
    src={'kurama':'matsuyuki','kanoko':'matsuyuki','zarasha':'kamui','ikaruga':'aoi'}[k]
    base=raw_fg(src)
    old=np.array(Image.open(S+k+'/bg.webp').convert('RGBA').resize((OW,OH),Image.LANCZOS))
    out=put_inner(base,old)
    p=f'img/cast/{k}/fg.webp'
    Image.fromarray(out).save('/home/claude/site/site/'+p,quality=86,method=6,alpha_quality=100)
    return p
def chara(k):
    up=np.array(Image.open(f'/mnt/user-data/uploads/{M[k]}-image.png').convert('RGBA')).astype(np.float32)
    A=np.array(AL[k],np.float64)
    sc=np.hypot(A[0,0],A[1,0]); rot=np.arctan2(A[1,0],A[0,0])
    if abs(np.degrees(rot))<0.05: A[:,:2]=[[sc,0],[0,sc]]
    A2=(A*s).astype(np.float32)
    al=up[...,3:4]/255.; pre=np.dstack([up[...,:3]*al, up[...,3]])
    w=cv2.warpAffine(pre,A2,(OW,OH),flags=cv2.INTER_LANCZOS4,borderValue=0)
    w=np.clip(w,0,255); a=w[...,3]/255.
    rgb=np.where(a[...,None]>0, w[...,:3]/np.maximum(a[...,None],1e-6),0)
    out_a=a.copy(); out_rgb=rgb*a[...,None]
    r=RIM[k]
    if k!='shirou':
        C,ra=(PRESET[k][:3],PRESET[k][3]) if k in PRESET else (np.clip(r['fit'][1],0,255),r['fit'][0])
        ra=min(ra,1.0)
        T=np.float32([[1,0,r['dx']*s],[0,1,r['dy']*s]])
        sh=cv2.warpAffine(a.astype(np.float32),T,(OW,OH),flags=cv2.INTER_LINEAR)*ra
        # 人物（上）を縁（下）に重ねる
        out_a=a+sh*(1-a)
        out_rgb=rgb*a[...,None]+np.array(C,np.float32)*(sh*(1-a))[...,None]
        info=(tuple(round(float(c)) for c in C),round(float(ra),3),r['dx'],r['dy'])
    else: info='縁なし'
    res=np.dstack([np.where(out_a[...,None]>0,out_rgb/np.maximum(out_a[...,None],1e-6),0),out_a*255])
    res=np.clip(res.round(),0,255).astype(np.uint8)
    p=f'img/cast/{k}/chara.webp'
    Image.fromarray(res).save('/home/claude/site/site/'+p,quality=88,method=6,alpha_quality=100)
    return p,info
result={}
for k in M:
    cp,info=chara(k); fp=fg_for(k)
    bg='img/cast/kouka/bg.webp' if k in('shirou','mizuki','tsumugi') else 'img/cast/aoi/bg.webp'
    result[k]=dict(chara=cp,fg=fp,bg=bg); print(k,info,fp,bg)
json.dump(result,open('/home/claude/work/up/out/result.json','w'))
