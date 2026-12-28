from mathutils import Matrix
R_=math.radians
# Нові живі сцени: a - ставок із містком, b - квітучий сад, c - туманний ліс. Виконується всередині scene.py.
# --- розстановка 'e' (за колажем Ігоря): навіс уздовж берега, хата біля берези, лічильник і опора на ближньому березі
def GX(px,py): y=6020/(py-260)-14; return ((px-800)/100*(D+y)/D,y)      # точка землі за пікселем схеми
SH0,SH1=GX(30,655),GX(790,575); HS0=GX(985,500); MT0=GX(1365,845); PO0=GX(1545,800); BA,BB=GX(1040,537),GX(1262,592)
def grpM(p0,s,yaw,p1): return Matrix.Translation((p1[0],p1[1],GZ))@Matrix.Rotation(yaw,4,'Z')@Matrix.Scale(s,4)@Matrix.Translation((-p0[0],-p0[1],-GZ))
_l=math.hypot(SH1[0]-SH0[0],SH1[1]-SH0[1]); MG=dict(shed=grpM((X(0),0),_l/(X(975)-X(0)),math.atan2(SH1[1]-SH0[1],SH1[0]-SH0[0]),SH0),house=grpM((X(1427,.3),.3),1.2,R_(-5),HS0),meter=grpM((X(1084),.27),.62,0,MT0),pole=grpM((X(1225,.7),.7),.73,0,PO0)) if VAR=='e' else {}
MI={k:m.inverted() for k,m in MG.items()}
FP=dict(shed=(X(0)-.1,X(975)+.1,-.32,1.6),house=(X(1240,.3),X(1612,.3),.1,3.1),meter=(X(1084)-.9,X(1084)+.9,.0,.6),pole=(X(1225,.7)-.25,X(1225,.7)+.25,.5,.95))
if VAR=='e':
    _d=(Vector(BB)-Vector(BA)).normalized(); _s=Vector((-_d.y,_d.x)); CA=Vector(BA)-_s*.5; CB=Vector(BB)-_s*.5; CE=MG['shed']@Vector((X(985,-.3),-.3,GZ)); CV=MG['house']@Vector((X(1289,-.05),-.3,GZ)); CM=MG['meter']@Vector((X(1132,.2),.2,GZ)); CP=MG['pole']@Vector((X(1201,.35),.3,GZ))
    CAB=[[(CE.x,CE.y,.3),(CA.x,CA.y,.3)],[(CV.x,CV.y,.3),(CA.x,CA.y,.3)],[(CE.x,CE.y,.3),(CV.x,CV.y,.3)],[(CP.x,CP.y,.3),(CM.x,CM.y,.3)]]
def foot(x,y):
    m=max(.06,min(poly_d(x,y,P)[2] for P in CAB)-.15)
    for k,(a,b,c,d) in FP.items(): q=MI[k]@Vector((x,y,GZ)); m=min(m,math.hypot(max(a-q.x,0,q.x-b),max(c-q.y,0,q.y-d)))
    return m
STR=[(15,14.5,2.6),(11.5,11.3,2.3),(7.6,8.4,1.45),(5.0,6.15,1.2),(2.3,3.7,1.02),(-.5,1.75,.98),(-4,-.15,1.0),(-8,-2.0,1.12),(-13,-4.3,1.3)]
def poly_d(x,y,P):
    b=(1e9,1,0)
    for (x0,y0,w0),(x1,y1,w1) in zip(P,P[1:]):
        dx,dy=x1-x0,y1-y0; t=min(1,max(0,((x-x0)*dx+(y-y0)*dy)/(dx*dx+dy*dy))); d=math.hypot(x-x0-t*dx,y-y0-t*dy); w=w0+t*(w1-w0)
        if d/w<b[0]: b=(d/w,w,d)
    return b
ROAD=[(-1.5,-6.6,.75),(2.4,-5.35,.75),(6.6,-4.25,.75),(13,-2.6,.75)]; TRK=[(BB[0]-.1,BB[1]+.1,.36),(7.6,2.9,.38),(9.4,1.6,.42),(13,.4,.45)]; DOOR=[(BA[0]+.05,BA[1]-.05,.36),(HS0[0]+.75,HS0[1]-1.4,.38),(HS0[0]+.62,HS0[1]+.1,.42)]
def way(x,y): return min(poly_d(x,y,P)[0] for P in(ROAD,TRK,DOOR))
def ground_e(x,y):
    f=foot(x,y); m=min(1,max(0,(f-.25)/1.3)); m=m*m*(3-2*m); z=m*(.12*fb(x*.35,y*.4,6,2)+.05*fb(x*1.1,y*1.1,7,3)+.15*fb(x*.3+5,y*.5,16,2)*(y<9))
    d=pond_d(x,y)
    if d<1.75: k=min(1,max(0,(d-.75)/.95)); k=k*k*(3-2*k); z=z*k+(WL-.14)*(1-k)
    return GZ+z
def lawn_e(x,y): return pond_d(x,y)>1.03 and foot(x,y)>.05 and way(x,y)>1.02
LAMPS_E=[(BA[0]-.55,BA[1]+.25),(BB[0]+.6,BB[1]-.1),(HS0[0]-.9,HS0[1]-1.3),(-1.0,3.55),(-4.6,1.75),(-8.1,.2),(8.6,1.4)] if VAR=='e' else []
def pond_d(x,y):
    if VAR=='e': return poly_d(x,y,STR)[0]+.1*fb(x*1.4,y*1.4,2,3)   # <1 - вода, 1..1.6 - берег
    if VAR=='a': c=-3.3+.3*math.sin(x*.5+.6)+.12*math.sin(x*1.3); w=.92+.2*math.sin(x*.7+2)
    elif VAR=='d': c=-3.33+(.075*x if x<0 else -.02*x)+.1*math.sin(x*.7+.6); w=.68+.12*math.sin(x*.8+2)
    elif VAR=='c': c=-3.35+.12*math.sin(x*1.1); w=.86*math.sqrt(max(0,1-((x+2.7)/3.3)**2))+.001
    else: return 9
    return abs(y-c)/w+.1*fb(x*1.6,y*1.6,2,3)
WL=-.17
def front(x,y):
    t=min(1,max(0,(-1.5-y)/.8)); z=t*(.1*fb(x*.35,y*.4,6,2)+.05*fb(x*1.1,y*1.1,7,3))
    if VAR=='d': z+=t*.13*fb(x*.3+5,y*.55,16,2)
    d=pond_d(x,y)
    if d<1.7: k=min(1,max(0,(d-.75)/.95)); k=k*k*(3-2*k); z=z*k+(WL-.14)*(1-k)
    return z
