import cv2, numpy as np, json, sys
sys.path.insert(0,'/home/claude/work/scripts')
from rimfit import fit
from PIL import Image
S='/home/claude/site/site/img/cast/'
M={'kurama':'eb59770a','kanoko':'82ee3767','zarasha':'1bad1778','ikaruga':'bd393ca8','zeno':'57c4c28a','iroha':'53b3a9d8','kagari':'bfa1cd8f','shirou':'a7a27215','mizuki':'269a06ae','tsumugi':'900fde55'}
AL=json.load(open('/home/claude/work/up/align.json'))
out={}
for k,u in M.items():
    up=np.array(Image.open(f'/mnt/user-data/uploads/{u}-image.png').convert('RGBA'))
    old=np.array(Image.open(S+k+'/chara.webp').convert('RGBA'))
    A=np.array(AL[k],np.float32)
    P=cv2.warpAffine(up[...,3],A,(1597,1171))>128
    O=old[...,3]>60
    Pd=cv2.dilate(P.astype(np.uint8),np.ones((5,5)))>0
    R=O&~Pd
    best=(0,0,0)
    for dx in range(-5,60):
        for dy in range(-10,40):
            M2=np.float32([[1,0,dx],[0,1,dy]])
            Sh=cv2.warpAffine(P.astype(np.uint8),M2,(1597,1171))>0
            X=Sh&~Pd
            iou=(X&R).sum()/max(1,(X|R).sum())
            if iou>best[0]: best=(iou,dx,dy)
    iou,dx,dy=best
    Sh=cv2.warpAffine(P.astype(np.uint8),np.float32([[1,0,dx],[0,1,dy]]),(1597,1171))>0
    core=cv2.erode((Sh&~Pd&R).astype(np.uint8),np.ones((5,5)))>0
    r=fit(S+k+'/chara.webp',S+k+'/bg.webp',core) if core.sum()>500 else None
    print(k,'iou %.3f dx %d dy %d core %d'%(iou,dx,dy,core.sum()), r)
    out[k]=dict(dx=dx,dy=dy,iou=iou,fit=None if r is None else [r[0],r[1]])
json.dump(out,open('/home/claude/work/up/rim.json','w'),default=float)
