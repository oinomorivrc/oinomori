import cv2, numpy as np
from PIL import Image
S='/home/claude/site/site/img/cast/'; RAW='/home/claude/work/fig/raw/'; B='/home/claude/work/up/cast_backup/'
OW,OH=2396,1757
def raw_fg(k):
    im=Image.open(RAW+k+'.png').convert('RGBA'); W=3194
    return np.array(im.crop((2*(W+40),0,2*(W+40)+W,2342)).resize((OW,OH),Image.LANCZOS))
yy,xx=np.mgrid[0:OH,0:OW]
d=np.abs(xx-384)/179+np.abs(yy-511)/165
clean=None
inner=np.clip((0.775-d)/0.03,0,1)
clean=raw_fg('matsuyuki').astype(float)
for k,src in {'kurama':'matsuyuki','kanoko':'matsuyuki','zarasha':'kamui','ikaruga':'aoi'}.items():
    base=raw_fg(src).astype(float)
    Q=((d>0.70)&(d<1.08)&(xx>384)&(yy>511))[...,None]   # 枠の右下はどの札も役職の文字がかからない
    base=np.where(Q,clean,base)
    old=np.array(Image.open(B+k+'/bg.webp').convert('RGBA').resize((OW,OH),Image.LANCZOS)).astype(float)
    dark=np.clip((140-old[...,:3].max(-1))/60,0,1)*(d<0.97)   # 菱形の枠にかかる文字の墨
    dark=cv2.GaussianBlur(cv2.dilate(dark.astype(np.float32),np.ones((3,3))),(3,3),0)
    m=np.maximum(inner,dark*(d<0.99))[...,None]
    out=(base*(1-m)+old*m).round().astype(np.uint8)
    Image.fromarray(out).save(S+k+'/fg.webp',quality=86,method=6,alpha_quality=100)
    print(k,'ok')
