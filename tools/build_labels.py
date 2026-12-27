"""札を部品（役職名・菱形・属性の一文字）に分け、全員同じ順番で組み直す。"""
import numpy as np, json, cv2
from PIL import Image
SITE='/home/claude/site/site/'; RAW='/home/claude/work/fig/raw/'; OUT='/home/claude/work/lab/'
OW,OH=2396,1757; W=3194
yy,xx=np.mgrid[0:OH,0:OW].astype(np.float32)
d=np.abs(xx-384)/179+np.abs(yy-511)/165
def panel(k,n):
    im=Image.open(RAW+k+'.png').convert('RGBA')
    return np.array(im.crop((n*(W+40),0,n*(W+40)+W,2342)).resize((OW,OH),Image.LANCZOS)).astype(np.float32)
def comp(bg,fg):
    a=fg[...,3:4]/255.; return bg[...,:3]*(1-a)+fg[...,:3]*a
REBUILT={'aoi','iori','juri','kamui','kiyokage','kouka','kyou','matsuyuki','misato','natsume','shion'}
# 1) 墨の層（札の範囲を除いた恭の前景＝青海波なし）
ink=panel('kyou',2); ink[:760,:760]=0
# 2) 菱形（夏梅の菱形から、黒い墨＝役職名・文字を除き、内側を白で埋める）
src=panel('natsume',2)
dm=np.zeros_like(src); R=d<1.10
dm[R]=src[R]
blk=(dm[...,3]>20)&(dm[...,:3].max(-1)<150)&(d>0.70)
dm[blk]=0
inner=d<0.80
paper=np.median(src[(d<0.6)&(src[...,:3].min(-1)>230)][:,:3],0)
dm[inner,:3]=paper; dm[inner,3]=255
np.save(OUT+'diamond.npy',dm.astype(np.uint8))
# 3) 役職名（菱形より外の部分。菱形の下に隠れる部分は使わない）
ROLE_SRC={'学徒':'aoi','通手':'juri','守刀':'kiyokage','霊災':'kamui','影喰':'kyou','夜返':'matsuyuki'}
rm=((xx<420)&(yy<560)&(d>0.93)).astype(np.float32)[...,None]
for r,k in ROLE_SRC.items():
    f=panel(k,2); f=f*rm
    # 役職名は黒い墨だけ（菱形の赤い枠は除く）
    red=(f[...,0]-f[...,1]>60)
    f[red]=0
    np.save(OUT+f'role_{k}.npy',f.astype(np.uint8))
print('paper',paper)

# ---- 組み立て ----
for k in ROLE_SRC.values():
    f=np.load(OUT+f'role_{k}.npy').astype(np.float32)
    f[f[...,:3].max(-1)>150]=0
    np.save(OUT+f'role_{k}.npy',f.astype(np.uint8))
s=open(SITE+'data/residents.js',encoding='utf-8').read()
i=s.index('window.CAST_MEDIA = '); j=s.index('\n};',i)+2
cm=json.loads(s[i+len('window.CAST_MEDIA = '):j])
ROLE={'juri':'通手','kiyokage':'守刀','kyou':'影喰','matsuyuki':'夜返','kanoko':'夜返','iori':'学徒','aoi':'学徒','shion':'守刀','kamui':'霊災','kurama':'夜返','natsume':'通手','misato':'通手','kouka':'霊災','zarasha':'霊災','zeno':'影喰','kagari':'夜返','tsumugi':'通手','iroha':'影喰','ikaruga':'学徒','shirou':'通手','mizuki':'通手'}
def label_src(k):
    if k in REBUILT: return comp(panel(k,0),panel(k,2))
    bg=np.array(Image.open(SITE+cm[k]['bg']).convert('RGBA')).astype(np.float32)
    fg=np.array(Image.open(SITE+cm[k]['fg']).convert('RGBA')).astype(np.float32)
    return comp(bg,fg)
am=((d<0.78)|((xx>384)&(yy>511)&(d<1.05))).astype(np.float32)
dm=np.load(OUT+'diamond.npy').astype(np.float32)
def over(dst,src):
    a=src[...,3:4]/255.; da=dst[...,3:4]/255.
    oa=a+da*(1-a)
    rgb=(src[...,:3]*a+dst[...,:3]*da*(1-a))/np.maximum(oa,1e-6)
    return np.dstack([rgb,oa[...,0]*255])
res={}
for k in cm:
    c=label_src(k)[:800,:800]
    mx=c.max(-1)
    alpha=np.clip((235-mx)/(235-45),0,1)*am[:800,:800]
    ch=np.zeros((OH,OW,4),np.float32); ch[:800,:800,:3]=25; ch[:800,:800,3]=alpha*255
    role=np.load(OUT+f'role_{ {"学徒":"aoi","通手":"juri","守刀":"kiyokage","霊災":"kamui","影喰":"kyou","夜返":"matsuyuki"}[ROLE[k]] }.npy').astype(np.float32)
    fg=ink.copy()
    fg=over(fg,role); fg=over(fg,dm); fg=over(fg,ch)
    out=np.clip(fg.round(),0,255).astype(np.uint8)
    p=f'img/cast/{k}/fg.webp'
    Image.fromarray(out).save(SITE+p,quality=86,method=6,alpha_quality=100)
    np.save(OUT+f'attr_{k}.npy',(alpha*255).astype(np.uint8))
    res[k]=p; print(k,ROLE[k],'done')
json.dump(res,open(OUT+'fg.json','w'))
