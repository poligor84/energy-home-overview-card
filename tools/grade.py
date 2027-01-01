# Пори року й час доби з одного зображення: маски + перефарбування + світло. grade.py [сезон-час ...]
import cv2,numpy as np,sys,plants,winter
cv2.setNumThreads(1)   # кілька сцен рендеримо паралельними процесами
DARK=len(sys.argv)>1 and all(k.endswith(('night','evening')) for k in sys.argv[1:])   # вечір і ніч запускати окремо: їхня основа без сонця (nosun.py)
K=2.; src=cv2.imread('scene-night-base.png' if DARK else 'source-summer-day.jpg'); H0,W0=src.shape[:2]; W,H=int(W0*K),int(H0*K)
I=cv2.cvtColor(cv2.imread('hi-night.png' if DARK else 'hi-sun.png'),cv2.COLOR_BGR2RGB).astype(np.float32)/255; assert I.shape[:2]==(H,W)   # upscale.py
I0=cv2.cvtColor(cv2.resize(src,(W,H),interpolation=cv2.INTER_LANCZOS4),cv2.COLOR_BGR2RGB).astype(np.float32)/255   # м'яка версія: за нею маски, що розрізняють фактуру
Y,X=np.mgrid[0:H,0:W].astype(np.float32); X/=K; Y/=K
lum=lambda a:np.asarray(a,np.float32)@np.array([.3,.59,.11],np.float32)
G=lambda a,s:cv2.GaussianBlur(a,(0,0),s*K) if s*K<12 else cv2.resize(cv2.GaussianBlur(cv2.resize(a,(W//6,H//6),interpolation=cv2.INTER_AREA),(0,0),s*K/6),(W,H),interpolation=cv2.INTER_CUBIC)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
mixc=lambda a,b,m:(a*(1-m[...,None])+b*m[...,None]).astype(np.float32)
def poly(*ps,s=1.0):
    m=np.zeros((H,W),np.uint8)
    for p in ps: cv2.fillPoly(m,[np.round(np.array(p)*K).astype(np.int32)],255,cv2.LINE_AA)
    return G(m.astype(np.float32)/255,s)
R=lambda x0,y0,x1,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def nz(s,seed,o=3):
    r=np.random.RandomState(seed); a=np.zeros((H,W),np.float32); A=0
    for i in range(o): c=s/2**i; g=r.rand(int(H0/c)+3,int(W0/c)+3).astype(np.float32); a+=cv2.resize(g,(W,H),interpolation=cv2.INTER_CUBIC)*.5**i; A+=.5**i
    return a/A
wav=lambda seed,sx,sy:cv2.resize(cv2.GaussianBlur(np.random.RandomState(seed).rand(int(H0*1.5),int(W0*1.5)).astype(np.float32),(0,0),sigmaX=sx*1.5,sigmaY=sy*1.5),(W,H),interpolation=cv2.INTER_CUBIC)   # брижі на воді, однакові за будь-якої роздільності
L=lum(I); L0=lum(I0); mxc,mnc=I.max(2),I.min(2); sat=(mxc-mnc)/(mxc+.02); exg=2*I[...,1]-I[...,0]-I[...,2]
hut=poly([(716.2,325),(715.2,320.3),(720.5,310),(737.5,292.7),(739,290.5),(771.5,270),(803.5,248.3),(805.5,248.8),(817,241.7),(828.5,246),(941.2,322.5),(938.2,327.5),(926,320.5),(926,411),(917.5,415.5),(917,419),(766,419.8),(737,420.3),(736.8,421),(731.5,421),(731.3,380),(724.2,379.8),(724.2,344.2),(729.3,344.2),(729.3,317)],
    [(855.8,238),(877,238),(877,241.5),(875.2,242),(875.2,278),(857.3,266),(857.3,242),(855.8,241.5)],s=.5)   # точний контур гаража-котельні
houseP=poly([(955,238.5),(955.6,235.6),(1024.5,189.6),(1169,189.6),(1184.4,197.2),(1184.4,176),(1203.6,176),(1203.6,207.3),(1230,221.8),(1258.3,236.6),(1208,246),(1206,294),(1165,299),(1068,305),(1040,305),(1035,296),(968,296),(966,240)],s=.6)
house=houseP*(1-ss(.07,.14,exg)*ss(1181,1190,X))
pole=poly([(1284,229),(1305,229),(1311,676),(1279,676)],R(1256,254,1344,263),R(1259,240,1271,257),R(1306,240,1316,256),R(1328,240,1341,256),R(1292,408,1311,434),R(1268,316,1284,324),s=.6)
road=poly([(955,757),(1240,722),(1344,706),(1344,757)],s=.6)
gpan=poly([(893,280),(903,262),(948,264),(938,283)],[(1160,326),(1172,309),(1216,312),(1203,331)],s=.6)
rock=poly([(1088,556),(1105,543),(1122,535),(1150,540),(1162,560),(1130,566)],s=1)
br=poly([(852,418),(900,417),(985,428),(1062,452),(1080,462),(1100,499),(1050,504),(1015,488),(960,470),(845,449)],s=.8)*(1-ss(.05,.13,exg))
lamps=[(x,y) for x,y,_ in winter.LAMPS]; LB=[b for *_,b in winter.LAMPS]
plamps=[(1069,304.2),(1043,311.8),(1013,316),(983,319.6)]   # ліхтарики вздовж доріжки до будинку, x та висота вогника
lp=poly(*[R(x-6,y-5,x+7,y+(20 if x!=123 else 6)) for x,y in lamps],s=1)
ng=1-ss(.05,.12,exg); pole*=np.maximum(ng,(Y<270)*1.); lp=np.maximum(lp*ng,poly(*[R(x-2,y-1.6,x+2,y+10) for x,y in plamps],s=.5)); lp=np.maximum(lp,poly(*[R(x-1.6,y,x+1.6,y+b) for (x,y),b in zip(lamps,LB[:4]+[26]+LB[5:])],*[[(x-5.5*q,y-7*q),(x+5.5*q,y-7*q),(x+4.5*q,y+5*q),(x-4.5*q,y+5*q)] for (x,y),q in zip(lamps,(.6,.6,.8,.9,.95,.88,.8))],s=.5)); pole=np.maximum(pole,poly(R(1293,411,1308,433),s=.5)); rock*=ng
hard=np.clip(hut+house+pole+road+gpan+rock*.9+br+lp,0,1)
wpol=poly([(0,632),(70,612),(150,600),(240,592),(330,578),(450,560),(560,540),(650,522),(700,512),(790,494),(880,470),(960,478),(1020,502),(1000,522),(930,545),(900,552),(800,585),(735,612),(640,642),(560,652),(450,668),(400,680),(300,690),(262,672),(180,655),(90,640)],[(928,345),(1060,353),(1344,372),(1344,440),(1240,452),(1180,480),(1100,484),(1060,446),(1018,428),(1100,414),(1125,398),(1115,384),(1050,372),(985,366),(930,362)],s=1.5)
grn=ss(.03,.12,exg)
WPOL=poly(*winter.POND,s=.8)   # зимовий берег далі від ліхтарів, ніж літній
water=np.clip(wpol*(1-hard),0,1)*(1-ss(.10,.2,exg)*.9)
hz=ss(238,205,Y); sky=ss(.56,.70,L)*hz; sky=np.maximum(sky,ss(.40,.5,I[...,2]-.15*exg)*ss(190,150,Y)*ss(.5,.6,L)); sky=np.maximum(sky,poly([(0,0),(0,0),(0,0)],s=1)); sky*=(1-np.clip(hut+house+pole,0,1))*(1-.9*ss(.13,.26,exg)); sky=np.clip(G(sky,.6),0,1)
# рослини: контури з plants.py, край уточнено за чітким денним знімком
D_=cv2.cvtColor(cv2.imread('hi-sun.png'),cv2.COLOR_BGR2RGB).astype(np.float32)/255; V={k:plants.refine(D_,v,K) for k,v in plants.P.items()}
con=V['conifer']; trees=np.clip(np.maximum.reduce([V[k] for k in('forest','birch','line','home','conifer')]),0,1); shr=V['shrub']
hills=ss(262,235,Y)*(1-sky)*(1-trees)
TUFT=poly([(184,640),(188,690),(168,718),(92,760),(300,760),(300,640)],s=2.2)
soft=1-hard; tree=np.clip(trees*(1-sky),0,1)*soft; shrub=np.clip(shr-trees,0,1)*soft*(1-water)*(1-TUFT)
path=np.clip(ss(.0,.05,I[...,0]-I[...,1])*ss(.30,.42,L)*(1-sat>.55),0,1).astype(np.float32); path=G(path,1)*poly([(612,425),(630,398),(690,386),(690,398),(660,412),(690,432),(850,445),(850,455),(690,446),(625,440)],[(925,325),(985,320),(1040,303),(1070,305),(1060,316),(1000,328),(930,332)],[(1070,498),(1160,498),(1344,522),(1344,545),(1230,528),(1080,508)],[(985,382),(1050,378),(1055,388),(1040,396),(995,394)],s=2)*soft
lawn=np.clip(1-sky-tree-shrub-water-path-hard,0,1)*ss(225,250,Y)
Lb=G(L,14)
fl=lawn*ss(.05,.12,L-G(L,4))*(1-ss(.10,.20,exg)); fl=np.clip(G(fl,.5)*1.3,0,1)   # квіти на газоні
# відбиття й дерева біля сонця пересвічені: вирівнюємо світло перед сутінками
def flat(img,k): img=img.astype(np.float32); b=G(L,45); return np.clip(img*((.36/(b+.10))**k)[...,None],0,1.2)
def hsv(img,dh=0,s=1,v=1):
    h=cv2.cvtColor(np.clip(img,0,1).astype(np.float32),cv2.COLOR_RGB2HSV); h[...,0]=(h[...,0]+dh)%360; h[...,1]=np.clip(h[...,1]*s,0,1); h[...,2]=np.clip(h[...,2]*v,0,1); return cv2.cvtColor(h,cv2.COLOR_HSV2RGB)
def tint(img,c,m,k=1.): # перефарбувати, лишивши світлотінь
    l=lum(img)[...,None]; c=np.array(c,np.float32); t=l/(.3*c[0]+.59*c[1]+.11*c[2]+1e-3)*c; o_=np.maximum(t.max(-1,keepdims=True),1e-3); t=t*np.minimum(1,(.86+.14*np.tanh((o_-.86)/.14*(o_>.86)))/o_); return mixc(img,img*(1-k)+t*k,m)
def runs(m,up):   # скільки пікселів маски підряд над точкою (або під нею); кущ, що виходить за край кадру, низу не має
    o=np.zeros((H,W),np.float32); c=np.zeros(W,np.float32) if up else np.clip((105-X[0])*.55*K,0,1e4).astype(np.float32)
    for y in(range(H) if up else range(H-1,-1,-1)): c=(c+1)*m[y]; o[y]=c
    return o/K
def tone(c): c=c*.80; c=np.where(c>.55,.55+.42*np.tanh((c-.55)/.42),c); g=lum(c)[...,None]; c=c*.82+g*.18; return np.clip(1.055*np.clip(c,1e-6,1)**(1/2.4)-.055,0,1).astype(np.float32)   # лінійне світло рендера у колір фону
LQ=(.6,.6,.8,.9,.95,.88,.8)   # розмір ліхтарів
drift=lambda y:winter.DRIFT*(y-winter.CAM['hor'])/winter.CAM['h']*.55   # наскільки замет ховає низ стовпчика, px
def lamp(a,x,y,b,q,snow=False,parts='all',v=1.):
    """Ліхтар начисто: скло, кришка, стовпчик; взимку на кришці сніг, низ стовпчика в заметі."""
    P=lambda *p,s=.3:poly([(x+u*q,y+w*q) for u,w in p],s=s); c=lambda *t:np.array(t,np.float32)*v
    if parts!='cap':
        f=(b-(drift(y+b) if snow else 0))/q; rn=np.random.RandomState(int(x)); e=[(1.75-3.5*t,f+rn.uniform(-.7,.5)) for t in(0,.25,.5,.75,1)]
        if parts=='all': a=mixc(a,c(.085,.092,.092),P((-1.75,4),(1.75,4),*e)); a=mixc(a,c(.20,.215,.21),P((.7,4),(1.75,4),(1.75,f-.3),(.7,f-.3))*.8)
        a=mixc(a,c(.90,.905,.88),P((-5.4,-5),(5.4,-5),(4.4,4.7),(-4.4,4.7))); a=mixc(a,c(.77,.785,.76),P((2.3,-5),(5.4,-5),(4.4,4.7),(1.9,4.7)))
    a=mixc(a,c(.10,.115,.12),P((-5.4,-7.2),(5.4,-7.2),(6.4,-4.7),(-6.4,-4.7)))
    if not snow: return mixc(a,c(.27,.29,.29),P((-5.4,-7.3),(5.4,-7.3),(5.7,-6.6),(-5.7,-6.6)))
    rn=np.random.RandomState(int(x)); t=np.linspace(0,np.pi,15); m=P(*[(-6.6*np.cos(u),-6.5-3.6*np.sin(u)**.65*(1+.09*rn.normal())) for u in t],(4,-5.9),(0,-6.2),(-3.4,-5.8),s=.35)
    k=np.clip(.55*np.clip((X-x)/(13*q)+.5,0,1)+.45*np.clip((Y-y+10*q)/(3.6*q),0,1),0,1)[...,None]; return mixc(a,c(.965,.955,.94)*(1-k)+c(.66,.76,.90)*k,m)
def lamps_all(a,**kw):
    for (x,y,b),q in zip(winter.LAMPS,LQ): a=lamp(a,x,y,b,q,True,**kw)
    return a
def puff(a,line,th,low=1.,shade=0.,v=1.,seed=1,ends=(1,1)):
    """Снігова подушка вздовж ламаної: зверху округла, трохи нависає. shade 0 — на сонці, 1 — у тіні."""
    q=np.array(line,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; n=max(8,int(d[-1]/1.6)); t=np.linspace(0,d[-1],n); x=np.interp(t,d,q[:,0]); y=np.interp(t,d,q[:,1]); tx,ty=np.gradient(x),np.gradient(y); l=np.hypot(tx,ty); nx,ny=ty/l,-tx/l; f=np.where(ny>0,-1,1); nx,ny=nx*f,ny*f
    u=t/d[-1]; rn=np.random.RandomState(seed); w=np.interp(t,np.arange(0,d[-1]+14,7),rn.normal(0,.16,len(np.arange(0,d[-1]+14,7)))); e=np.sqrt(np.clip(np.minimum(t/3 if ends[0] else 1,(d[-1]-t)/3 if ends[1] else 1),0,1)); h=th*(1+w)*e; lo=low*(1+rn.normal(0,.22,n))*e
    m=poly(np.concatenate([np.stack([x+nx*h,y+ny*h],1),np.stack([x-nx*lo,y-ny*lo],1)[::-1]]).tolist(),s=.4); up=poly(np.concatenate([np.stack([x+nx*h*1.6,y+ny*h*1.6],1),np.stack([x+nx*h*.25,y+ny*h*.25],1)[::-1]]).tolist(),s=.55)[...,None]
    c=np.array([.955,.945,.935],np.float32)*(1-shade)+np.array([.82,.87,.945],np.float32)*shade; b=np.array([.80,.855,.94],np.float32)*(1-.08*shade); return mixc(a,(b*(1-up)+c*up)*v,m)
def roof_snow(a,v):
    """Сніг на дахах гаража, будинку й на димарях: дошки й стіни лишаються цілі."""
    lit=np.array([.95,.945,.94],np.float32)*v; f=(.97+.10*(nz(7,71,3)-.5))[...,None]
    a=mixc(a,lit*f,poly([(714.6,320.8),(719.3,308.6),(736,291),(738.6,291.4),(734.6,304.4),(734.2,308.2)],[(803,249),(806,246.6),(817,239.4),(828.8,244),(829,246.6),(812.5,257)],s=.45))
    a=mixc(a,np.array([.90,.915,.945],np.float32)*v*f,poly([(733.6,304.6),(813,252),(815,255),(734.8,308)],s=.4))   # сніг, що сповз до низу панелей
    a=puff(a,[(739,290.6),(771.5,270),(803.8,248.3)],1.3,.5,.2,v,3); a=puff(a,[(714.8,321.2),(719.6,309.6),(737,292)],1.8,.8,0,v,4,(1,0)); a=puff(a,[(804.5,248.6),(817,241.4),(828.6,246)],2.6,.8,0,v,5,(1,0)); a=puff(a,[(827,245.4),(884,284),(941.4,322.8)],4.,.9,.55,v,6,(0,1)); a=puff(a,[(855.4,238.3),(877.4,238.3)],3.,.5,.1,v,7)
    a=puff(a,[(955.5,236),(1024.5,190)],1.5,.6,0,v,8,(1,0)); a=puff(a,[(1024,190),(1169.2,190)],1.7,.6,.05,v,9,(0,0)); a=puff(a,[(1169,190),(1187,199.3),(1204,208.3),(1230,222.5),(1257.6,236.9)],1.6,.7,.4,v,10,(0,1)); return puff(a,[(1184,176.7),(1204,176.7)],2.6,.5,.1,v,12)
def winter_hard():
    """Будівлі, місток, стовп і ліхтарі без залишків літньої трави по краях."""
    er=lambda m,n:G(cv2.erode(m,np.ones((n,n),np.uint8)),.35); lw_=poly(*[R(x-1.7,y-1.4,x+1.7,y+9) for x,y in plamps],s=.35)
    pl=poly([(1285.5,229),(1304.5,229),(1309.8,668),(1305,669.5),(1298,668.3),(1290,670),(1281.7,668.5)],R(1257,255,1343,262),R(1260,241,1270,256),R(1307,241,1315,256),R(1329,241,1340,256),R(1293,409,1310,433),s=.4); hs=er(house,5); return np.clip(er(hut,3)+np.maximum(hs,house*(Y<292))+pl+road+er(gpan,3)+er(rock,3)*.95+br+lw_,0,1),pl,lw_
def winter_ground(hard,pole,lp):
    """Земля, лід, кущі й тіні з 3D-рендера (snowfield.py, bush.py). Повертає колір, непрозорість кущів і колір кущів."""
    ld=lambda n:cv2.resize(np.load(n).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
    F=ld('field.npy'); sd=1.
    if DARK: F=ld('field-sky.npy')*np.array([1.55,1.38,1.20],np.float32)+.36*F; sd=.6   # сонце зайшло: тіні лише м'які
    lit=np.array([.953,.990,1.078],np.float32); C=winter.CAM   # тіні стовпа й ліхтарів лягають від сонця праворуч до глядача
    F=F*(1+WPOL[...,None]*np.array([.00,.07,.15],np.float32)*(1 if not DARK else .6))*(1-.16*WPOL[...,None]*DARK)
    q=lum(ld('field-sky.npy')); q=q/G(q,9*K/2); dt=np.clip(1+(q-1)*(3.2 if not DARK else 1.8)+.5*(G(nz(5,61,4)-.5,.8))*.10,.72,1.28); shd=ss(.95,.45,lum(F)/.95) if not DARK else 1.   # у тіні видно нерівності снігу
    F=F*(1+((dt-1)*shd*(1-WPOL))[...,None]); F=F*(1+(shd*(1-WPOL))[...,None]*np.array([.16,.10,.03],np.float32)*(not DARK)); F=F*(1-(WPOL*ss(.95,.35,lum(F)))[...,None]*np.array([.20,.17,.15],np.float32)*(not DARK))   # тіні на снігу світліші за лід
    for (x,y,b),q_ in zip(winter.LAMPS,LQ): F=F*(1-.30*np.exp(-((X-x-1.2*q_)/(5*q_))**2-((Y-y-b+1.2)/(1.7*q_))**2)[...,None])   # стовпчик притінює сніг біля себе   # лід трохи холодніший
    fm=np.clip(1-sky-tree-np.clip(hard*1.,0,1)-WPOL-path*.9,0,1)*ss(232,240,Y); fm=cv2.erode(fm,np.ones((7,7),np.uint8)); free=lambda x,y: fm[min(int(y*K),H-1),min(int(x*K),W-1)]>.8
    def cast(x,y,h,w):
        d=C['h']*C['f']/(y-C['hor']); gx=(x-672)/C['f']*d; pr=lambda t:((gx+.82*t)/(d-.55*t)*C['f']+672,C['hor']+C['h']*C['f']/(d-.55*t)); (ax,ay),(bx,by)=pr(0),pr(min(h*1.9,d*.8)); return [(ax-w,ay),(ax+w,ay),(bx+w*.8,by),(bx-w*.8,by)]
    cs=np.maximum(poly(cast(1296,673,6.,13),s=1.4),poly(*[cast(x,y+b-1,.55,1.7) for (x,y),b in zip(lamps,LB)],s=.8)); F=F*(1-cs[...,None]*np.array([.50,.42,.28],np.float32)*sd*ss(.55,1.,lum(F))[...,None])
    loc=G(lum(F),7); P=np.zeros((H,W,4),np.float32); cache={}
    for n,x,y,w,fl_,top in sorted([(*b,0) for b in winter.BUSH+winter.stems(free)]+[(*b,1) for b in winter.BEDS],key=lambda b:b[2]):
        if n not in cache:
            d=np.load(n+'.npz'); A=d['rgba'].astype(np.float32); A[...,:3]*=lit/d['ground']; sh=cv2.resize(d['sh'].astype(np.float32),(A.shape[1],A.shape[0])); xs=np.where(A[...,3].max(0)>.15)[0]; cache[n]=(A,sh,d['foot'],xs[-1]-xs[0])
        A,sh,ft,bw=cache[n]; k=w*K/bw; q=(max(2,int(A.shape[1]*k)),max(2,int(A.shape[0]*k))); A=cv2.resize(A,q,interpolation=cv2.INTER_AREA); sh=cv2.resize(sh,q,interpolation=cv2.INTER_AREA); fx,fy=ft*k
        if fl_: A=A[:,::-1]; fx=q[0]-fx
        x0,y0=int(round(x*K-fx)),int(round(y*K-fy)); a0,b0,a1,b1=max(x0,0),max(y0,0),min(x0+q[0],W),min(y0+q[1],H)
        if a1<=a0 or b1<=b0: continue
        A=A[b0-y0:b1-y0,a0-x0:a1-x0]; sl=(slice(b0,b1),slice(a0,a1)); v=np.clip(loc[min(int(y*K),H-1),min(max(int(x*K),0),W-1)]+.12,.66,1.04)
        if fl_: sh=np.roll(sh,-int(round(2*ft[0]*k-q[0])),1)   # тінь завжди праворуч, навіть у віддзеркаленого куща
        u_,v_=np.linspace(0,1,q[0]),np.linspace(0,1,q[1]); win_=(ss(0,.10,u_)*ss(1,.80,u_))[None]*(ss(0,.10,v_)*ss(1,.84,v_))[:,None]; s_=1-(1-np.clip(sh/np.maximum(np.percentile(sh,90,axis=(0,1)),.5),0,1))*win_[...,None]*sd
        s_=s_[b0-y0:b1-y0,a0-x0:a1-x0]; F[sl]*=1-(1-s_)*np.clip(v*1.05-.1,0,1)
        m=(1-(np.clip(pole+rock+lp,0,1) if y>530 else pole if top else hard)[sl])[...,None]; al=np.clip(A[...,3:],0,1)*m; P[sl]=P[sl]*(1-al)+np.concatenate([A[...,:3]*v*m,al],2)
    return tone(F),P[...,3],tone(P[...,:3]/np.maximum(P[...,3:],1e-3))
def season(s):
    global WICE,WGR
    a=I.copy() if s=='winter' else lamp(I,*winter.LAMPS[2],LQ[2],parts='head'); q=np.clip((Y-230)/500,0,1); shC=shrub*ss(.5+1.5*q,2.5+5*q,G(np.minimum(runs((shrub>.5).astype(np.uint8),False),40),1))*np.clip(ss(.42,.26,G(L,1.5))+.35,0,1); tr_=1-poly(R(660,258,684,324),s=1.5)
    if s=='summer': return a
    if s=='autumn':
        n=nz(46,7,3); n2=nz(70,11,2); m=tree*tr_*(1-.93*con)*np.clip(grn+.35,0,1)*(.25+.75*ss(.10,.22,G(L,5)))*(1-.6*ss(.45,.75,G(L,6)))
        g1=ss(.36,.44,n)
        for c,lo,hi in(((.70,.54,.21),.40,.50),((.64,.42,.18),.50,.58),((.52,.28,.15),.60,.68)): a=tint(a,c,m*ss(lo,hi,n)*.74)
        a=mixc(a,hsv(a,-14,.85,.98),m*(1-ss(.42,.5,n)))
        a=mixc(a,hsv(a,5,.80,.98),m*ss(.42,.55,n))
        a=tint(a,(.80,.64,.20),V['birch']*tr_*soft*(1-sky)*ss(.02,.10,exg)*.9)
        a=mixc(a,hsv(a,-14,.70,.96),shrub*grn)
        for c,lo,hi in(((.58,.44,.21),.40,.5),((.50,.27,.16),.55,.63)): a=tint(a,c,shC*grn*ss(lo,hi,n2)*.7)
        a=tint(a,(.50,.42,.24),fl*.8); a=mixc(a,a*.80,fl); a=mixc(a,hsv(a,-20,.72,.97),lawn*grn); a=tint(a,(.62,.56,.27),lawn*grn*.28); a=mixc(a,hsv(a,-26,.7,.95),water*grn)
        r=np.random.RandomState(4); lv=np.zeros((H,W,4),np.float32); col=[(.60,.38,.16),(.52,.27,.13),(.68,.53,.23),(.42,.28,.15)]
        for i in range(3200):
            y=250+500*r.rand()**.7; x=r.rand()*W0; q=(y-230)/500; z=(.4+1.7*q)*r.uniform(.6,1.2)
            if (lawn[int(y*K)%H,int(x*K)%W]+.5*(water[int(y*K)%H,int(x*K)%W]>.6)*(r.rand()<.08))<.5: continue
            if r.rand()>.25+1.3*nz_l[int(y*K)%H,int(x*K)%W]: continue
            c=col[r.randint(4)]; sh=.55+.6*float(Lb[int(y*K)%H,int(x*K)%W])/.4; cv2.ellipse(lv,(int(x*K*8),int(y*K*8)),(int(z*K*8),int(z*K*4.5)),r.uniform(0,180),0,360,(*[min(1,v*sh) for v in c],1),-1,cv2.LINE_AA,3)
        a=mixc(a,np.where(lv[...,3:]>.01,lv[...,:3]/np.maximum(lv[...,3:],.01),0),np.clip(lv[...,3],0,1)*.9); a=mixc(a,a*np.array([1.03,.98,.93]),np.ones_like(L)); return a.astype(np.float32)
    if s=='spring':
        n=nz(48,21,3); m=tree*np.clip(grn+.2,0,1); a=mixc(a,hsv(a,-8,1.0,1.14),m); a=mixc(a,hsv(a,2,1.08,1.08),lawn*grn)
        hi=ss(-.02,.10,L-G(L,4))
        b=shC*ss(.46,.54,nz(40,5,2)); a=mixc(a,np.clip(np.array([1.,.72,.82])*(.45+1.2*L[...,None]),0,1),b*hi*.8)
        return np.clip(a,0,1).astype(np.float32)
    # зима
    wh=np.array([.95,.97,1.],np.float32); bl=np.array([.69,.78,.90],np.float32); lw=G(np.minimum(L,G(L,5)+.02),7)
    # дерева: гілля темне, на освітлених верхах сніг
    d=G(L,.9)-G(L,6); up=ss(-.03,.11,d)*ss(.02,.2,lw+.08); base=mixc(hsv(a,-12,.34,.88),hsv(a,18,.50,.82),con)*np.array([.98,1.,1.04])*.90+np.array([.022,.028,.036]); fr=np.clip((bl*.25+wh*.75)*(.62+.75*L[...,None]),0,1)
    t=tree; a=mixc(a,base,t); a=mixc(a,fr,t*np.clip(up*(.30+.85*ss(-.03,.05,L-G(L,1.4)))+.14-.08*con,0,1)); a=mixc(a,hsv(a,0,.4,1.03),hills); a=mixc(a,np.array([.80,.86,.94])*(.55+.7*L[...,None]),hills*.45)
    # дахи
    roof=poly([(955.5,237),(1024.5,189.6),(1169,189.6),(1187,198.7),(1204,207.6),(1230,221.8),(1258,237),(1172,238),(1131,201),(1091,238)],[(1087,238),(1131,200),(1137,206),(1097,240)],[(1104,243),(1112,235),(1150,235),(1163,243)],s=.7)*(1-poly([(1027,198),(1085,198),(1095,223),(1035,224)],s=.6))*house
    cap=poly(R(1284,227,1305,232),R(1256,252,1344,256),[(1090,552),(1105,541),(1122,533),(1150,539),(1140,546),(1110,548)],s=.8)
    rs=np.clip(.90+.26*(L-G(L,6))+.22*(lw-.35),0,1)[...,None]*wh; a=mixc(a,rs,np.clip(roof*.985+cap*.95,0,1))
    a=mixc(a,np.array([.74,.78,.84])*(.45+.9*L[...,None]),road*(.35+.35*ss(.45,.6,nz(50,3)))); a=mixc(a,np.array([.92,.94,.98])*(.6+.6*L[...,None]),br*ss(.22,.4,L)*.6)
    a=mixc(a,hsv(a,0,.55,1.02)*np.array([.98,1,1.03]),sky)
    gl=ss(.0,.05,2*a[...,1]-a[...,0]-a[...,2])*(1-np.clip(hut+house,0,1)*(1-ss(.10,.16,exg)))*(1-poly(R(1293,411,1308,433),s=.5))*(1-sky); a=mixc(a,hsv(a,0,.12,1.12)*np.array([.97,1.,1.04]),gl*(1-.75*t))   # жодної зелені під снігом
    a=np.clip(a*.96+.03,0,1)
    # земля, лід і кущі з 3D
    a=mixc(a,np.clip(np.array([.90,.905,.91])*(.97+.12*(nz(6,81,2)-.5))[...,None],0,1),poly(R(1279,630,1290.5,678),s=.4)*ss(.80,.62,lum(a)))   # трава біля стовпа
    hw,pw,lw_=winter_hard(); g,ba,bc=winter_ground(hw,pw,lw_); g=mixc(g,np.array([.80,.77,.74])*(.25+.75*g),path*.38*(1-poly(R(976,370,1064,402),s=2))); sk_=sky*ss(268,240,Y); gm=np.clip(1-sk_-tree*(1-ss(.5,1,np.clip(hard-hw,0,1)))-hw-hills,0,1)*ss(226,238,Y); a=mixc(a,g,gm); a=mixc(a,bc,ba); WICE=np.clip(WPOL*(1-hw)*(1-ba),0,1); a=roof_snow(a,1. if not DARK else .97); a=lamps_all(a); z_=np.zeros_like(a); lm_=1-(lamps_all(z_+1)-lamps_all(z_)).mean(2); WGR=gm*(1-ba)*(1-WICE)*np.clip(1-lm_,0,1)
    return np.clip(a,0,1).astype(np.float32)
nz_l=nz(90,2,3); 
# вікна: світиться лише скло, рами лишаються темними. Яскравість кожного вікна своя, найсвітліше біля лампи, штори видно з фото
PANES=[(.80,993,256,[(983.8,990.0),(992.3,1000.2)],[(248.4,264.6),(267.2,283.2)]),(.92,1021,258,[(1012.3,1018.0),(1020.2,1028.2)],[(248.4,264.6),(267.2,283.2)]),(.62,1074,262,[(1070.0,1079.8)],[(248.6,264.6),(267.2,283.2)]),
       (1.0,1129,262,[(1115.7,1125.4),(1127.9,1136.6),(1139.0,1148.6)],[(251.4,266.0),(269.2,284.0)]),(.55,1181,260,[(1174.7,1184.4),(1186.9,1196.0)],[(248.9,263.5),(266.2,279.8)])]
fold=np.clip(L/np.maximum(G(L,2.6),.05),.55,1.6)**1.25; win=np.zeros((H,W),np.float32); glow=win.copy()
for v,cx,cy,xs,ys in PANES:
    m=poly(*[R(x0,y0,x1,y1) for x0,x1 in xs for y0,y1 in ys],s=.28)*(1-ss(.10,.2,exg)); win=np.maximum(win,m); glow+=m*v*(.42+.62*np.exp(-((X-cx)/13)**2-((Y-cy)/13)**2))*fold
rwin=poly([(826+8.3*np.cos(t),294.4+8.3*np.sin(t)) for t in np.linspace(0,6.28,24)],s=.5)*ss(.45,.25,L)
room=poly([(767,326),(916,326),(916,411),(767,411)],s=.8)
HOME=1.   # 0 — світло в будинку вимкнене; гараж-котельня й ліхтарі горять
trail=poly([(976,326),(1000,322.5),(1020,319.5),(1040,314.5),(1047,309),(1045,306),(1068,306),(1068,311),(1055,317),(1040,321),(1020,324),(1000,326.5),(976,329.5)],s=.7)
sign=np.clip(G(poly(R(728,350,752.5,364),s=.4)*ss(.66,.26,L),.38)*1.1,0,1)   # літери АВР світяться в темну пору
def night_light(b,a,k,wi=False):
    warm=np.array([1.,.70,.38],np.float32); e=np.zeros((H,W),np.float32)
    ga=lambda x,y,sx,sy,p:p*np.exp(-((X-x)/sx)**2-((Y-y)/sy)**2)
    for x,y in lamps: e+=(ga(x,y+16,36+20*(y>480),13+5*(y>480),.85)+ga(x,y,9,9,.4))*(1 if not wi else np.clip(1-WGR-WICE,0,1)*.8)
    for x,y in plamps: e+=ga(x-5,y+9.5,15,3.6,.40)+ga(x,y+9,5,2.2,.25)
    e+=.18*trail
    e+=HOME*(ga(992,293,13,7,.26)+ga(1020,293,13,7,.28)+ga(1075,293,9,7,.16)+ga(1132,294,20,8,.34)+ga(1185,288,11,7,.12)+ga(1005,308,34,5,.12)+ga(1134,309,32,5,.18))+ga(842,425,85,14,.36)+ga(743.5,357,15,8,.16)+ga(340,545,300,24,.40)*(Y>480)
    b=b+a*e[...,None]*warm*1.25*k
    if wi: q=lum(cv2.resize(np.load('field-lamp.npy').astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)); b=b+(1-b)*((1-np.exp(-np.clip(q,0,9)*1.5))**.72*np.clip(WGR+WICE*.55,0,1))[...,None]*np.array([1.,.79,.50],np.float32)*.98*k
    b=mixc(b,np.clip(a,0,1)**1.45*np.array([1.0,.87,.68])*(.50+.24*np.exp(-((X-842)/60)**2-((Y-345)/45)**2))[...,None],room*k)
    b=mixc(b,np.array([1.,.70,.33])*(.55+.75*L[...,None]),np.clip(rwin,0,1)*k)
    gw=np.clip(glow,0,1.15)[...,None]; b=mixc(b,np.clip(np.array([1.,.66,.31])*gw+np.array([0.,.16,.24])*ss(.55,1.1,gw),0,1),np.clip(HOME*win,0,1)*(.55+.45*k)); g=(HOME*glow*.42+rwin*.6)*k
    bulb=sum(ga(x,y,4.5,4,1.) for x,y in lamps); tiny=sum(ga(x,y,1.5,1.4,1.) for x,y in plamps); b=b+np.clip(bulb+tiny*.9,0,1)[...,None]*np.array([1.,.86,.62])*k
    b=mixc(b,np.broadcast_to(np.array([1.,.93,.74],np.float32),b.shape),np.clip(sign*1.15,0,1)*min(1,k+.2))
    src_=np.clip(g+bulb*1.2+tiny*.8+sign*.30+room*.05,0,1.5); b=b+(G(src_,7)*.42+G(src_,22)*.5)[...,None]*warm*k
    # світло вікон і ліхтарів на воді
    rf=np.zeros((H,W),np.float32); rip=ss(.40,.62,wav(1,7,.9)*6-2.5) if not wi else .30
    for x,y0,y1,p in((1130,352,415,.55*HOME),(1020,350,368,.4*HOME),(1146,440,476,.5),(842,480,530,.5),(790,500,560,.35),(123,606,652,.5),(411,570,618,.5),(666,532,577,.45)): rf+=(0 if wi and x in(1146,842,790,123,411,666) else 1)*p*np.exp(-((X-x)/9)**2)*ss(y0-4,y0+10,Y)*ss(y1+12,y1-14,Y)
    return b+(rf*(wpol if not wi else WICE)*(1-hard)*(.35+.9*rip))[...,None]*warm*k*.8
def tod(a,t,s):
    wi=s=='winter'; wat=WICE if wi else water; Lr=G(a@np.array([.3,.59,.11],np.float32),.8)*.5 if wi else L
    if t=='day': return a
    if t=='afternoon':
        b=a*(np.array([1.06,.98,.84]) if not wi else np.array([1.0,.93,.86])); g=(.75 if wi else 1)*np.exp(-((X-185)/620)**2-((Y-150)/330)**2); b=1-(1-np.clip(b,0,1))*(1-g[...,None]*np.array([.26,.14,.045])); b=np.clip(b,0,1); b=mixc(b,b*(.80+.32*b),np.ones_like(L)); sk=np.array([1.04,.88,.73])*(.35+.72*L[...,None]); return np.clip(mixc(b,sk*.5+b*.5,sky*.6),0,1)
    f=flat(a,.75 if t=='night' else .5); cl=np.clip(L-G(L,40),-.35,.35)
    u=np.clip(Y/225,0,1)[...,None]
    if t=='evening':
        gr=hsv(f,0,.80); b=gr*np.array([.56,.56,.66])*(.80 if not wi else .88); top=np.array([.17,.24,.40]); mid=np.array([.50,.47,.56]); bot=np.array([.96,.66,.43])
        sk=np.where(u<.55,top+(mid-top)*(u/.55),mid+(bot-mid)*((u-.55)/.45)); gl=np.exp(-((X-185)/330)**2-((Y-165)/90)**2)[...,None]; sk=sk*(1+cl[...,None]*1.3)+gl*np.array([.16,.08,.01])+np.clip(cl,0,1)[...,None]*u*np.array([.35,.12,.02]); b=mixc(b,sk,sky); b=mixc(b,b*np.array([1.12,.96,.97]),hills*.6)
        rfl=np.array([.50,.46,.54] if not wi else [.37,.45,.62])*(.45+1.1*Lr[...,None]); b=mixc(b,rfl,wat*(.38 if not wi else .45)); b=b+(np.exp(-((X-185)/420)**2-((Y-200)/90)**2)*(1-sky)*.10)[...,None]*np.array([1.,.5,.3]); k=.75
    else:
        gr=hsv(f,0,.55); b=gr*np.array([.26,.36,.56])*(1.25 if not wi else 1.0); sk=np.array([.016,.035,.10])+(np.array([.075,.135,.27])-np.array([.016,.035,.10]))*u; sk=sk*(1+cl[...,None]*2.2)+np.clip(cl,0,1)[...,None]*np.array([.05,.07,.11])
        r=np.random.RandomState(12); st=np.zeros((H,W),np.float32)
        for i in range(330): x,y=r.randint(0,W),int(r.rand()**1.2*200*K); cv2.circle(st,(x*8,y*8),int(r.uniform(.35,.95)*8*K/1.5),float(r.uniform(.25,1)),-1,cv2.LINE_AA,3)
        sk=sk+(st*ss(.10,-.02,cl))[...,None]*np.array([.85,.92,1.])
        mx,my=300,122; dm=np.hypot(X-mx,Y-my); disc=ss(13.6,12.6,dm); tx=.80+.30*(nz(9,41,3)-.5)*2; moon=disc[...,None]*np.array([.98,.97,.90])*tx[...,None]; sk=mixc(sk,moon,disc)+(np.exp(-(dm/34)**1.2)*.30*(1-disc))[...,None]*np.array([.6,.75,1.])
        b=mixc(b,sk,sky); b=mixc(b,b*.6+np.array([.03,.055,.11])*.55,hills*.7)
        rip=ss(.40,.62,wav(3,9,.9)*6-2.5); ms=np.exp(-((X-330)/(16+.10*np.maximum(Y-560,0)))**2)*ss(575,600,Y)*(.18+.95*rip if not wi else .42); b=b+(ms*wat*(.55 if not wi else .3))[...,None]*np.array([.75,.86,1.]); k=1.
    o=night_light(b,a,k,wi); return np.clip(lamps_all(o,parts='cap',v=np.array([.50,.53,.64] if t=='evening' else [.27,.36,.54],np.float32)) if wi else o,0,1)
if __name__=='__main__':
    ks=sys.argv[1:] or [f'{s}-{t}' for s in('winter','spring','summer','autumn') for t in('day','afternoon')]; S={}
    if len({k.split('-')[1] in('evening','night') for k in ks})>1: sys.exit('денні й темні сцени беруть різну основу: запускайте їх окремими командами')
    save=lambda n,o:cv2.imwrite(n+'.png',cv2.cvtColor((np.clip(o,0,1)*255+np.random.RandomState(0).rand(*o.shape[:2],1)*.9).astype(np.uint8),cv2.COLOR_RGB2BGR))
    for k in ks:
        s,t=k.split('-'); S.setdefault(s,season(s)); HOME=1.; o=tod(S[s],t,s); save(k,o)
        if t=='night':   # вікна погашені: лише ділянка з будинком, x 640–1344, y 140–520
            HOME=0.; q=tod(S[s],t,s); d=np.abs(q-o).max(2); x0,y0,y1=int(640*K),int(140*K),int(520*K); m=d.copy(); m[y0:y1,x0:]=0; print(k,'різниця поза ділянкою',round(float(m.max()),4)); save('dim-'+k,q[y0:y1,x0:])