def bigtree(h,seed,cols,trunk,r=.27,base=.2,up=.75,dens=1.,leaf=.0085,lean=.02,round_=1.):
    """Дерево з повною кроною: стовбур, гілки, гілочки, листя пучками."""
    R=np.random.RandomState(seed); V=[];F=[];mi=[]; P=[]
    def limb(ps,r0,r1,n=6):
        k0=len(V); m=len(ps)
        for i,p in enumerate(ps):
            d=(ps[min(i+1,m-1)]-ps[max(i-1,0)]); d=d/np.linalg.norm(d); u=np.cross(d,[.3,.9,.1]); u/=np.linalg.norm(u); w=np.cross(d,u); rr=r0+(r1-r0)*i/(m-1)
            for a in range(n): q=a/n*6.283; V.append(tuple(p+u*math.cos(q)*rr+w*math.sin(q)*rr))
        for i in range(m-1):
            for a in range(n): F.append((k0+i*n+a,k0+i*n+(a+1)%n,k0+(i+1)*n+(a+1)%n,k0+(i+1)*n+a)); mi.append(0)
    N=11; tr=[np.array([0,0,-.03*h])]; dx=R.normal(0,lean,2)
    for i in range(1,N+1): dx=dx*.8+R.normal(0,lean,2); tr.append(tr[-1]+np.array([dx[0]*h*.09,dx[1]*h*.09,h*.98/N]))
    tr=np.array(tr); limb(list(tr),h*.017,h*.002,9)
    at=lambda t: np.array([np.interp(t*N,range(N+1),tr[:,k]) for k in range(3)])
    M=58
    for b in range(M):
        t=base+(.97-base)*(b/(M-1))**.92; az=b*2.4+R.normal(0,.3); s=(t-base)/(1-base)
        L=h*r*(math.sin(math.pi*min(1,.18+.82*s)**.8)**.75*round_+(1-round_)*(1-s)+.12)*R.uniform(.7,1.2); el=up*(.35+.75*s)+R.normal(0,.12)
        p=at(t); d=np.array([math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el)]); ps=[p]
        for i in range(6): d=d+R.normal(0,.09,3)+np.array([0,0,.03]); d/=np.linalg.norm(d); ps.append(ps[-1]+d*L/6)
        limb(ps,h*.0062*(1-.7*s),h*.0009,5)
        for i in range(1,7):
            for q in range(3):
                if i==6 and q: continue
                e=d if i==6 else (d*.55+R.normal(0,.62,3)); e/=np.linalg.norm(e); l=L*(.42-.045*i)*R.uniform(.6,1.2); a_=ps[i]; b_=a_+e*l+np.array([0,0,-.06*l]); limb([a_,(a_+b_)/2+R.normal(0,.03*l,3),b_],h*.0016,h*.0005,3)
                for g in(.45,.75,1.): P.append((a_+(b_-a_)*g,l*.2+h*.011))
    n=int(34*dens) if not WIN else 2; C_=np.repeat(np.array([p for p,_ in P]),n,0); s_=np.repeat(np.array([q for _,q in P]),n)[:,None]
    q=C_+R.normal(0,1,C_.shape)*s_*np.array([1,1,.62])*(.16 if WIN else 1); ax=R.normal(0,1,q.shape)+np.array([0,0,.9]); ax/=np.linalg.norm(ax,axis=1)[:,None]; u=np.cross(ax,R.normal(0,1,q.shape)); u/=np.linalg.norm(u,axis=1)[:,None]; w=np.cross(ax,u); z=h*leaf*1.02*R.uniform(.65,1.35,(len(q),1))
    LV=np.stack([q-u*z*1.2,q+w*z*.62+ax*z*.2,q+u*z*1.2,q-w*z*.62+ax*z*.2],1).reshape(-1,3); k=len(V); nl=len(q)
    me=bpy.data.meshes.new('bigt'); nv=k+len(LV); nf_=len(F)+nl; me.vertices.add(nv); me.vertices.foreach_set('co',np.concatenate([np.array(V),LV]).astype(np.float32).ravel()); me.loops.add(nf_*4); me.loops.foreach_set('vertex_index',np.concatenate([np.array(F).ravel(),np.arange(nl*4)+k]).astype(np.int32)); me.polygons.add(nf_); me.polygons.foreach_set('loop_start',np.arange(nf_,dtype=np.int32)*4)
    # колір: на верхівках світліше
    c=np.clip((q[:,2]/h-.45)*1.3+R.normal(0,.45,nl)+.5,0,.999); me.materials.append(trunk); [me.materials.append(m_) for m_ in cols]; me.polygons.foreach_set('material_index',np.concatenate([np.zeros(len(F),int),1+(c*len(cols)).astype(int)]).astype(np.int32)); me.update(calc_edges=True); return me
bir=mat('birch',(.78,.76,.7),.75,noise_=(.1,.09,.08),bump=.4,bscale=5); bir.node_tree.nodes['Color Ramp'].color_ramp.elements[0].position=.3; bir.node_tree.nodes['Color Ramp'].color_ramp.elements[1].position=.4
tb=mat('tbark',(.2,.15,.11),.95,noise_=(.07,.05,.035),bump=1,bscale=9)
G1=leafs('ga',[(.045,.12,.014),(.075,.19,.022),(.12,.265,.034),(.17,.33,.05)]); G2=leafs('gb',[(.035,.1,.014),(.06,.16,.02),(.095,.225,.028),(.14,.29,.04)]); G3=leafs('gc',[(.11,.17,.015),(.18,.27,.025),(.27,.36,.04),(.34,.42,.06)]); G4=leafs('gd',[(.2,.14,.02),(.3,.2,.025),(.38,.27,.04)])
if AUT: G1=leafs('ha',[(.22,.09,.012),(.36,.16,.018),(.5,.25,.03),(.6,.36,.05)]); G2=leafs('hb',[(.1,.12,.015),(.2,.18,.02),(.34,.24,.03),(.46,.3,.04)]); G3=leafs('hc',[(.4,.24,.02),(.55,.36,.03),(.68,.48,.05),(.75,.56,.08)]); G4=leafs('hd',[(.3,.05,.01),(.42,.09,.014),(.52,.15,.02)])
if SPR: G1=leafs('ha',[(.07,.17,.018),(.12,.27,.03),(.19,.37,.05),(.27,.45,.08)]); G2=leafs('hb',[(.055,.14,.018),(.09,.22,.028),(.14,.31,.04),(.2,.38,.06)]); G4=leafs('hd',[(.62,.36,.42),(.72,.48,.54),(.8,.62,.66)])
if WIN: G1=G2=G3=G4=[snowm,snowm]
RM=leafs('rm',[(.05,.004,.008),(.12,.007,.014),(.2,.014,.02)]) if not WIN else [snowm]
BG=dict(oak=[bigtree(10,s,G1,tb,.25,.17,.55) for s in(1,2)],pop=[bigtree(10,s,G2,tb,.17,.13,1.0) for s in(3,4)],birch=[bigtree(10,s,G3,bir,.17,.3,.8,.75,.0075) for s in(5,6)],lind=[bigtree(10,7,G2,tb,.29,.18,.6,1.15)],gold=[bigtree(10,8,G4,tb,.24,.2,.7,.8)])
CN=[conifer(10,s,64,2) for s in range(20,24)]
def plant(me,px,y,top,wid=1.):
    if os.environ.get('EQ')=='1': return
    """Посадити дерево так, щоб верхівка стала на потрібну висоту кадру."""
    x=X(px,y); z=gz(x,y); s=(Z(top,y)-z)/10
    if s<=.05: return
    o=bpy.data.objects.new('T',me); C.objects.link(o); o.location=(x,y,z-.03); o.scale=(s*wid,s*wid,s); o.rotation_euler=(random.gauss(0,.015),random.gauss(0,.015),random.random()*6.28)
