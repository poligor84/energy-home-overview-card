# Те саме зображення без сонця, для нічних сцен: небо за деревами, просвіт у лісі закрито ялинами з цього ж фото, промені знято. nosun.py <вхід.jpg> <вихід.png>
import cv2,numpy as np,sys
a=cv2.imread(sys.argv[1]).astype(np.float32)/255; H,W=a.shape[:2]; Z=2   # маски рахуємо вдвічі більшими, щоб краї були чіткі
a=cv2.resize(a,(W*Z,H*Z),interpolation=cv2.INTER_CUBIC); Y,X=np.mgrid[0:H*Z,0:W*Z].astype(np.float32)/Z
G=lambda m,s:cv2.GaussianBlur(m,(0,0),s*Z); ss=lambda p,q,x:(lambda t:t*t*(3-2*t))(np.clip((x-p)/(q-p),0,1)); lum=lambda v:v@np.array([.11,.59,.3],np.float32); L=lum(a)
def poly(p,s): m=np.zeros(L.shape,np.uint8); cv2.fillPoly(m,[(np.array(p)*Z).astype(np.int32)],255,cv2.LINE_AA); return G(m.astype(np.float32)/255,s)
mix=lambda b,c,m:b*(1-m[...,None])+c*m[...,None]
# небо: дзеркально з правого боку, там сонця немає
sky=cv2.remap(a,np.where(X<290,290+(290-X)*.62,X)*Z,Y*Z,cv2.INTER_CUBIC)
pine=poly([(0,0),(156,0),(156,78),(128,96),(128,140),(122,168),(0,168)],1.5)*(ss(.76,.60,L)*ss(112,100,Y)+ss(.93,.80,L)*(1-ss(112,100,Y)))
tops=np.maximum(poly([(120,160),(124,130),(136,120),(146,107),(156,118),(168,134),(174,160)],1),poly([(206,172),(212,154),(217,146),(221,138),(229,126),(238,136),(250,150),(256,154),(268,166),(268,174),(198,174)],1))*ss(.955,.85,L)
leaf=poly([(240,215),(244,192),(258,172),(266,166),(284,168),(298,190),(306,215),(308,255),(302,280),(240,285)],1.5)*ss(.95,.86,L)
wood=poly([(0,164),(120,158),(158,160),(170,178),(202,178),(214,164),(268,168),(276,172),(276,400),(0,400)],1.2)
T=np.clip(np.maximum(np.maximum(pine,tops),np.maximum(wood,leaf)),0,1)
# ліс: однакове темне світло замість сяйва, фактура гілля лишається
# знімаємо сонячний серпанок із промінням: у густому листі завжди є темні проміжки, усе, що світліше за них, — засвітка
C=np.array([.80,.95,1.],np.float32); L=np.clip(L,.02,1); mn=cv2.erode((a/C).min(2),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))); mn=cv2.dilate(mn,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5))); veil=np.clip(G(mn,1.8)-.045,0,.86)
d=np.clip((a-veil[...,None]*C)/(1-veil[...,None]),.0,1); Ld=np.clip(lum(d),.012,1); lL=G(L,5); lD=G(Ld,7); r=np.clip(Ld/np.maximum(lD,.03),.12,2.6); lf=np.dstack([G(d[...,i],3) for i in range(3)])/np.maximum(G(Ld,3),.03)[...,None]*lL[...,None]
want=np.minimum(lL,.19+.10*np.clip((lL-.19)/.6,0,1)); hue=.35*lf/np.maximum(lL,.05)[...,None]+.65*np.array([.55,1.08,1.0]); dark=np.clip(hue*(want*r)[...,None],0,1)
zone=poly([(36,176),(108,150),(118,100),(146,92),(180,120),(229,118),(262,150),(262,168),(250,195),(241,215),(246,255),(252,290),(262,330),(180,345),(36,345)],4)*np.maximum(ss(.22,.34,lL),tops)
zone=np.maximum(zone,leaf*.8); zone=np.maximum(zone,np.maximum(pine,poly([(0,150),(130,140),(130,345),(0,345)],6))*ss(40,75,Y)*ss(.24,.36,lL)); tr=mix(a,dark,zone); rg=ss(300,262,X)*ss(222,214,Y); o=mix(a,mix(sky,tr,T),np.maximum(rg,zone))
# самé сонце випалило дерева в кадрі: закриваємо це місце справжніми деревами з того ж фото, кожне взято один раз
def plant(pts,cx,top,k,flip,cut,tone):
    p=np.array(pts,np.float32); x0,y0=p.min(0).astype(int)-3; x1,y1=p.max(0).astype(int)+3; q=lambda v:v[y0*Z:y1*Z,x0*Z:x1*Z]; c=q(a); m=q(poly(pts,.7))
    l=lum(c); m=m*(1-ss(q(X)*0+cut-.05,q(X)*0+cut+.05,l)*ss(y0+(y1-y0)*.75,y0+(y1-y0)*.45,q(Y))); g=l/max(.05,float((l*m).sum()/m.sum())); c=c/np.maximum(l,.03)[...,None]*(tone*np.clip(g,.1,2.4)**1.15)[...,None]*np.array([.75,1.04,.93])
    m=m*ss(y1-3,y1-3-(y1-y0)*.38,q(Y))
    if flip: c,m=c[:,::-1],m[:,::-1]
    s=(int(c.shape[1]*k),int(c.shape[0]*k)); c,m=cv2.resize(c,s,interpolation=cv2.INTER_CUBIC),np.clip(cv2.resize(m,s,interpolation=cv2.INTER_CUBIC),0,1); y,x=int(top*Z),int(cx*Z-s[0]/2); o[y:y+s[1],x:x+s[0]]=mix(o[y:y+s[1],x:x+s[0]],np.clip(c,0,1),m)
plant([(489,196),(492,186),(496,181),(501,184),(506,192),(512,202),(520,207),(526,214),(529,250),(526,262),(492,262),(488,230)],203,139,1.12,0,.68,.185)
plant([(560,196),(576,188),(588,192),(598,200),(601,186),(605,175),(611,186),(615,212),(614,262),(556,262),(552,232)],179,125,1.28,1,.56,.185)
cv2.imwrite(sys.argv[2],cv2.resize((np.clip(o,0,1)*255+.5).astype(np.uint8),(W,H),interpolation=cv2.INTER_AREA))
