import cv2,numpy as np,sys
src,dst=sys.argv[1:3]; e=cv2.imread(src,-1).astype(np.float32); H,W=e.shape[:2]; k=W/1600; a=e[...,3]/255; rgb=e[...,:3]
Y,X=np.mgrid[0:H,0:W].astype(np.float32); X/=k; Y=Y/k+270
sh=np.clip((14-rgb.max(2))/8,0,1)*(a<.975)          # тінь на землі
sol=(a>.98)&(rgb.max(2)>25)&(Y<672); b=np.where(sol.any(0),(H-1-np.argmax(sol[::-1],0))/k+270,0); q=(X[0]>26)&(X[0]<790)
c=np.polyfit(X[0][q],b[q],2); w_=np.abs(np.polyval(c,X[0])-b)<3; c=np.polyfit(X[0][q&w_],b[q&w_],2); base=np.polyval(c,np.clip(X[0],20,806))+.6; print('base',base[int(30*k)],base[int(400*k)],base[int(780*k)],(q&w_).sum()/q.sum())
d=Y-base[None]; fade=np.where((X<1150)&(d>0),np.clip(1-d/85,0,1),1)
fade*=np.clip((848-Y)/26,0,1)
a=a*(1-sh)+a*.52*fade*sh
# трава перед цоколем і ніжками: нижній край не рівний, а сховане в травинках
r=np.random.RandomState(3); hgt=np.zeros(W,np.float32)
for i in range(1500):
    x=r.uniform(12,812)*k; w=r.uniform(.7,1.6)*k; h=r.uniform(.25,1)**1.3*np.interp(x/k,[20,806],[9,4]); xs=np.arange(int(max(0,x-w*2)),int(min(W,x+w*2+1))); hgt[xs]=np.maximum(hgt[xs],h*np.clip(1-np.abs(xs-x)/(w*2),0,1))
m=np.clip((d+hgt[None])*k+.5,0,1)*(X<812)*(d<2.5)*(1-sh); rgb=rgb*(1-m[...,None]); a=a*(1-m)+.4*m   # травинки в тіні цоколя
for x0,x1,yb in((1308,1328,846),(1408,1430,846)):
    hg=np.zeros(W,np.float32)
    for i in range(26): x=r.uniform(x0,x1)*k; w=r.uniform(.7,1.4)*k; h=r.uniform(2,9); xs=np.arange(int(x-w*2),int(x+w*2+1)); hg[xs]=np.maximum(hg[xs],h*np.clip(1-np.abs(xs-x)/(w*2),0,1))
    z=(X>x0)&(X<x1); a*=1-np.clip((Y-yb+hg[None])*k+.5,0,1)*z
out=np.dstack([rgb,np.clip(a,0,1)*255]).round().astype(np.uint8); cv2.imwrite(dst,out,[cv2.IMWRITE_WEBP_QUALITY,92])