rnd=random.Random(4)
def belt(n,y0,y1,top,kinds,skip=lambda p,y:False,x0=-230,x1=1830):
    if os.environ.get('EQ')=='1': return
    for i in range(n):
        y=y0+(y1-y0)*rnd.random(); p=rnd.uniform(x0,x1)
        if skip(p,y): continue
        x=X(p,y)
        if any(math.hypot((x-c[0])/c[2],(y-c[1])/c[3])<1.1 for c in LK): continue
        k=rnd.choice(kinds); me=rnd.choice(CN if k=='con' else BG[k]); plant(me,p,y,top(p)+rnd.gauss(0,26),rnd.uniform(.85,1.2)*(.8 if k=='con' else 1))
def bush2(seed,cols,fl=None,nl=15000,share=.0,ball=0,flat=.78):
    """Кущ: горбкувата крона; квіти поодинці або кулястими суцвіттями."""
    R=np.random.RandomState(seed); a=R.normal(0,1,(nl,3)); a[:,2]=np.abs(a[:,2])*.95-.12; a/=np.linalg.norm(a,axis=1)[:,None]
    rr=np.array([.8+.32*fb(p[0]*2.1+seed,p[1]*2.1,p[2]*2.1,3) for p in a])*(1-.4*R.rand(nl)**2.4); q=a*rr[:,None]*np.array([1,1,flat]); mi=R.randint(0,len(cols),nl); size=np.full(nl,.034)
    if ball:
        cc=q[R.choice(nl,ball)]; cc=cc/np.linalg.norm(cc,axis=1)[:,None]*(np.linalg.norm(cc,axis=1)[:,None]*.5+.52)*np.array([1,1,1]); b=R.normal(0,1,(ball*70,3)); b/=np.linalg.norm(b,axis=1)[:,None]; q2=np.repeat(cc,70,0)+b*.075; q=np.concatenate([q,q2]); a=np.concatenate([a,b]); mi=np.concatenate([mi,np.full(len(q2),len(cols))]); size=np.concatenate([size,np.full(len(q2),.026)])
    elif share: mi[R.rand(nl)<share]=len(cols)
    n=a+R.normal(0,.45,a.shape); n/=np.linalg.norm(n,axis=1)[:,None]; u=np.cross(n,R.normal(0,1,n.shape)); u/=np.linalg.norm(u,axis=1)[:,None]; w=np.cross(n,u); z=(size*R.uniform(.7,1.3,len(q)))[:,None]
    VV=np.stack([q-u*z*1.3,q+w*z*.7,q+u*z*1.3,q-w*z*.7],1).reshape(-1,3)+np.array([0,0,.12]); me=bpy.data.meshes.new('b2'); me.from_pydata(VV.tolist(),[],np.arange(len(VV)).reshape(-1,4).tolist()); [me.materials.append(m_) for m_ in cols+([fl] if fl else [])]; me.polygons.foreach_set('material_index',mi.astype(np.int32)); me.update(); return me
def setb(me,x,y,s,sz=1.):
    o=bpy.data.objects.new('B',me); C.objects.link(o); o.location=(x,y,gz(x,y)-.03); o.scale=(s,s,s*sz); o.rotation_euler=(0,0,rnd.random()*6.28)
wf_=mat('wfl',(.93,.92,.88),.6); pf_=mat('pfl',(.8,.3,.5),.6); of_=mat('ofl',(.95,.3,.015),.55); yf_=mat('yfl',(.92,.66,.03),.55); vf_=mat('vfl',(.3,.14,.6),.6)
bgw=leafs('bgw',[(.05,.06,.03),(.08,.07,.04)]) if WIN else None
if WIN: G1=G2=G3=[bgw[0],snowm,snowm]; wf_=pf_=vf_=snowm
B_rh=bush2(1,G2[:3],wf_,ball=52); B_pk=bush2(2,G2[:3],pf_,ball=44); B_gr=bush2(3,G1[:3]); B_lt=bush2(4,G3[:3]); B_mp=bush2(5,RM,nl=17000,flat=.95); B_hy=bush2(6,G1[:3],vf_,ball=40)
gf=grass_mat('gfount',(.04,.09,.03),(.12,.24,.09),(.3,.42,.2),(.4,.4,.2)); FN=[tuft(s,330,.12,.62,.006,gf,8) for s in(90,91)]
def lily(seed,pc):
    R=random.Random(seed); V=[];F=[];mi=[]
    for i in range(26):
        x,y=R.gauss(0,.17),R.gauss(0,.17); h=R.uniform(.26,.42); lx,ly=R.gauss(0,.05),R.gauss(0,.05); k=len(V); V+=[(x-.003,y,0),(x+.003,y,0),(x+lx+.003,y+ly,h),(x+lx-.003,y+ly,h)]; F.append((k,k+1,k+2,k+3)); mi.append(1); c=(x+lx,y+ly,h); tx,ty=R.gauss(0,.5),R.gauss(-.35,.4)
        for p in range(6): a=p/6*6.283+R.random()*.3; k=len(V); rr=.045; ca,sa=math.cos(a),math.sin(a); f=lambda t,w,z:(c[0]+(ca*t-sa*w)*rr,c[1]+(sa*t+ca*w)*rr,c[2]+z*rr+(ca*t*tx+sa*t*ty)*rr*.6); V+=[f(0,0,0),f(.6,.33,.45),f(1.15,0,.6),f(.6,-.33,.45)]; F.append((k,k+1,k+2,k+3)); mi.append(0)
    me=bpy.data.meshes.new('ly'); me.from_pydata(V,[],F); me.materials.append(pc); me.materials.append(mat('stem',(.06,.12,.02),.7)); me.polygons.foreach_set('material_index',mi); me.update(); return me
