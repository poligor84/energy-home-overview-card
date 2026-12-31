# Три садові світильники на березі ставка й чотири низькі ліхтарики вздовж доріжки до будинку, такі самі, як намальовані на зображенні. lamps.py <вхід.jpg> <вихід.jpg>
import cv2,numpy as np,sys
from PIL import Image,ImageDraw,ImageFilter
im=Image.open(sys.argv[1]); q,sub=im.quantization,im.layer[0][1:3]; im=im.convert('RGB'); S=8
# чорну деталь на стіні гаража над АВР прибрано
c=np.array(im); m=np.zeros(c.shape[:2],np.uint8); m[325:338,741:754]=255; im=Image.fromarray(cv2.inpaint(c,m,4,cv2.INPAINT_TELEA))
# кінці таблички стану мережі, вмальованої в зображення: закриваємо сусіднім берегом, бо табличка картки вужча, а на телефоні її немає
c=np.array(im).astype(np.float32); Y,X=np.mgrid[0:c.shape[0],0:c.shape[1]].astype(np.float32); u=np.where(X>1150,1251+(1251-X)*.55,1057.5-(X-1057.5)*.6); s=cv2.remap(c,u.astype(np.float32),Y,cv2.INTER_CUBIC)
m=np.zeros(c.shape[:2],np.float32); m[353:385,1058:1080]=1; m[353:385,1217:1250]=1; m=cv2.GaussianBlur(m,(0,0),.9)[...,None]; im=Image.fromarray(np.clip(c*(1-m)+s*m,0,255).astype(np.uint8))
# середина тієї ж таблички: вода знизу, віддзеркалена вгору, ліворуч вода сусідньої протоки, під берегом темніше
c=np.array(im).astype(np.float32); R=lambda u,v:cv2.remap(c,u.astype(np.float32),v.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT); st=lambda p,q,v:np.clip((v-p)/(q-p),0,1)[...,None]
low=R(X,773-Y); left=R(2115-X,346.5+(Y-353)*.74); w=st(1102,1128,X+3*np.sin(Y*.9)); s=(left*(1-w)+low*w)*(.60+.40*st(352,364,Y))
bk=st(-1.5,1.5,(X-1180)*.5-(Y-353)+1.6*np.sin(X*1.3)+np.sin(X*.55)); s=s*(1-bk)+R(X+34,Y)*bk   # берег праворуч сходить до води похило
m=np.zeros(c.shape[:2],np.float32); m[353:386,1062:1222]=1; m=cv2.GaussianBlur(m,(0,0),1.1)[...,None]; im=Image.fromarray(np.clip(c*(1-m)+s*m,0,255).astype(np.uint8))
# світильник, обрізаний лівим краєм кадру, прибрано: його місце перенесено на берег
c=np.array(im).astype(np.float32); s=np.roll(c,-15,1); m=np.zeros(c.shape[:2],np.float32); m[520:580,:12]=1; m=cv2.GaussianBlur(m,(0,0),1.2,borderType=cv2.BORDER_REPLICATE)[...,None]; im=Image.fromarray(np.clip(c*(1-m)+s*m,0,255).astype(np.uint8))
for x,base,k in((123,592,.95),(411,552,.88),(666,520,.80),(1069,314,.27),(1043,322,.28),(1013,326.5,.29),(983,330.5,.30)):   # x, низ стовпчика, масштаб
    x0,y0,w,h=int(x)-24,int(base)-46,48,56; p=im.crop((x0,y0,x0+w,y0+h)); old=p.copy()
    sh=Image.new('L',p.size,0); ImageDraw.Draw(sh).ellipse((24-8*k,46-2.5*k,24+12*k,46+3*k),fill=120); p.paste((14,20,8),mask=sh.filter(ImageFilter.GaussianBlur(1.6)))
    L=Image.new('RGBA',(w*S,h*S),(0,0,0,0)); d=ImageDraw.Draw(L); P=lambda *a:[((24+u*k)*S,(46+v*k)*S) for u,v in a]
    d.polygon(P((-1.9,-26),(1.9,-26),(1.9,1),(-1.9,1)),fill=(22,24,24,255)); d.polygon(P((.7,-26),(1.9,-26),(1.9,1),(.7,1)),fill=(52,56,54,255))
    d.polygon(P((-6,-36.5),(6,-36.5),(5,-26),(-5,-26)),fill=(226,228,222,255)); d.polygon(P((2.6,-36.5),(6,-36.5),(5,-26),(2.2,-26)),fill=(198,202,196,255))
    d.polygon(P((-5.6,-39),(5.6,-39),(7,-36),(-7,-36)),fill=(30,33,34,255)); d.polygon(P((-5.6,-39),(5.6,-39),(6,-38.2),(-6,-38.2)),fill=(74,80,80,255))
    l=L.resize(p.size,Image.LANCZOS).filter(ImageFilter.GaussianBlur(.35)); p.paste(l,mask=l.split()[3])
    # трава перекриває низ стовпчика
    a,b=np.array(p,np.float32),np.array(old,np.float32); r=np.random.RandomState(int(x)); m=np.zeros((h,w))
    if k>.5:
        for c in range(w): m[46-r.randint(1,6):,c]=1
    b_=np.roll(b,5,1); a=a*(1-.85*m[...,None])+(b_*.85)*.85*m[...,None]; keep=np.abs(np.arange(w)-24)<4*(k>.5); o=np.array(p,np.float32); o[:,keep]=a[:,keep]
    im.paste(Image.fromarray(np.clip(o,0,255).astype(np.uint8)),(x0,y0))
im.save(sys.argv[2],quality=95,qtables=q,subsampling={(1,1):0,(2,1):1,(2,2):2}[sub])
