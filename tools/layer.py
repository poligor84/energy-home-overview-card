"""Шар обладнання з рендера scene.py у файл картки: тінь на землі, трава або замет біля цоколя й ніжок лічильника.
Запуск: python3 layer.py eq.png ../equip-winter-day.webp [winter]. Рендер off і wall вужчий (лише навіс), тут його доповнено до повного кадру."""
import cv2,numpy as np,os,sys
src,dst=sys.argv[1:3]; WI=len(sys.argv)>3; DARK='evening' in dst or 'night' in dst; e=cv2.imread(src,-1).astype(np.float32); H=e.shape[0]; W=round(H*1600/630); k=W/1600
if e.shape[1]<W: e=np.pad(e,((0,0),(0,W-e.shape[1]),(0,0)))
a=e[...,3]/255; rgb=e[...,:3]; Y,X=np.mgrid[0:H,0:W].astype(np.float32); X/=k; Y=Y/k+270; r=np.random.RandomState(3)
ss=lambda p,q,v:(lambda t:t*t*(3-2*t))(np.clip((v-p)/(q-p),0,1))
def n1(x,s,seed):   # плавний шум уздовж цоколя
    v=np.random.RandomState(seed).rand(4096); u=np.asarray(x)/s+50; i=np.floor(u).astype(int); f=u-i; f=f*f*(3-2*f); return v[i]*(1-f)+v[i+1]*f
sh=np.clip((14-rgb.max(2))/8,0,1)*(a<.975)*(cv2.dilate((a>=.975).astype(np.uint8),np.ones((3,3),np.uint8))==0)          # тінь на землі; згладжений край чорних кабелів не тінь
c=np.polyfit([30,400,780],[658.62,619.23,578.77],2); low=lambda x:np.polyval(c,np.clip(x,20,806))+.6; d=Y-low(X[0])[None]
w_=ss(0,1,(1240-X)/260); fade=np.where(d>0,1-w_*(1-np.clip(1-d/85,0,1)),1)*(.35 if 'evening' in dst else 1)*np.clip((848-Y)/26,0,1)
g=np.zeros((630+80,1600+80),np.uint8)   # тінь плавно зникає до країв відрендерених ділянок (regs у scene.py), інакше на землі видно їхні межі; край кадру не межа
for x0,y0,x1,y1 in((0,290,870,725),(870,445,1225,665),(1225,440,1500,850),(1500,270,1600,850)): g[y0-270+40:y1-270+40,(x0+40 if x0 else 0):(x1+40 if x1<1600 else 1680)]=1
g=cv2.distanceTransform(g,cv2.DIST_L2,5)[40:-40,40:-40]; fade=fade*cv2.resize(ss(1,46,g).astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR)
OFF=os.path.basename(dst).startswith('off-')   # off лежить поверх equip, де тінь уже є: вдруге її не накладаємо
a=a*(1-sh)+a*(0 if OFF else .46 if WI else .52)*fade*sh
SHC=np.array([96,60,34] if not DARK else [40,22,10],np.float32)
if WI: rgb=rgb*(1-sh[...,None])+SHC*sh[...,None]   # на снігу тінь синя
LEG=((1308,1328,846),(1408,1430,846))
if WI:   # замет: м'яка нерівна лінія, сніг фону закриває низ
    x=X[0]; top=1.8+4.2*n1(x,46,1)*n1(x,130,2)*1.5+.9*n1(x,9,3)+.35*n1(x,2.6,4); m=ss(-.45,.45,d+top[None])*(X<812); m*=1-sh*(d>3)   # нижче цоколя лишаємо справжню тінь, сам край цоколя замет закриває повністю, навіть коли вночі він чорний як тінь
    for x0,x1,yb in LEG: u=(X-(x0+x1)/2)/(x1-x0); m=np.maximum(m,ss(-.5,.5,Y-yb+5.5*np.exp(-(u/.75)**2)*(.9+.2*n1(X[0],3,5))[None])*(X>x0-2)*(X<x1+2))
    yi=np.clip(((low(x)+3.5-270)*k).astype(int),0,H-1); sa=(a*sh)[yi,np.arange(W)]; sa=cv2.GaussianBlur(sa[None].astype(np.float32),(0,0),3*k)[0]*(x<812)   # тінь цоколя лежить і на заметі
    rgb=rgb*(1-m[...,None])+SHC*m[...,None]; a=a*(1-m)+sa[None]*m
    for x0,x1,yb in () if OFF else LEG:   # м'яка тінь у заметі під ніжкою
        g=.34*np.exp(-((X-(x0+x1)/2-5)/21)**2-((Y-yb+1)/4.2)**2); o_=a+g*(1-a); rgb=(rgb*a[...,None]+SHC*(g*(1-a))[...,None])/np.maximum(o_,1e-4)[...,None]; a=o_
else:    # окремі вигнуті травинки, купками
    q=4 if k<2 else 2; B=np.zeros((H*q,W*q),np.uint8); P=lambda x,y:(x*k*q*16,(y-270)*k*q*16)
    def blade(x,y,h,w,lean):
        t=np.linspace(0,1,7); cx=x+lean*h*t**1.8; cy=y-h*t*(1-.10*abs(lean)*t); hw=w*(1-t)**.75*.5; p=np.concatenate([np.stack([cx-hw,cy],1),np.stack([cx+hw,cy],1)[::-1]]); cv2.fillPoly(B,[np.array([P(*v) for v in p]).round().astype(np.int32)],255,cv2.LINE_AA,4)
    for i in range(3400):
        x=r.uniform(12,812); s=np.interp(x,[20,806],[1.,.55]); cl=n1(x,17,7)*n1(x,60,8)*2; h=(1.6+9.5*r.rand()**1.9*cl+2.2*r.rand())*s; blade(x,low(x)+1.5,h,r.uniform(.7,1.5)*s,r.normal(0,.38))
    for x0,x1,yb in LEG:
        for i in range(46): blade(r.uniform(x0-1,x1+1),yb+1.5,r.uniform(2,10)*r.uniform(.5,1),r.uniform(.7,1.3),r.normal(0,.35))
    g=cv2.resize(B,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255; near=(X<812)|(X>1290); g=np.maximum(g*near,((d>.3)&(d<2.5)&(X<812))*1.); m=g*(1-sh); cs=.30*ss(9,0,np.abs(d+3))   # травинки в легкій тіні цоколя
    rgb=rgb*(1-m[...,None]); a=a*(1-m)+cs*m*(X<812)*(not OFF)
out=np.dstack([rgb,np.clip(a,0,1)*255]).round().clip(0,255).astype(np.uint8); cv2.imwrite(dst,out,[cv2.IMWRITE_WEBP_QUALITY,86])