LO=[lily(1,of_),lily(2,of_)]; LY=[lily(3,yf_)]; LV_=[lily(4,vf_)]; LW=[lily(5,wf_)]
mul=mat('mulch',(.14,.07,.04),.95,noise_=(.05,.026,.016),bump=1,bscale=26)
BEDS=[]
def bed(cx,cy,rx,ry):
    BEDS.append((cx,cy,rx*1.02,ry*1.02)); v=[(cx,cy,gz(cx,cy)+.05)]; n=40; f=[]
    for j in(.6,1.):
        for i in range(n): a=i/n*6.283; k=j*(1+.07*math.sin(a*3+cx)); x,y=cx+rx*k*math.cos(a),cy+ry*k*math.sin(a); v.append((x,y,gz(x,y)+(.055 if j<1 else .0)))
    for i in range(n): f+=[(0,1+i,1+(i+1)%n),(1+i,1+n+i,1+n+(i+1)%n,1+(i+1)%n)]
    mesh('bed',v,f,mul,True)
def fill(ms,cx,cy,rx,ry,n,s):
    for i in range(n): a=rnd.random()*6.283; q=rnd.random()**.5; setb(rnd.choice(ms),cx+rx*q*math.cos(a),cy+ry*q*math.sin(a),s*rnd.uniform(.8,1.2))
def bridge(A,B_,wd=.62,arch=.34,rl=.5,np_=9):
    A,B_=Vector(A),Vector(B_); d=(B_-A); L=d.length; d.normalize(); s=Vector((-d.y,d.x,0)); pt=mat('brg',(.045,.12,.1),.5,noise_=(.03,.085,.07),bump=.15,bscale=14); dk=mat('brd',(.34,.28,.21),.8,noise_=(.2,.16,.12),bump=.5,bscale=12) if not WIN else snowm
    f=lambda t,o,z: A+d*L*t+s*o+Vector((0,0,z+arch*4*t*(1-t))); n=int(L/.105)
    for i in range(n):
        t=(i+.5)/n; o=wbox(-.047,.047,-wd/2,wd/2,-.02,.02,dk,.006); o.location=f(t,0,.05); sl=math.atan2(arch*4*(1-2*t),L); o.rotation_euler=(d.to_3d().to_track_quat('X','Z')).to_euler(); o.rotation_euler.rotate_axis('Y',-sl)
    for q in(-1,1):
        o_=q*wd/2
        for z,r_ in((.0,.045),(rl*.54,.016),(rl,.026)): tube([tuple(f(t,o_,z)) for t in np.linspace(0,1,25)],r_,pt)
        for i in range(np_):
            t=i/(np_-1); b,e=f(t,o_,-.05),f(t,o_,rl+.05); tube([tuple(b),tuple(e)],.026,pt,False); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=14,v_segments=8,radius=.04); me=bpy.data.meshes.new('bl'); bm.to_mesh(me); bm.free(); obj('bl',me,pt).location=e+Vector((0,0,.025))
def pond():
    pm=mat('pond',(.012,.022,.018),.025,bump=.09,bscale=3.2); pm.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=1.; b_=pm.node_tree.nodes['Principled BSDF']; b_.inputs['Base Color'].default_value=(.62,.68,.7,1); b_.inputs['Base Color'].default_value=(.7,.75,.76,1) if VAR in 'de' else (.62,.68,.7,1); b_.inputs['Metallic'].default_value={'e':1.,'d':1.,'a':.45,'c':.26}[VAR]
    E_=VAR=='e'
    if WIN: pm=mat('ice',(.2,.36,.5),.1,noise_=(.5,.64,.76),bump=.12,bscale=1.1)
    def rp():
        if not E_: return rnd.uniform(-8.6,8.6),rnd.uniform(-5.5,-1.5)
        i=rnd.randrange(len(STR)-1); t=rnd.random(); a,b=STR[i],STR[i+1]; L=math.hypot(b[0]-a[0],b[1]-a[1]); o=rnd.uniform(-1.35,1.35)*(a[2]+t*(b[2]-a[2])); return a[0]+t*(b[0]-a[0])-(b[1]-a[1])/L*o,a[1]+t*(b[1]-a[1])+(b[0]-a[0])/L*o
    if E_: mesh('pw',[(-16,-6.4,GZ+WL),(22,-6.4,GZ+WL),(22,18,GZ+WL),(-16,18,GZ+WL)],[(0,1,2,3)],pm)
    else: mesh('pw',[(-13,-6.4,GZ+WL),(13,-6.4,GZ+WL),(13,-1.4,GZ+WL),(-13,-1.4,GZ+WL)],[(0,1,2,3)],pm)
    st=[mat('stn%d'%i,c,.8,noise_=tuple(k*.55 for k in c),bump=.6,bscale=8) for i,c in enumerate([(.42,.4,.37),(.3,.3,.29),(.38,.33,.27)])]
    n=0
    for i in range(9000):
        x,y=rp(); p=pond_d(x,y)
        if 1.0<p<1.22 and rnd.random()<.55*max(0,fb(x*1.2,y,31,2)+.25):
            bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=rnd.uniform(.03,.1))
            for v in bm.verts: v.co*=1+.35*noise.noise(v.co*9+Vector((x*7,y*7,0)))
            me=bpy.data.meshes.new('st'); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o=obj('st',me,rnd.choice(st)); o.location=(x,y,gz(x,y)+.01); o.scale=(1.2,1,.65); n+=1
    gr=grass_mat('greed',(.04,.08,.012),(.12,.24,.03),(.3,.4,.09),(.4,.36,.16)) if not(WIN or AUT) else grass_mat('greed',(.12,.08,.035),(.3,.22,.09),(.46,.36,.17),(.5,.4,.22)); RD_=[tuft(s,34,.07,.42,.0045,gr,3) for s in range(60,66)]
    for i in range(20000 if E_ else 16000):
        x,y=rp(); p=pond_d(x,y)
        if .93<p<1.2 and rnd.random()<(.04 if VAR in 'de' else .16)+(.4 if VAR in 'de' else .9)*max(0,fb(x*.9,y*.7,12,2)): o=bpy.data.objects.new('r',rnd.choice(RD_)); C.objects.link(o); k=rnd.uniform(.5,1.1); o.location=(x,y,max(gz(x,y),GZ+WL-.1)-.02); o.scale=(k,k,k*(1 if E_ or y>-3.4 else .7)); o.rotation_euler=(0,0,rnd.random()*6.28)
    if WIN: return
    pad=mat('pad',(.05,.16,.03) if not AUT else (.17,.15,.03),.35)
    for cx,cy in(((-4.7,-3.0),(-1.2,-3.55),(5.1,-3.3)) if VAR=='a' else ((-5.6,-1.0),(-1.6,1.3),(8.6,9.0),(3.1,4.3)) if E_ else ((-2.6,-3.75),(5.2,-3.4)) if VAR=='d' else ((-3.6,-3.8),)):
        for i in range(17):
            x,y=cx+rnd.gauss(0,.4),cy+rnd.gauss(0,.17); r=rnd.uniform(.05,.1); a0=rnd.random()*6.28
            if pond_d(x,y)>.85: continue
            mesh('pd',[(x,y,GZ+WL+.006)]+[(x+r*math.cos(a0+a),y+r*math.sin(a0+a),GZ+WL+.008) for a in np.linspace(.25,6.03,18)],[(0,j,j+1) for j in range(1,18)],pad)
            if not AUT and rnd.random()<.22:
                for q in range(3):
                    V=[];F=[]
                    for j in range(8): a=j/8*6.283+q*.4; c_,s__=math.cos(a),math.sin(a); rr=.055-.012*q; k=len(V); b=GZ+WL+.015; V+=[(x,y,b),(x+c_*rr*.6-s__*.014,y+s__*rr*.6+c_*.014,b+.018+.014*q),(x+c_*rr,y+s__*rr,b+.03+.02*q),(x+c_*rr*.6+s__*.014,y+s__*rr*.6-c_*.014,b+.018+.014*q)]; F.append((k,k+1,k+2,k+3))
                    mesh('wl',V,F,pf_ if (cx+x)%2<1 else wf_)
