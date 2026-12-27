import cv2, numpy as np, json, sys
from PIL import Image
S='/home/claude/site/site/img/cast/'
M={'kurama':'eb59770a','kanoko':'82ee3767','zarasha':'1bad1778','ikaruga':'bd393ca8','zeno':'57c4c28a','iroha':'53b3a9d8','kagari':'bfa1cd8f','shirou':'a7a27215','mizuki':'269a06ae','tsumugi':'900fde55'}
sift=cv2.SIFT_create(8000)
res={}
for k,u in M.items():
    up=np.array(Image.open(f'/mnt/user-data/uploads/{u}-image.png').convert('RGBA'))
    old=np.array(Image.open(S+k+'/chara.webp').convert('RGBA'))
    def g(a):
        rgb=a[...,:3].astype(np.float32); al=a[...,3:4]/255.
        return cv2.cvtColor((rgb*al+128*(1-al)).astype(np.uint8),cv2.COLOR_RGB2GRAY), (a[...,3]>200).astype(np.uint8)*255
    g1,m1=g(up); g2,m2=g(old)
    k1,d1=sift.detectAndCompute(g1,cv2.erode(m1,np.ones((9,9)))); k2,d2=sift.detectAndCompute(g2,cv2.erode(m2,np.ones((9,9))))
    mt=cv2.BFMatcher().knnMatch(d1,d2,k=2)
    good=[a for a,b in mt if a.distance<0.75*b.distance]
    p1=np.float32([k1[a.queryIdx].pt for a in good]); p2=np.float32([k2[a.trainIdx].pt for a in good])
    A,inl=cv2.estimateAffinePartial2D(p1,p2,ransacReprojThreshold=2.0,maxIters=20000,confidence=0.999)
    inl=inl.ravel().astype(bool)
    err=np.linalg.norm((p1[inl]@A[:,:2].T+A[:,2])-p2[inl],axis=1)
    s=np.hypot(A[0,0],A[1,0]); rot=np.degrees(np.arctan2(A[1,0],A[0,0]))
    print(k,'matches',len(good),'inl',inl.sum(),'scale %.4f rot %.3f tx %.1f ty %.1f err %.2f'%(s,rot,A[0,2],A[1,2],np.median(err)))
    res[k]=A.tolist()
json.dump(res,open('/home/claude/work/up/align.json','w'))
