import cv2, numpy as np, json, sys
from PIL import Image
S='/home/claude/site/site/img/cast/'
def fit(chara_path,bg_path,R,scale=1):
    c=Image.open(chara_path).convert('RGBA'); b=Image.open(bg_path).convert('RGBA').resize(c.size)
    comp=b.copy(); comp.alpha_composite(c)
    o=np.array(comp)[...,:3][R].astype(float); g=np.array(b)[...,:3][R].astype(float)
    res=[]
    X=np.c_[g.ravel(), np.ones(g.size)]
    sl,ic=np.linalg.lstsq(X,o.ravel(),rcond=None)[0]
    a=1-sl; C=[]
    for ch in range(3):
        C.append((o[:,ch]-(1-a)*g[:,ch]).mean()/a)
    return a,C
if __name__=='__main__':
    # validation on rebuilt: rim mask = alpha in (100..230) and low saturation
    for k in ['matsuyuki','kyou','aoi','shion','kouka']:
        a=np.array(Image.open(S+k+'/chara.webp').convert('RGBA')).astype(int)
        R=(a[...,3]>120)&(a[...,3]<230)&(a[...,:3].std(-1)<6)
        R=cv2.erode(R.astype(np.uint8),np.ones((3,3)))>0
        bgp=S+k+'/bg.webp'
        import os
        if not os.path.exists(bgp): bgp=S+'aoi/bg.webp'
        print(k,R.sum(),fit(S+k+'/chara.webp',bgp,R), 'true', np.median(a[R],0))