if VAR=='a':
    pond(); bridge((3.35,-2.12,GZ+.03),(1.2,-4.45,GZ+.05))
    top=lambda p: 150+60*math.sin(p*.006+1)+(110*math.exp(-((p-770)/190)**2))
    belt(420,24,56,top,['con','con','pop','oak','lind'])
    belt(26,13,22,lambda p:top(p)+10,['con','pop','oak','birch'],lambda p,y:470<p<1010)
    plant(BG['birch'][0],742,9,118); plant(BG['birch'][1],1005,14,205); plant(BG['oak'][0],1500,6.5,120); plant(BG['birch'][1],1215,11,150); plant(BG['oak'][1],-95,5,100)
    for x,y,b,s in((-6.9,-1.9,B_gr,.42),(4.6,-1.75,B_rh,.4),(-7.6,-4.6,B_pk,.5),(6.6,-4.7,B_hy,.45)): setb(b,x,y,s)
    for x,y in((-5.6,-2.1),(.35,-2.1),(4.2,-4.5),(-3.4,-4.75)): setb(rnd.choice(FN),x,y,.62)
    fill(LO,-6.3,-2.0,.45,.12,7,.75); fill(LY,3.95,-1.85,.35,.1,5,.75); fill(LW,-2.2,-4.85,.6,.12,6,.7)
def mirror(me,x,y,h,wid=1.):
    """Дерево, яке видно лише у відбитті на воді."""
    o=bpy.data.objects.new('M',me); C.objects.link(o); o.location=(x,y,GZ-.05); o.scale=(h/10*wid,h/10*wid,h/10); o.rotation_euler=(0,0,rnd.random()*6); o.visible_camera=o.visible_diffuse=o.visible_shadow=o.visible_transmission=False
if VAR=='d':
    pond(); bridge((-.1,-2.6,GZ+.0),(3.3,-4.2,GZ+.0),.52,.15,.35,12)
    # узлісся: ліворуч високе й близьке, далі низька лінія лісу
    def top(p): q=min(1,max(0,(p+60)/520)); q=q*q*(3-2*q); return 175*(1-q)+262*q+9*math.sin(p*.02)+6*math.sin(p*.051)
    belt(300,60,92,lambda p:top(p)+6,['con','con','con','pop','oak'])
    belt(60,44,58,lambda p:top(p)-6,['con','con','birch','pop'],lambda p,y:p>430)
    belt(34,24,36,lambda p:top(p)-40,['con','con','con','birch'],lambda p,y:p>90)
    belt(34,52,60,lambda p:top(p)+18,['oak','lind','pop'],lambda p,y:p<480 or 660<p<830)
    plant(BG['birch'][0],742,40,116,.92); plant(BG['birch'][1],1206,46,205,.95); plant(BG['birch'][0],1268,52,232); plant(BG['oak'][0],1570,38,196,1.1); plant(BG['birch'][1],1660,30,160); plant(BG['oak'][1],1760,24,120); plant(BG['birch'][1],330,38,196); plant(CN[1],-110,12,20)
    for px in range(560,1600,46): 
        y=rnd.uniform(50,58); x=X(px+rnd.uniform(-20,20),y)
        if not any(math.hypot((x-c[0])/c[2],(y-c[1])/c[3])<1.15 for c in LK): o=bpy.data.objects.new('B',rnd.choice([B_gr,B_lt])); C.objects.link(o); s=rnd.uniform(.5,1.2); o.location=(x,y,gz(x,y)-.1); o.scale=(s,s,s*.9)
    # відбиття: береза посередині, ялини ліворуч і праворуч
    mirror(BG['birch'][0],-1.75,-.2,2.2,.95); mirror(BG['birch'][1],4.3,.4,1.9)
    for x,h_ in((-8.6,2.3),(-8.0,2.0),(-7.5,2.25),(-7.0,1.7),(-6.6,1.9),(-6.1,1.35),(-5.7,1.5),(6.4,1.4),(7.0,1.7),(7.6,1.5)): mirror(rnd.choice(CN),x,.3+rnd.random()*.3,h_,1.1)
    fill(LW,-7.0,-2.35,.4,.1,4,.5)
def place_e():
    """Групи стають на свої місця, між ними прокладаються кабелі; координати для картки пишуться у файл."""
    for o in GR.get('drop',[]): bpy.data.objects.remove(o)
    for k,m in MG.items():
        e=bpy.data.objects.new('G'+k,None); C.objects.link(e); e.matrix_world=m
        for o in GR[k]+(GR['dev'] if k=='shed' else []): o.parent=e
    om=mat('or2',(.75,.17,.015),.45); gy=mat('gyp',(.3,.31,.33),.45); W=lambda k,px,y,py: MG[k]@Vector((X(px,y),y,Z(py,y)))
    g_=lambda p,h=.07: Vector((p[0],p[1],max(gz(p[0],p[1]),GZ+WL+.02)+h))
    def ground_run(ps,h=.07):
        out=[]
        for a,b in zip(ps,ps[1:]):
            n=max(2,int(math.hypot(b[0]-a[0],b[1]-a[1])/.35)); out+=[g_((a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n),h) for i in range(n)]
        return out+[g_(ps[-1],h)]
    A,B_=Vector((*BA,GZ+.02)),Vector((*BB,GZ+.02)); d=(B_-A).normalized(); s=Vector((-d.y,d.x,0)); Lb=(B_-A).length
    br=lambda o,z: [A+d*Lb*t+s*o+Vector((0,0,z+.24*4*t*(1-t))) for t in np.linspace(0,1,15)]
    mb,mh,mp_=W('meter',1036,.2,600),W('meter',1084,.2,600),W('meter',1108,.2,600)
    end=W('shed',984,-.3,672); deye=W('shed',592,-.3,643); avr=W('house',1289,-.05,618)
    # Жодна лінія не перетинає іншу: резерв іде над шиною й відходить угору до хати, шина нижче; на містку ввід над шиною.
    up=lambda p,h: Vector((p.x,p.y,GZ+h)); a0=A-s*.5; ray=lambda m,y: (m.x*(D+y)/(D+m.y),y)
    H=.09; at=lambda p,h=H: Vector((p[0],p[1],GZ+h)); b0=B_-s*.5
    r1=[end,end+Vector((.16,.074,0)),at((end.x+.16,end.y+.074)),at(a0,.06),at(b0,.06)]+[at(ray(mb,2.6)),W('meter',1050,.5,470)]
    r2=[W('meter',1110,.5,470),at(ray(mh,2.6),.17)]+[at(b0+s*.02,.165),at(a0+s*.02,.165),at((avr.x+.14,avr.y-.12)),avr+Vector((.14,-.05,0))]
    e2=W('shed',990,-.3,652); r3=[deye,W('shed',592,-.3,652),e2,at((e2.x+.3,e2.y+1.6)),at((avr.x-.14,avr.y-.12)),avr+Vector((-.14,-.05,0))]
    # від опори до лічильника
    pb=W('pole',1201,.35,690); rm=ray(mp_,pb.y); r4=[at(pb),at(rm),Vector((*rm,GZ+.62))]
    _c0=set(bpy.data.objects); tube([tuple(W('pole',1201,.35,200)),tuple(at(pb))],.045,rub,False)
    for r,m_,w in((r1,copper,.05),(r2,gy,.05),(r3,om,.05),(r4,rub,.045)): tube([tuple(p) for p in r],w,m_,False)
    GR['cab']=list(set(bpy.data.objects)-_c0)
    # асфальт: дорога в куті, доріжки до містка й хати
    asp=mat('asph',(.115,.12,.13) if not WIN else (.5,.54,.6),.85,noise_=(.06,.063,.07) if not WIN else (.2,.21,.24),bump=.6,bscale=30)
    for P in(ROAD,TRK,DOOR):
        pts=[]
        for a,b in zip(P,P[1:]):
            n=max(2,int(math.hypot(b[0]-a[0],b[1]-a[1])/.15)); pts+=[tuple(a[k]+(b[k]-a[k])*i/n for k in range(3)) for i in range(n)]
        pts.append(P[-1]); v=[];f=[]; M=10
        for i,p in enumerate(pts):
            a,b=pts[max(0,i-3)],pts[min(len(pts)-1,i+3)]; l=math.hypot(b[0]-a[0],b[1]-a[1]); nx_,ny_=-(b[1]-a[1])/l,(b[0]-a[0])/l
            for j in range(M+1): o=(2*j/M-1)*p[2]*1.05; x,y=p[0]+nx_*o,p[1]+ny_*o; v.append((x,y,gz(x,y)+(.03 if 0<j<M else -.03)))
        for i in range(len(pts)-1): f+=[(i*(M+1)+j,i*(M+1)+j+1,(i+1)*(M+1)+j+1,(i+1)*(M+1)+j) for j in range(M)]
        mesh('asp',v,f,asp,True)
    # координати для картки
    pr=lambda p:[round(800+p[0]*100*D/(D+p[1]),1),round(450-100*(EYE+(p[2]-EYE)*D/(D+p[1])),1)]
    import json
    J=dict(bus=[pr(p) for p in r1],home=[pr(p) for p in r2],ups=[pr(p) for p in r3],grid=[pr(p) for p in r4],col={k:dict(top=pr(W('shed',c,.2,405)),dev=pr(W('shed',c,.6,490)),lab=pr(W('shed',c,.6,600)),leg=pr(W('shed',c,-.3,645)),bus=pr(W('shed',c,-.3,672))) for k,c in COL.items()},deye_bus=pr(W('shed',532,-.3,672)),deye_leg=pr(W('shed',532,-.3,645)),
        dc=[pr(W('shed',c,.6,500)) for c in(618,666,782,841)],cells=[[pr(W('shed',724-42+k*7.6,.56,443+i*27.2)) for k in range(6)]+[pr(W('shed',682,.56,451+i*27.2))] for i in range(4)],
        lcd=[pr(W('meter',996-.0,0,281)),pr(W('meter',1172,0,511))],cab=[pr(W('meter',979,0,238)),pr(W('meter',1189,0,608))],avr=[pr(W('house',1261,-.04,556)),pr(W('house',1317,-.04,618))],boil=[pr(W('house',a,1.,b)) for a,b in((1354,588),(1406,588),(1471,560))],room=[pr(W('house',1321,.3,516)),pr(W('house',1588,.3,676))],house=[pr(W('house',1257,.3,384)),pr(W('house',1597,.3,690))],pole=[pr(W('pole',1201,.35,z)) for z in(172,200,690)],arm=pr(W('pole',1225,.5,150)))
    json.dump(J,open(out.replace('.png','.json'),'w'))
def villa(px,py):
    """Одноповерховий будинок на задньому плані: сірий дах, білий ґанок із колонами, фронтон, вікна з віконницями."""
    x0,y0=GX(px,py); z0=min(gz(x0+a,y0+b) for a in(-5,0,5) for b in(-2,0,5)); e=bpy.data.objects.new('villa',None); C.objects.link(e); had=set(bpy.data.objects)
    wl=mat('vw',(.8,.74,.56),.75,noise_=(.74,.68,.5),bump=.15,bscale=14); tr=mat('vt',(.9,.9,.88),.6); rf=brick('vroof',(.13,.135,.15),(.2,.2,.21),(.05,.05,.055),2.6); sh=mat('vs',(.03,.045,.06),.6); rf=snowm if WIN else rf; br_=brick('vb',(.36,.13,.075),(.26,.09,.055),(.42,.38,.33),3); fl=mat('vf',(.5,.47,.42),.8); dr=mat('vd',(.36,.05,.03),.35)
    gl=mat('vg',(.03,.05,.07),.08)
    if DARK: b=gl.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(1,.5,.17,1); b.inputs['Emission Strength'].default_value=1.25
    H=2.65; bx=lambda *a: wbox(*a,.0) if False else wbox(*a)
    # цоколь, стіни
    wbox(-6.3,6.3,-.05,6.2,-1.2,.28,br_,.01); wbox(-6.3,-1.0,-1.75,0,-1.2,.26,br_,.01); wbox(-6.35,-1.0,-1.8,0,.26,.32,fl,.01); wbox(-1.0,2.1,-1.5,0,-1.2,.28,br_,.01)
    wbox(-6.2,6.2,0,6.1,.28,H+.28,wl,.01); wbox(-.95,2.05,-1.45,.2,.28,H+.28,wl,.01)
    # сайдинг: тіньові шви між дошками
    sd=mat('vsd',(.42,.38,.28),.9)
    for k in range(1,14):
        z=.28+k*.19; wbox(-6.2,6.2,-.012,.01,z,z+.022,sd,0); wbox(-.95,2.05,-1.462,-1.44,z,z+.022,sd,0); wbox(-6.212,-6.19,0,6.1,z,z+.022,sd,0)
    # дах вальмовий + фронтон + навіс ґанку
    zt=H+.28; o=.42
    def slab(v,f,m): mesh('vr',v,f,m)
    A=[(-6.2-o,-o,zt),(6.2+o,-o,zt),(6.2+o,6.1+o,zt),(-6.2-o,6.1+o,zt),(-3.4,3.05,zt+2.35),(3.4,3.05,zt+2.35)]; slab(A,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],rf); wbox(-6.2-o,6.2+o,-o,6.1+o,zt-.16,zt,tr,.01)
    slab([(-6.2-o,-2.05,zt-.02),(-1.0,-2.05,zt-.02),(-1.0,.9,zt+.98),(-5.3,.9,zt+.98),(-6.2-o,-.0,zt+.02)],[(0,1,2,3),(0,3,4)],rf); wbox(-6.2-o,-1.0,-2.05,-1.75,zt-.24,zt-.03,tr,.01); wbox(-6.25,-1.0,-1.8,-1.55,zt-.42,zt-.2,tr,.01)
    g0_,g1_,gy,gt=-1.3,2.4,-1.75,zt+1.72; xm=(g0_+g1_)/2
    slab([(g0_,gy,zt-.06),(xm,gy,gt),(xm,2.6,gt),(g0_,2.6,zt-.06),(g1_,gy,zt-.06),(g1_,2.6,zt-.06)],[(0,1,2,3),(1,4,5,2)],rf)
    slab([(-.95,-1.45,zt),(2.05,-1.45,zt),(xm,-1.45,gt-.24)],[(0,1,2)],wl)
    for a,b in(((g0_,zt-.08),(xm,gt-.02)),((g1_,zt-.08),(xm,gt-.02))): tube([(a[0],gy-.02,a[1]),(b[0],gy-.02,b[1])],.085,tr,False)
    wbox(-.95,2.05,-1.5,-1.44,zt-.1,zt+.06,tr,.01); wbox(xm-.22,xm+.22,-1.49,-1.45,zt+.55,zt+1.0,tr,.01); wbox(xm-.15,xm+.15,-1.51,-1.47,zt+.62,zt+.93,sh,.005)
    # колони ґанку, поруччя, сходи
    for x in(-6.12,-4.85,-3.58,-2.3,-1.12): wbox(x-.11,x+.11,-1.78,-1.56,.32,zt-.4,tr,.02); wbox(x-.16,x+.16,-1.83,-1.51,.32,.5,tr,.01); wbox(x-.16,x+.16,-1.83,-1.51,zt-.55,zt-.42,tr,.01)
    for k in range(3): wbox(-3.45,-2.42,-1.8-.3*(k+1),-1.8-.3*k,-.6,.24-.09*k,fl,.01)
    # вікна
    def win(x,w,z1,z2,y,shut=True,n=2):
        wbox(x-w/2-.09,x+w/2+.09,y-.05,y,z1-.09,z2+.11,tr,.008); wbox(x-w/2,x+w/2,y-.07,y-.02,z1,z2,gl,.003)
        for i in range(1,n): u=x-w/2+w*i/n; wbox(u-.025,u+.025,y-.09,y-.06,z1,z2,tr,.003)
        wbox(x-w/2,x+w/2,y-.09,y-.06,(z1+z2)/2-.025,(z1+z2)/2+.025,tr,.003)
        if shut:
            for s_ in(-1,1): u=x+s_*(w/2+.3); wbox(u-.17,u+.17,y-.05,y,z1-.05,z2+.05,sh,.006)
    win(-5.5,.85,.75,2.45,0); win(-4.2,.85,.75,2.45,0); win(-1.75,.75,.75,2.45,0,False); win(3.35,1.0,.95,2.45,0); win(5.1,1.0,.95,2.45,0)
    wbox(-3.35,-2.5,-.06,0,.32,2.55,tr,.01); wbox(-3.25,-2.6,-.09,-.03,.34,2.42,dr,.01)
    # еркер
    wbox(-.35,1.45,-1.95,-1.4,.28,2.62,wl,.01); wbox(-.45,1.55,-2.05,-1.4,2.62,2.74,tr,.01); slab([(-.45,-2.05,2.74),(1.55,-2.05,2.74),(1.3,-1.45,3.05),(-.2,-1.45,3.05)],[(0,1,2,3)],rf); win(.55,1.5,.85,2.4,-1.95,False,3)
    wbox(4.2,4.85,2.6,3.25,zt+1.4,zt+3.0,br_,.01)
    for o_ in set(bpy.data.objects)-had: o_.parent=e
    e.location=(x0,y0,z0+.12); e.rotation_euler=(0,0,R_(-9)); M_=Matrix.Translation(e.location)@Matrix.Rotation(R_(-9),4,'Z')
    def sb(me,x,y,s,sz=1): p=M_@Vector((x,y,0)); o1=bpy.data.objects.new('vb',me); C.objects.link(o1); o1.location=(p.x,p.y,gz(p.x,p.y)-.05); o1.scale=(s,s,s*sz); o1.rotation_euler=(0,0,rnd.random()*6)
    for x,y,b,s in((-6.4,-2.4,B_gr,.75),(-5.3,-2.4,B_lt,.5),(-4.3,-2.4,B_rh,.5),(-1.7,-2.5,B_gr,.55),(-.5,-2.6,B_pk,.5),(1.7,-2.5,B_gr,.6),(2.7,-.8,B_rh,.6),(4.2,-.8,B_gr,.62),(5.8,-.8,B_lt,.6),(6.9,.3,B_gr,1.0),(-7.4,-.6,B_gr,1.1)): sb(b,x,y,s)
    if DARK: lp=M_@Vector((-2.95,-1.2,2.4)); light('POINT',(lp.x,lp.y,z0+2.5),60,(1,.68,.36),.15)
    p=M_@Vector((4.0,-3.6,0)); o1=bpy.data.objects.new('T',BG['lind'][0]); C.objects.link(o1); o1.location=(p.x,p.y,gz(p.x,p.y)-.05); o1.scale=(.42,.42,.36)
if VAR=='e':
    pond(); bridge((*BA,GZ+.02),(*BB,GZ+.02),.72,.24,.44,12)
    def top(p): q=min(1,max(0,(p+60)/520)); q=q*q*(3-2*q); return 165*(1-q)+262*q+9*math.sin(p*.02)+6*math.sin(p*.051)
    belt(300,60,92,lambda p:top(p)+6,['con','con','con','pop','oak'])
    belt(60,44,58,lambda p:top(p)-6,['con','con','birch','pop'],lambda p,y:p>430 and not 1130<p<1510)
    belt(38,24,36,lambda p:top(p)-45,['con','con','con','birch'],lambda p,y:p>110)
    belt(34,52,60,lambda p:top(p)+18,['oak','lind','pop'],lambda p,y:p<480 or 700<p<880)
    plant(BG['birch'][0],800,52,108,.95); plant(BG['birch'][1],1138,64,214,.95); villa(1322,368);
    for px_,y_,tp,k_ in((1190,58,196,'oak'),(1245,62,172,'lind'),(1300,60,186,'pop'),(1352,64,166,'oak'),(1408,60,180,'lind'),(1462,58,192,'oak'),(1225,55,226,'pop'),(1440,54,214,'birch')): plant(BG[k_][0],px_,y_,tp,1.15)
    plant(BG['oak'][0],1640,34,190,1.1); plant(BG['birch'][1],1740,24,140); plant(BG['birch'][1],330,38,196); plant(CN[1],-120,11,15); plant(CN[2],20,17,95)
    for px in range(430,1700,44):
        y=rnd.uniform(48,58); x=X(px+rnd.uniform(-20,20),y)
        if 1130<px<1520: continue
        o=bpy.data.objects.new('B',rnd.choice([B_gr,B_lt])); C.objects.link(o); s=rnd.uniform(.5,1.2); o.location=(x,y,gz(x,y)-.1); o.scale=(s,s,s*.9)
    mirror(BG['birch'][0],-.75,3.1,2.5,.95); mirror(BG['birch'][1],9.6,13.6,3.2)
    for x,h_ in((-10.4,2.6),(-9.7,2.3),(-9.0,2.5),(-8.4,1.9),(-7.8,2.1),(-7.1,1.5),(-6.5,1.6),(-5.8,1.2)): mirror(rnd.choice(CN),x,(x+8)*.47+.2+rnd.random()*.3,h_,1.1)
    if not WIN: fill(LW,-9.0,-.2,.35,.12,4,.5); fill(LO,HS0[0]-1.55,HS0[1]-.35,.3,.12,6,.6)
    setb(B_rh,HS0[0]+2.35,HS0[1]-.1,.45); setb(B_gr,HS0[0]-2.3,HS0[1]+.2,.5)
if VAR=='b':
    top=lambda p: 165+50*math.sin(p*.008+.5)+26*math.sin(p*.021)
    belt(360,20,50,top,['oak','pop','lind','oak','con','gold'])
    belt(34,10,18,lambda p:top(p)-5,['oak','pop','lind','birch'],lambda p,y:600<p<1000)
    plant(BG['oak'][0],742,7.5,112,1.1); plant(BG['lind'][0],1010,12,170); plant(BG['oak'][1],1480,6,104); plant(BG['gold'][0],1200,9,170); plant(CN[0],1690,6,110); plant(BG['birch'][0],-80,5,96)
    for cx,cy,rx,ry in((-4.6,-3.55,1.45,.42),(1.35,-3.75,1.15,.32),(3.4,-1.98,1.0,.2)): bed(cx,cy,rx,ry)
    for x,y,b,s in((-5.3,-3.45,B_mp,.52),(-4.5,-3.4,B_rh,.4),(-3.75,-3.5,B_lt,.3),(1.05,-3.65,B_pk,.33),(1.8,-3.7,B_gr,.28),(3.9,-1.9,B_rh,.3),(3.05,-1.9,B_mp,.3)): setb(b,x,y,s)
    fill(LO,-4.5,-3.86,.95,.07,15,.6); fill(LY,-3.35,-3.62,.18,.12,5,.55); fill(LO,1.5,-3.97,.75,.06,9,.52); fill(LV_,.45,-3.75,.15,.12,6,.55); fill(LO,3.45,-2.07,.7,.05,8,.5)
    for x,y in((-5.95,-3.6),(2.3,-3.8),(2.55,-1.98)): setb(FN[0],x,y,.55)
if VAR=='c':
    pond(); top=lambda p: 170-45*math.sin(p*.0042+.4)+22*math.sin(p*.017)
    belt(620,20,62,top,['con'])
    belt(22,12,19,lambda p:top(p)-15,['con','con','birch'],lambda p,y:560<p<1010)
    plant(BG['birch'][0],742,8,120); plant(BG['birch'][1],1012,15,190); plant(BG['oak'][1],1490,6.5,118); plant(BG['birch'][1],1205,10,150); plant(BG['oak'][0],-90,4.6,60)
    for x,y in((-6.4,-3.1),(.9,-3.7),(3.9,-4.2),(5.6,-2.3)): setb(FN[1],x,y,.6)
    for x,y,b,s in((-7.0,-2.2,B_gr,.5),(6.5,-4.6,B_hy,.4)): setb(b,x,y,s)
    fill(LW,2.3,-3.7,1.2,.45,20,.5); fill(LV_,-5.3,-4.2,.7,.25,12,.5); fill(LY,2.9,-2.6,1.3,.35,11,.48); fill(LV_,1.0,-3.0,.5,.3,7,.45)
