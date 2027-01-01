import bpy, bmesh, math, os, random, sys, numpy as np
NOLAMP=os.environ.get('NOLAMP')=='1'   # технічне приміщення з вимкненими лампами, лише його фрагмент
VAR=os.environ.get('VAR','')   # нові сцени a/b/c, див. garden.py
from mathutils import Vector, Matrix, noise
season,tod,bare,out,scale,spp=sys.argv[1],sys.argv[2],sys.argv[3]=='1',sys.argv[4],float(sys.argv[5]),int(sys.argv[6])
WIN=season=='winter'; DARK=tod in('evening','night')
random.seed(11); np.random.seed(11)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; C=S.collection
D,EYE=14.,1.9
SPR,AUT=season=='spring',season=='autumn'; VDAY=bool(VAR) and (VAR!='e' or tod=='day')   # VDAY: світло й небо варіанта; інші частини доби мають свої
OFF=0
def X(px,y=0): return (px+OFF-800)/100*(D+y)/D
def Z(py,y=0): return EYE+((450-py)/100-EYE)*(D+y)/D
def K(y): return (D+y)/D/100
GZ=Z(690)
# ---------- матеріали ----------
MATS={}
def fine(m,sc,amt,bump=.3,dist=.004,pore=0):
    """Дрібна фактура: зерно кольору й рельєфу розміром 1/sc м, pore додає темні пори."""
    N=m.node_tree.nodes; Lk=m.node_tree.links; b=N['Principled BSDF']; g=N.new('ShaderNodeNewGeometry'); t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=sc; t.inputs['Detail'].default_value=5; t.inputs['Roughness'].default_value=.7; Lk.new(g.outputs['Position'],t.inputs['Vector'])
    q=N.new('ShaderNodeMapRange'); q.inputs['From Min'].default_value=.3; q.inputs['From Max'].default_value=.7; q.inputs['To Min'].default_value=1-amt; q.inputs['To Max'].default_value=1+amt*.6; Lk.new(t.outputs['Fac'],q.inputs['Value']); f=q.outputs[0]; h=t.outputs['Fac']
    if pore:
        v=N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=sc*.34; Lk.new(g.outputs['Position'],v.inputs['Vector']); w=N.new('ShaderNodeMapRange'); w.inputs['From Min'].default_value=.10; w.inputs['From Max'].default_value=.20; w.inputs['To Min'].default_value=1-pore; Lk.new(v.outputs['Distance'],w.inputs['Value'])
        k=N.new('ShaderNodeMath'); k.operation='MULTIPLY'; Lk.new(f,k.inputs[0]); Lk.new(w.outputs[0],k.inputs[1]); f=k.outputs[0]; k2=N.new('ShaderNodeMath'); k2.operation='MULTIPLY'; Lk.new(h,k2.inputs[0]); Lk.new(w.outputs[0],k2.inputs[1]); h=k2.outputs[0]
    x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; c=b.inputs['Base Color']
    if c.links: Lk.new(c.links[0].from_socket,x.inputs[6])
    else: x.inputs[6].default_value=c.default_value
    Lk.new(f,x.inputs[7]); Lk.new(x.outputs[2],c)
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=dist; Lk.new(h,bp.inputs['Height'])
    if b.inputs['Normal'].links: Lk.new(b.inputs['Normal'].links[0].from_socket,bp.inputs['Normal'])
    Lk.new(bp.outputs[0],b.inputs['Normal'])
def mat(name,col=(.8,.8,.8),rough=.5,metal=0,emit=0,noise_=None,bump=0,bscale=20,coat=0,grain=None):
    if name in MATS: return MATS[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; Lk=m.node_tree.links; b=N['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=coat
    if emit: b.inputs['Emission Color'].default_value=(*col,1); b.inputs['Emission Strength'].default_value=emit
    if noise_ or bump:
        g=N.new('ShaderNodeNewGeometry'); t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=bscale; t.inputs['Detail'].default_value=8; t.inputs['Roughness'].default_value=.62; Lk.new(g.outputs['Position'],t.inputs['Vector'])
        if noise_:
            r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.33; r.color_ramp.elements[1].position=.68
            r.color_ramp.elements[0].color=(*noise_,1); r.color_ramp.elements[1].color=(*col,1); Lk.new(t.outputs['Fac'],r.inputs[0]); Lk.new(r.outputs[0],b.inputs['Base Color'])
        if bump:
            bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.03; Lk.new(t.outputs['Fac'],bp.inputs['Height']); Lk.new(bp.outputs[0],b.inputs['Normal'])
    if grain: fine(m,*grain)
    MATS[name]=m; return m
def imgmat(name,f,rough=.13):
    if name in MATS: return MATS[name]
    m=mat(name,rough=.09,coat=0); m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.12; N=m.node_tree.nodes; t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),f)); m.node_tree.links.new(t.outputs[0],N['Principled BSDF'].inputs['Base Color']); return m
def brick(name,c1,c2,mortar,sc=3.2,axis='XZ'):
    if name in MATS: return MATS[name]
    m=mat(name,rough=.85); N=m.node_tree.nodes; Lk=m.node_tree.links; b=N['Principled BSDF']
    g=N.new('ShaderNodeNewGeometry'); s=N.new('ShaderNodeSeparateXYZ'); c=N.new('ShaderNodeCombineXYZ'); Lk.new(g.outputs['Position'],s.inputs[0]); Lk.new(s.outputs[axis[0]],c.inputs[0]); Lk.new(s.outputs[axis[1]],c.inputs[1])
    t=N.new('ShaderNodeTexBrick'); t.inputs['Scale'].default_value=sc; t.inputs['Mortar Size'].default_value=.013; t.inputs['Mortar Smooth'].default_value=.12; t.inputs['Bias'].default_value=0
    for k,v in(('Color1',c1),('Color2',c2),('Mortar',mortar)): t.inputs[k].default_value=(*v,1)
    wn=N.new('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value=26; wn.inputs['Detail'].default_value=3; Lk.new(g.outputs['Position'],wn.inputs['Vector']); wa=N.new('ShaderNodeVectorMath'); wa.operation='MULTIPLY_ADD'; wa.inputs[1].default_value=(.016,.016,0); wa.inputs[2].default_value=(-.008,-.008,0); Lk.new(wn.outputs['Color'],wa.inputs[0]); wb=N.new('ShaderNodeVectorMath'); Lk.new(c.outputs[0],wb.inputs[0]); Lk.new(wa.outputs[0],wb.inputs[1])
    Lk.new(wb.outputs[0],t.inputs['Vector']); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=9; n.inputs['Detail'].default_value=5; Lk.new(g.outputs['Position'],n.inputs['Vector'])
    mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=.55; r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(.42,.4,.38,1); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.62; Lk.new(n.outputs['Fac'],r.inputs[0]); Lk.new(t.outputs['Color'],mx.inputs[6]); Lk.new(r.outputs[0],mx.inputs[7]); Lk.new(mx.outputs[2],b.inputs['Base Color'])
    ad=N.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=-1; Lk.new(t.outputs['Fac'],ad.inputs[0]); mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=.5; Lk.new(n.outputs['Fac'],mu.inputs[0]); Lk.new(mu.outputs[0],ad.inputs[2])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.75; bp.inputs['Distance'].default_value=.025; Lk.new(ad.outputs[0],bp.inputs['Height']); Lk.new(bp.outputs[0],b.inputs['Normal']); fine(m,95,.24,.55,.006,.3); return m
# ---------- примітиви ----------
def obj(name,me,m=None):
    o=bpy.data.objects.new(name,me); C.objects.link(o)
    if m: me.materials.append(m)
    return o
def mesh(name,v,f,m=None,smooth=False):
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.update()
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return obj(name,me,m)
def wbox(x0,x1,y0,y1,z0,z1,m,bev=.012):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); 
    for v in bm.verts: v.co=Vector(((x0+x1)/2+v.co.x*(x1-x0),(y0+y1)/2+v.co.y*(y1-y0),(z0+z1)/2+v.co.z*(z1-z0)))
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(bev,abs(x1-x0)*.4,abs(z1-z0)*.4,abs(y1-y0)*.4),segments=3,affect='EDGES',profile=.6)
    me=bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free(); o=obj('b',me,m); return o
def box(px,py,w,h,y,dep,m,bev=.012): return wbox(X(px,y),X(px+w,y),y,y+dep,Z(py+h,y),Z(py,y),m,bev)
def cyl(px,py,r,y,dep,m,seg=40):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r*K(y),radius2=r*K(y),depth=dep); bmesh.ops.bevel(bm,geom=[e for e in bm.edges if len(e.link_faces)==2 and min(len(f.verts) for f in e.link_faces)==4 and max(len(f.verts) for f in e.link_faces)>4],offset=min(.012,dep*.3),segments=2,affect='EDGES')
    me=bpy.data.meshes.new('c'); bm.to_mesh(me); bm.free(); o=obj('c',me,m); o.rotation_euler=(math.pi/2,0,0); o.location=(X(px,y),y+dep/2,Z(py,y)); return o
def tube(pts,r,m,smooth=True,res=8):
    cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=5; cu.use_fill_caps=True
    s=cu.splines.new('BEZIER' if smooth else 'POLY')
    P=s.bezier_points if smooth else s.points; P.add(len(pts)-1)
    for i,p in enumerate(pts):
        if smooth: P[i].co=p; P[i].handle_left_type=P[i].handle_right_type='AUTO'
        else: P[i].co=(*p,1)
    cu.materials.append(m); o=bpy.data.objects.new('t',cu); C.objects.link(o); return o
def bend(pts,rad=.12):  # ламана зі скругленими кутами
    q=[Vector(pts[0])]
    for a,b,c in zip(pts,pts[1:],pts[2:]):
        a,b,c=map(Vector,(a,b,c)); u=(a-b).normalized()*rad; w=(c-b).normalized()*rad
        for t in np.linspace(0,1,7): q.append((1-t)**2*(b+u)+2*t*(1-t)*b+t*t*(b+w))
    q.append(Vector(pts[-1])); return [tuple(p) for p in q]
def text(px,py,s,size,y,m,ext=.004):
    cu=bpy.data.curves.new('x','FONT'); cu.body=s; cu.size=size*1.38*K(y); cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=ext; cu.offset=.004; cu.materials.append(m); o=bpy.data.objects.new('x',cu); C.objects.link(o); o.rotation_euler=(math.pi/2,0,0); o.location=(X(px,y),y-.004,Z(py,y)); return o
def light(kind,loc,e,col=(1,1,1),size=.3,rot=(0,0,0),sy=None):
    l=bpy.data.lights.new('l',kind); l.energy=e; l.color=col
    if kind=='AREA': l.size=size; l.shape='RECTANGLE'; l.size_y=sy or size
    elif kind=='SUN': l.angle=size
    else: l.shadow_soft_size=size
    o=bpy.data.objects.new('l',l); C.objects.link(o); o.location=loc; o.rotation_euler=rot; return o
fb=lambda x,y,z=0,o=5: noise.fractal(Vector((x,y,z)),.9,2.1,o)
snowm=mat('snow',(.86,.9,.97),.55,noise_=(.72,.79,.92),bump=.35,bscale=14); snowm.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=0; fine(snowm,70,.05,.55,.007)
def snowcap(x0,x1,y0,y1,z,h,seed=0,nx=None,slope=0):
    nx=nx or max(8,int((x1-x0)*(44 if x1-x0<4 else 52))); ny=max(6,int((y1-y0)*34)); v=[]; f=[]
    for j in range(ny+1):
        for i in range(nx+1):
            u,w=i/nx,j/ny; x=x0+(x1-x0)*u; y=y0+(y1-y0)*w; e=min(1,min(u,1-u)*nx/6)**.5*min(1,min(w,1-w)*ny/3.4)**.5
            zz=z+h*e*(.85+.40*fb(x*1.2+seed,y*1.7,seed,2)+.06*fb(x*9+seed,y*9,seed,2)); ov=.02*fb(x*4,seed,3)
            v.append((x,y-(ov+.02 if j==0 else 0),zz-(.05*(.5+max(0,fb(x*3,seed,1))) if j==0 else 0)))
    for j in range(ny):
        for i in range(nx): a=j*(nx+1)+i; f.append((a,a+1,a+nx+2,a+nx+1))
    return mesh('snow',v,f,snowm,True)
conc=mat('conc',(.52,.51,.49),.88,noise_=(.36,.355,.345),bump=.45,bscale=7,grain=(80,.16,.5,.006,.35)); concd=mat('concd',(.42,.41,.4),.9,noise_=(.22,.22,.215),bump=.9,bscale=16)
steel=mat('steel',(.6,.62,.64),.38,.9,bump=.08,bscale=30); galv=mat('galv',(.55,.58,.6),.42,.85,noise_=(.42,.45,.47),bscale=18,grain=(60,.14,.05,.002)); dark=mat('dark',(.025,.028,.032),.42); rub=mat('rub',(.012,.012,.014),.5)
white=mat('white',(.84,.85,.85),.32,coat=.3,grain=(170,.03,.10,.002)); red=mat('red',(.55,.035,.025),.35); orange=mat('orange',(.9,.24,.02),.38); copper=mat('copper',(.78,.33,.14),.28,1,noise_=(.6,.22,.09),bscale=9)
blue=mat('blue',(.01,.1,.42),.4); green=mat('greenp',(.03,.35,.08),.45); lcd=mat('lcd',(.5,.85,.55),.3,emit=.7)
ledg=mat('ledg',(.08,1,.25),emit=9); black=mat('blk',(.02,.02,.02),.35)
# ---------- поверхня й далечінь ----------
LK=[(-8,48,31,8.5,1),(19,29,9.5,6,2)]
if VAR=='e': LK=[]
elif VAR=='d': LK=[(X(1330,41),41,8.5,3.6,1),(X(420,52),52,7,2.6,2)]
def hill(x,y):
    t=min(1,max(0,(y-58)/62)); t=t*t*(3-2*t)
    if t==0: return 0
    if VAR in 'de' and VAR: return t*1.2
    rg=1-abs(fb(x*.017+4,y*.02,9,5)); v=.5+.5*min(1,abs(x+6)/75)   # у центрі долина
    return t*v*(3.5+9.5*max(0,rg-.25)+3.2*(.5+fb(x*.06,y*.06,3,4)))
def g0(x,y):
    if VAR=='e': return ground_e(x,y)+(max(0,y-14)**.9)*.028*(.5+fb(x*.03+3,y*.02,1,3))+hill(x,y)+.75*fb(x*.05+2,y*.045,14,2)*min(1,max(0,(y-16)/14))
    return (front(x,y) if VAR and y<0 else 0)+GZ+.05*fb(x*.8,y*.8,4)*min(1,max(0,y+.3))+(max(0,y-9)**.9)*.028*(.5+fb(x*.03+3,y*.02,1,3))+hill(x,y)+(.75*fb(x*.05+2,y*.045,14,2)*min(1,max(0,(y-6)/12)) if VAR in 'de' and VAR else 0)
front=lambda x,y:0
if VAR:
    _s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'garden.py')).read(); _h,_g=_s.split('def bigtree',1); exec(_h); _g='def bigtree'+_g
LZ=[g0(c[0],c[1]-c[3])-.02 for c in LK]
def gz(x,y):
    z=g0(x,y)
    for (cx,cy,rx,ry,_),lz in zip(LK,LZ):
        d=math.hypot((x-cx)/rx,(y-cy)/ry); t=min(1,max(0,(d-.95)/.75)); t=t*t*(3-2*t); z=z*t+(lz-(.25 if d<.95 else .25*max(0,1-(d-.95)/.12)))*(1-t)
    return z
def meadow(name,cols,rows=0,thatch=None):
    """Лука або поле: великі плями, дрібна фактура, рядки посіву."""
    if name in MATS: return MATS[name]
    m=mat(name,cols[0],.95); m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.1; N=m.node_tree.nodes; Lk=m.node_tree.links; b=N['Principled BSDF']; g=N.new('ShaderNodeNewGeometry')
    def nz(sc,det=6,st=(1,1,1)):
        mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=st; Lk.new(g.outputs['Position'],mp.inputs[0]); t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=sc; t.inputs['Detail'].default_value=det; t.inputs['Roughness'].default_value=.65; Lk.new(mp.outputs[0],t.inputs['Vector']); return t.outputs['Fac']
    def mixc(f,a,c,lo=.38,hi=.62):
        q=N.new('ShaderNodeMapRange'); q.inputs['From Min'].default_value=lo; q.inputs['From Max'].default_value=hi; Lk.new(f,q.inputs['Value']); x=N.new('ShaderNodeMix'); x.data_type='RGBA'; Lk.new(q.outputs[0],x.inputs[0])
        for i,v in((6,a),(7,c)):
            if isinstance(v,tuple): x.inputs[i].default_value=(*v,1)
            else: Lk.new(v,x.inputs[i])
        return x.outputs[2]
    c=mixc(nz(.11),cols[0],cols[1]); c=mixc(nz(.9,8,(1,2.2,1)),c,cols[2],.5,.75); fine=nz(9,10,(1,.35,1))
    d=N.new('ShaderNodeMix'); d.data_type='RGBA'; d.blend_type='MULTIPLY'; d.inputs[0].default_value=1; q=N.new('ShaderNodeMapRange'); q.inputs['From Min'].default_value=.3; q.inputs['From Max'].default_value=.7; q.inputs['To Min'].default_value=.42; q.inputs['To Max'].default_value=1.4; Lk.new(fine,q.inputs['Value']); Lk.new(c,d.inputs[6]); Lk.new(q.outputs[0],d.inputs[7]); c=d.outputs[2]
    if rows:
        w=N.new('ShaderNodeTexWave'); w.bands_direction='X'; w.inputs['Scale'].default_value=rows; w.inputs['Distortion'].default_value=1.2; w.inputs['Detail Scale'].default_value=.4; Lk.new(g.outputs['Position'],w.inputs['Vector']); e=N.new('ShaderNodeMix'); e.data_type='RGBA'; e.blend_type='MULTIPLY'; e.inputs[0].default_value=.38; Lk.new(c,e.inputs[6]); Lk.new(w.outputs['Color'],e.inputs[7]); c=e.outputs[2]
    Lk.new(c,b.inputs['Base Color']); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.9; bp.inputs['Distance'].default_value=.12; Lk.new(fine,bp.inputs['Height']); Lk.new(bp.outputs[0],b.inputs['Normal']); return m
def ground():
    if WIN: m=mat('gsnow',(.84,.89,.97),.6,noise_=(.7,.78,.92),bump=.5,bscale=2.2)
    else: m=meadow('ggrass',{'spring':((.12,.23,.045),(.16,.28,.055),(.21,.26,.08)),'summer':((.115,.19,.042),(.16,.22,.055),(.22,.23,.085)),'autumn':((.2,.18,.058),(.15,.165,.05),(.28,.22,.095))}[season])
    if VAR and not WIN: m=meadow('glawn',{'spring':((.06,.17,.014),(.085,.24,.02),(.12,.26,.03)),'autumn':((.09,.14,.018),(.12,.17,.024),(.17,.17,.035))}.get(season,((.05,.15,.012),(.075,.21,.016),(.1,.23,.024))))
    v=[];f=[];ys=[-5.9,-5.2,-4.6,-4,-3.4,-2.8,-2.2,-1.6,-1.1,-.7,-.3,0,.15,.3,.5,.8,1.2,1.7,2.4,3.3,4.5,6,8,10,12,14,16,17,18,19,20,21,22,24,26,28,29,30,32,34,36,38,40,42,43,44]+[46+2*i for i in range(45)]+[140,155,170]; nx=300
    if VAR: ys=[-6.4+.1*i for i in range(63)]+[y for y in ys if y>-.15]
    if VAR=='e': ys=[-6.4+.1*i for i in range(180)]+[11.6+.25*i for i in range(40)]+[y for y in ys if y>21.7]
    for y in ys:
        for i in range(nx+1):
            x=(-13+26*i/nx)*(1+y/D*1.1); v.append((x,y,gz(x,y)+(.03*fb(x*1.3,y*1.3,8,3) if y<.3 else 0)))
    for j in range(len(ys)-1):
        for i in range(nx): a=j*(nx+1)+i; f.append((a,a+1,a+nx+2,a+nx+1))
    mesh('g',v,f,m,True)
ground()
PV=(X(-14),X(971),-1.42 if VAR else -3.3,-.2); PATH=[(1.65,8.9,-2.0,-1.45) if VAR else (1.65,8.9,-2.55,-1.5),(5.85,7.25,-1.5,.2)]
def paved(x,y,e=.0): return PV[0]-e<x<PV[1]+e and PV[2]-e<y<PV[3]+e or any(a-e<x<b+e and c-e<y<d+e for a,b,c,d in PATH)
def yard():
    pv=brick('pave',(.34,.31,.28),(.24,.225,.21),(.1,.095,.085),2.7,'XY'); pv.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.7
    wbox(PV[0],PV[1],PV[2],PV[3],GZ-.2,GZ+.035,pv,.01); cb=mat('curb',(.46,.455,.44),.85,noise_=(.32,.32,.31),bump=.4,bscale=14)
    n=int((PV[1]-PV[0])/.8)
    for i in range(n): a=PV[0]+i*(PV[1]-PV[0])/n; wbox(a+.006,a+(PV[1]-PV[0])/n-.006,PV[2]-.13,PV[2],GZ-.2,GZ+.075,cb,.018)
    for i in range(4):
        q_=(-.2-PV[2])/4
        for q in(PV[0]-.12,PV[1]): a=PV[2]+i*q_; wbox(q,q+.12,a+.006,a+q_-.006,GZ-.2,GZ+.075,cb,.018)
    fl=[mat('flag%d'%i,c,.8,noise_=tuple(k*.68 for k in c),bump=.5,bscale=9) for i,c in enumerate([(.4,.37,.33),(.33,.32,.31),(.43,.38,.31)])]
    for a,b,c,d in PATH:
        nx=max(1,round((b-a)/.62)); ny=max(1,round((d-c)/.54))
        for i in range(nx):
            for j in range(ny): x=a+(i+.5)*(b-a)/nx; y=c+(j+.5)*(d-c)/ny; w,h=(b-a)/nx*.46,(d-c)/ny*.45; o=wbox(-w,w,-h,h,-.1,0,random.choice(fl),.03); o.location=(x+random.uniform(-.02,.02),y,GZ+.045+random.uniform(0,.012)); o.rotation_euler=(0,0,random.uniform(-.035,.035))
if VAR!='e': yard()
# --- трава: кущики тонких зігнутих травинок
def grass_mat(name,root,mid,tip,dry):
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; Lk=m.node_tree.links; N.clear(); o=N.new('ShaderNodeOutputMaterial')
    at=N.new('ShaderNodeAttribute'); at.attribute_name='g'; sp=N.new('ShaderNodeSeparateColor'); Lk.new(at.outputs['Color'],sp.inputs[0]); oi=N.new('ShaderNodeObjectInfo')
    rp=N.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements; e[0].color=(*root,1); e[1].color=(*tip,1); x=e.new(.5); x.color=(*mid,1); Lk.new(sp.outputs[0],rp.inputs[0])
    g=N.new('ShaderNodeNewGeometry'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.55; n.inputs['Detail'].default_value=5; Lk.new(g.outputs['Position'],n.inputs['Vector'])
    # суха трава: окремі травинки + цілі плями
    ma=N.new('ShaderNodeMath'); ma.operation='MULTIPLY_ADD'; ma.inputs[1].default_value=1.5; ma.inputs[2].default_value=-1.62; Lk.new(n.outputs['Fac'],ma.inputs[0]); ad=N.new('ShaderNodeMath'); ad.operation='ADD'; Lk.new(ma.outputs[0],ad.inputs[0]); Lk.new(sp.outputs[1],ad.inputs[1]); mr=N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.12; mr.inputs['From Max'].default_value=.45; Lk.new(ad.outputs[0],mr.inputs['Value'])
    mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; Lk.new(mr.outputs[0],mx.inputs[0]); Lk.new(rp.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(*dry,1)
    hs=N.new('ShaderNodeHueSaturation'); h1=N.new('ShaderNodeMapRange'); h1.inputs['To Min'].default_value=.485; h1.inputs['To Max'].default_value=.512; Lk.new(oi.outputs['Random'],h1.inputs['Value']); Lk.new(h1.outputs[0],hs.inputs['Hue']); v1=N.new('ShaderNodeMapRange'); v1.inputs['To Min'].default_value=.62; v1.inputs['To Max'].default_value=1.3; Lk.new(sp.outputs[2],v1.inputs['Value']); Lk.new(v1.outputs[0],hs.inputs['Value']); Lk.new(mx.outputs[2],hs.inputs['Color'])
    pb=N.new('ShaderNodeBsdfPrincipled'); pb.inputs['Roughness'].default_value=.48; pb.inputs['Specular IOR Level'].default_value=.28; tr=N.new('ShaderNodeBsdfTranslucent'); ms=N.new('ShaderNodeMixShader'); ms.inputs[0].default_value=.36
    Lk.new(hs.outputs[0],pb.inputs['Base Color']); Lk.new(hs.outputs[0],tr.inputs['Color']); Lk.new(pb.outputs[0],ms.inputs[1]); Lk.new(tr.outputs[0],ms.inputs[2]); Lk.new(ms.outputs[0],o.inputs[0]); return m
def tuft(seed,n,rad,h,w,m,seeds=0):
    rd=np.random.RandomState(seed); V=[];F=[];Cc=[]; SG=5
    for i in range(n):
        q=rad*rd.rand()**.6; a=rd.rand()*6.283; bx,by=q*math.cos(a),q*math.sin(a); d=a+rd.normal(0,.9); hh=h*(.35+.75*rd.rand()**.8); bend=hh*(.15+.75*rd.rand()**1.6); ww=w*(.6+.8*rd.rand()); px_,py_=-math.sin(d),math.cos(d); k=len(V); r1,r2=rd.rand(),rd.rand(); st=i<seeds
        if st: hh=h*1.3; bend=hh*.2; ww=w*.55
        for j in range(SG):
            t=j/(SG-1); x=bx+math.cos(d)*bend*t**2.1; y=by+math.sin(d)*bend*t**2.1; z=hh*(t-.28*(bend/hh)*t**2.4); wd=ww*(1-t**1.8)*(.75+.5*t)+.0002
            if st and t>.7: wd=ww*2.6
            V+=[(x-px_*wd,y-py_*wd,z),(x+px_*wd,y+py_*wd,z)]; Cc+=[(t,1. if st else r1,r2,1)]*2
        F+=[(k+2*j,k+2*j+1,k+2*j+3,k+2*j+2) for j in range(SG-1)]
    me=bpy.data.meshes.new('tf'); me.from_pydata(V,[],F); ca=me.color_attributes.new('g','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.array(Cc,dtype=np.float32).ravel()); me.polygons.foreach_set('use_smooth',[True]*len(F)); me.materials.append(m); me.update(); return me
def lawn_ok(x,y,e=.02):
    if VAR=='e': return lawn_e(x,y)
    return not(VAR and (y<-1.4 and pond_d(x,y)<1.03 or any(((x-b[0])/b[2])**2+((y-b[1])/b[3])**2<1 for b in globals().get('BEDS',()))) or -8.3<x<1.9 and -.4<y<3.2 or paved(x,y,e) or 4.4<x<8.4 and .2<y<3.3)
TG=bpy.data.collections.new('grass'); C.children.link(TG)
def sow(ts,n,y0,y1,sc,pw=1.,ok=lawn_ok,wide=0):
    if os.environ.get('EQ')=='1': return
    for i in range(n):
        y=y0+(y1-y0)*random.random()**pw; x=random.uniform(-10.9,10.9)*(1+max(0,y)/D if wide else 1)
        if not ok(x,y): continue
        o=bpy.data.objects.new('g',random.choice(ts)); TG.objects.link(o); k=sc*random.uniform(.72,1.25)*(.8+.5*max(0,.5+fb(x*.9,y*.9,3,3))); o.location=(x,y,(gz(x,y) if y>.3 or VAR else GZ+.03*fb(x*1.3,y*1.3,8,3)+.05*fb(x*.8,y*.8,4)*min(1,max(0,y+.3)))-.012); o.scale=(k,k,k*random.uniform(.8,1.15)); o.rotation_euler=(random.gauss(0,.07),random.gauss(0,.07),random.random()*6.283)
GC={'spring':((.05,.105,.018),(.15,.31,.045),(.3,.48,.11),(.36,.38,.14)),'summer':((.045,.085,.018),(.135,.25,.042),(.27,.4,.1),(.38,.35,.15)),'autumn':((.07,.07,.022),(.19,.2,.05),(.34,.31,.1),(.45,.33,.14)),'winter':((.12,.085,.045),(.26,.19,.1),(.38,.29,.17),(.42,.32,.18))}[season]
if VAR and SPR: GC=((.035,.095,.008),(.1,.3,.02),(.24,.5,.055),(.34,.44,.1))
elif VAR and AUT: GC=((.05,.08,.012),(.13,.22,.026),(.28,.34,.06),(.42,.34,.12))
elif VAR and not WIN: GC=((.03,.085,.007),(.085,.27,.016),(.2,.45,.045),(.3,.4,.09)) if VAR!='c' else ((.035,.08,.012),(.1,.24,.028),(.25,.42,.075),(.4,.38,.15))
gm_=grass_mat('grassm',*GC)
if WIN:
    TF=[tuft(s,26,.05,.24,.0032,gm_,3) for s in range(5)]; sow(TF,520,-5.6,4,1.,1.)
else:
    TF=[tuft(s,170,.16,.082,.0036,gm_) if VAR else tuft(s,50,.075,.082,.0036,gm_) for s in range(12)]
    sow(TF,33000 if VAR else 62000,-5.75,2.2,{'a':.9,'d':.62,'b':.72,'c':1.25}.get('d' if VAR=='e' else VAR,1.),1.15); sow(TF,10000 if VAR else 30000,1.2,9.5,.95 if VAR in 'de' and VAR else 1.75,1.1,lambda x,y: VAR!='e' and lawn_ok(x,y) and (abs(x)>7.6 or y>3.2),1); sow([tuft(s+40,26,.08,.15,.0034,gm_,2) for s in range(5)],{'a':160,'d':0,'b':0,'c':2600}.get('d' if VAR=='e' else VAR,260),-5.6,4,.85,1.,lambda x,y: lawn_ok(x,y,.3))
    if VAR=='e': sow(TF,34000,2.2,13,.8,1.1,lawn_ok,1)
    FT=[tuft(s+80,60,.2,.15,.008,gm_,1) for s in range(6)]; sow(FT,16000 if VAR else 26000,8.5,41,.55 if VAR in 'de' and VAR else 1.15,1.3,lambda x,y: (VAR!='e' or lawn_e(x,y)) and all(math.hypot((x-c[0])/c[2],(y-c[1])/c[3])>1.06 for c in LK),1)
if not WIN:
    cy=mat('flc',(.75,.42,.02),.7); PCOL={'spring':[(.9,.88,.84),(.88,.6,.02),(.5,.42,.75)],'summer':[(.9,.89,.86),(.85,.55,.02),(.32,.2,.6)],'autumn':[(.8,.76,.7),(.75,.45,.03),(.45,.3,.5)]}[season]
    def flower(pc,np_,rp_):
        V=[];F=[];mi=[]
        for i in range(np_):
            a=i/np_*6.283; c_,s_=math.cos(a),math.sin(a); k=len(V); w=rp_*2.1/np_
            for t,u,z in((.18,0,.0),(.65,w,.003),(1,w*.45,-.001),(1,-w*.45,-.001),(.65,-w,.003)): V.append((c_*rp_*t-s_*u,s_*rp_*t+c_*u,z))
            F.append((k,k+1,k+2,k+3,k+4)); mi.append(0)
        k=len(V); V+=[(rp_*.27*math.cos(i),rp_*.27*math.sin(i),.004) for i in np.linspace(0,6.283,9)[:-1]]+[(0,0,.009)]
        for i in range(8): F.append((k+i,k+(i+1)%8,k+8)); mi.append(1)
        k=len(V); V+=[(-.0014,0,-.1),(.0014,0,-.1),(.0014,0,0),(-.0014,0,0)]; F.append((k,k+1,k+2,k+3)); mi.append(2)
        me=bpy.data.meshes.new('fw'); me.from_pydata(V,[],F); me.materials.append(pc); me.materials.append(cy); me.materials.append(mat('stem',(.06,.12,.02),.7)); me.polygons.foreach_set('material_index',mi); me.update(); return me
    FW=[flower(mat('fp%d'%i,c,.6),n_,r_) for i,(c,n_,r_) in enumerate(zip(PCOL,(13,16,6),(.021,.018,.015)))]
    for cl in range({'a':10,'d':0,'b':0,'c':70}.get('d' if VAR=='e' else VAR,46 if SPR else 26)):
        cx,cy_=random.uniform(-10,10),random.uniform(-5.4,2.6); kf=random.choice(FW)
        for i in range(random.randint(2,9)):
            x,y=cx+random.gauss(0,.28),cy_+random.gauss(0,.2)
            if not lawn_ok(x,y,.06): continue
            o=bpy.data.objects.new('f',kf); C.objects.link(o); o.location=(x,y,(gz(x,y) if VAR else GZ)+random.uniform(.085,.12)); o.rotation_euler=(random.gauss(.35,.25),random.gauss(0,.25),random.random()*6); k=random.uniform(.8,1.2); o.scale=(k,k,k)
if WIN and VAR!='e':  # замети вздовж розчищеного двору
    snowcap(PV[0]-.5,PV[1]+.4,PV[2]-.75,PV[2]+.12,GZ,.24,3); snowcap(7.6,10.4,-1.6,-.6,GZ,.22,9); snowcap(2.6,10.4,-3.2,-2.5,GZ,.22,5); snowcap(-10.4,PV[0]+.05,-3.4,.6,GZ,.2,6)
bark=mat('bark',(.16,.11,.075),.95,noise_=(.06,.04,.03),bump=1,bscale=12)
def tree(h,spread,levels,leaf,seed,colm):
    rd=random.Random(seed); V=[];F=[];tips=[]
    def seg(p,q,r0,r1):
        d=(q-p).normalized(); u=d.orthogonal().normalized(); w=d.cross(u); k=len(V); n=6
        for c,r in((p,r0),(q,r1)):
            for i in range(n): a=i/n*6.283; V.append(tuple(c+u*math.cos(a)*r+w*math.sin(a)*r))
        for i in range(n): F.append((k+i,k+(i+1)%n,k+n+(i+1)%n,k+n+i))
    def grow(p,d,l,r,lv):
        for s in range(4):
            d=(d+Vector((rd.gauss(0,.1),rd.gauss(0,.1),rd.gauss(.03,.05)))).normalized(); q=p+d*l/4; seg(p,q,r,r*.86); p=q; r*=.86
            if lv<levels and (s>0 or lv>0):
                for _ in range(rd.choice([1,2,2]) if lv else 3):
                    a=rd.random()*6.283; o=d.orthogonal().normalized(); o.rotate(Matrix.Rotation(a,3,d)); grow(p,(d*(1-spread)+o*spread+Vector((0,0,.12))).normalized(),l*rd.uniform(.5,.68),r*.62,lv+1)
            if lv>=levels-1: tips.append(p)
    grow(Vector((0,0,0)),Vector((0,0,1)),h,h*.035,0)
    me=bpy.data.meshes.new('tr'); me.from_pydata(V,[],F); me.materials.append(bark); fs=len(F)
    if leaf:
        LV,LF=[],[]
        for t in tips:
            for _ in range(leaf):
                c=t+Vector((rd.gauss(0,1),rd.gauss(0,1),rd.gauss(0,1)))*h*.06; a=Vector((rd.gauss(0,1),rd.gauss(0,1),rd.gauss(0,1))).normalized(); b=a.orthogonal().normalized(); z=h*.016*rd.uniform(.7,1.4); k=len(V)+len(LV); LV+=[tuple(c-a*z),tuple(c+b*z*.6),tuple(c+a*z),tuple(c-b*z*.6)]; LF.append((k,k+1,k+2,k+3))
        me=bpy.data.meshes.new('tr'); me.from_pydata(V+LV,[],F+LF); me.materials.append(bark); [me.materials.append(c) for c in colm]
        me.polygons.foreach_set('material_index',[0]*fs+[1+rd.randrange(len(colm)) for _ in LF])
    elif WIN:
        LV,LF=[],[]
        for t in tips:
            if rd.random()<.55: z=h*.008; k=len(V)+len(LV); LV+=[tuple(t+Vector((-z*3,0,z))),tuple(t+Vector((0,-z,z*1.4))),tuple(t+Vector((z*3,0,z))),tuple(t+Vector((0,z,z)))]; LF.append((k,k+1,k+2,k+3))
        me=bpy.data.meshes.new('tr'); me.from_pydata(V+LV,[],F+LF); me.materials.append(bark); me.materials.append(snowm); me.polygons.foreach_set('material_index',[0]*fs+[1]*len(LF))
    me.update(); return me
lm=[]
for i,c in enumerate({'autumn':[(.55,.2,.02),(.62,.33,.03),(.4,.09,.02)],'spring':[(.16,.33,.04),(.24,.42,.07),(.3,.45,.1)]}.get(season,[(.08,.19,.025),(.13,.27,.04),(.2,.33,.06)])):
    m=mat('lf%d'%i,c,.55); m.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=.0; lm.append(m)
blos=[mat('bl%d'%i,c,.6) for i,c in enumerate([(.9,.82,.82),(.88,.6,.66),(.95,.92,.9)])]; oth=[mat('ot%d'%i,c,.6) for i,c in enumerate([(.2,.22,.04),(.35,.26,.04),(.5,.36,.05)])]
TR=[tree(1.5,.62,3,0 if WIN else 5,s,lm) for s in(1,2,3)]+[tree(1.9,.3,3,0 if WIN else 5,s,lm) for s in(5,6)]
if SPR: TR[1]=tree(1.4,.62,3,5,2,blos)
if AUT: TR[2]=tree(1.5,.62,3,4,3,oth)
def put(me,x,y,s,z=None):
    o=bpy.data.objects.new('t',me); C.objects.link(o); o.location=(x,y,GZ-.05+(z or 0)); o.scale=(s,s,s*random.uniform(.9,1.15)); o.rotation_euler=(0,0,random.random()*6.28)
def patch(pts,m,lift=.03,n=26):  # смуга поля, що лежить на рельєфі
    (x0,x1,y0,y1)=pts; v=[];f=[]
    for j in range(n+1):
        for i in range(n+1): y=y0+(y1-y0)*j/n; x=(x0+(x1-x0)*i/n)*(D+y)/100; v.append((x,y,gz(x,y)+lift))
    for j in range(n):
        for i in range(n): q=j*(n+1)+i; f.append((q,q+1,q+n+2,q+n+1))
    return mesh('pt',v,f,m,True)
def fm_(name,a,b): return meadow(name,(a,b,tuple(.5*(p+q)*1.12 for p,q in zip(a,b))),.55)
# озеро праворуч і ліворуч
wm=mat('water',(.5,.6,.68) if WIN else (.012,.035,.045),.22 if WIN else .05,noise_=(.7,.78,.85) if WIN else None,bump=.12 if not WIN else .2,bscale=3 if not WIN else 1.5)
if not WIN: wm.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.9
reed=mat('reed',(.35,.27,.1) if (AUT or WIN) else (.14,.24,.05),.8)
def lake(cx,cy,rx,ry,seed):
    v=[(cx,cy,0)];n=90;f=[]
    for i in range(n): a=i/n*6.283; k=1.02+.1*fb(math.cos(a)*1.3+seed,math.sin(a)*1.3,seed,3); v.append((cx+rx*k*math.cos(a),cy+ry*k*math.sin(a),0))
    z=LZ[[c[4] for c in LK].index(seed)]; v=[(p[0],p[1],z) for p in v]; f=[(0,1+i,1+(i+1)%n) for i in range(n)]; mesh('lk',v,f,wm)
    V=[];F=[]
    for i in range(2600):
        a=random.random()*6.283; q=1+int(a/6.283*n)%n; k=random.uniform(.97,1.07); x=cx+(v[q][0]-cx)*k+random.gauss(0,.12); y=cy+(v[q][1]-cy)*k; h=random.uniform(.12,.38); w=.014; j=len(V); lx=random.gauss(0,.07); V+=[(x-w,y,z-.1),(x+w,y,z-.1),(x+lx,y,z+h)]; F.append((j,j+1,j+2))
    mesh('rd',V,F,reed)
[lake(*c) for c in LK]
for px,y,s,k in[(1650,4.4,1.0,1),(1775,5.2,1.25,3),(-75,5,1.15,1),(-165,3.6,1.0,3)]: X_=X(px,y); VAR or put(TR[k],X_,y,s,gz(X_,y)-GZ)
def conifer(h,seed,W=30,fine=1):
    """Смерека: яруси гілок, що звисають, кожна з дрібних лапок."""
    rd=random.Random(seed); V=[];F=[];mi=[]
    for i in range(7): a=i/7*6.283; V.append((h*.017*math.cos(a),h*.017*math.sin(a),-h*.05))
    V.append((0,0,h*.97)); F+=[(i,(i+1)%7,7) for i in range(7)]; mi+=[0]*7
    for w in range(W):
        t=w/(W-1); z=h*(.1+.88*t); R=h*.2*(1-t)**.85*rd.uniform(.85,1.12)+h*.008; nb=max(5,int(12*(1-t)+4))
        for b in range(nb):
            a=b/nb*6.283+rd.uniform(-.25,.25)+w*.7; L_=R*rd.uniform(.75,1.15); c_,s_=math.cos(a),math.sin(a); n=max(3,int((11*(1-t)+3)*(1.5 if fine>1 else 1)))
            for j in range(n):
                u=(j+.6)/n; cx,cz=L_*u,z-L_*(.28*u+.3*u*u)
                for sd in(-1,1):
                    l=L_*.34*(1.08-u*.75)*rd.uniform(.8,1.2); ox=cx+l*.62; oy=sd*l*.75; k=len(V); d=h*.011/fine**.8
                    V+=[(cx*c_,cx*s_,cz+d),((cx+d*1.7)*c_,(cx+d*1.7)*s_,cz-d),(ox*c_-oy*s_,ox*s_+oy*c_,cz-l*.4+rd.uniform(-d,d))]; F.append((k,k+1,k+2)); mi.append(rd.choice([1,1,2,3] if not WIN else ([4,4,1,2] if j%2 else [1,1,2,3])))
    me=bpy.data.meshes.new('cn'); me.from_pydata(V,[],F); [me.materials.append(m) for m in(bark,mat('cf0',(.014,.045,.02),.75),mat('cf1',(.024,.07,.028),.75),mat('cf2',(.042,.1,.038),.75))+((snowm,) if WIN else ())]; me.polygons.foreach_set('material_index',mi); me.update(); return me
def btree(h,seed,cols):
    """Листяне дерево: крона з кількох хмар листя довкола гілок."""
    rd=random.Random(seed); V=[];F=[];mi=[]
    def limb(p,q,r0,r1):
        d=(q-p).normalized(); u=d.orthogonal().normalized(); w=d.cross(u); k=len(V)
        for c,rr in((p,r0),(q,r1)):
            for i in range(6): a=i/6*6.283; V.append(tuple(c+u*math.cos(a)*rr+w*math.sin(a)*rr))
        for i in range(6): F.append((k+i,k+(i+1)%6,k+6+(i+1)%6,k+6+i)); mi.append(0)
    top=Vector((rd.gauss(0,.03)*h,rd.gauss(0,.03)*h,h*.45)); limb(Vector((0,0,-h*.05)),top,h*.028,h*.018); bl=[(Vector((0,0,h*.72)),h*.24)]
    for i in range(9): a=i*2.4+rd.random(); z=rd.uniform(.4,.8); q=h*.24*math.sqrt(max(.1,1-((z-.58)/.34)**2))*rd.uniform(.75,1.15); c=Vector((q*math.cos(a),q*math.sin(a),h*z)); bl.append((c,h*rd.uniform(.12,.185))); limb(top*.9,c,h*.012,h*.005)
    for c,rr in bl:
        for i in range(int(620*(rr/h/.16)**2)):
            a=Vector((rd.gauss(0,1),rd.gauss(0,1),rd.gauss(0,1))).normalized(); q=c+Vector((a.x,a.y,a.z*.82))*rr*(1-.42*rd.random()**2.2); n=(a+Vector((rd.gauss(0,.5),rd.gauss(0,.5),rd.gauss(.2,.5)))).normalized(); t=n.orthogonal().normalized(); t.rotate(Matrix.Rotation(rd.random()*6.28,3,n)); w=n.cross(t); z=h*.0135*rd.uniform(.7,1.4); k=len(V); V+=[tuple(q-t*z*1.4),tuple(q+w*z*.8),tuple(q+t*z*1.4),tuple(q-w*z*.8)]; F.append((k,k+1,k+2,k+3)); mi.append(1+rd.randrange(len(cols)))
    me=bpy.data.meshes.new('bt'); me.from_pydata(V,[],F); [me.materials.append(m) for m in[bark]+cols]; me.polygons.foreach_set('material_index',mi); me.update(); return me
def leafs(tag,cs):
    o=[]
    for i,c in enumerate(cs):
        m=mat(tag+str(i),c,.6); N=m.node_tree.nodes; Lk=m.node_tree.links; b=N['Principled BSDF']; b.inputs['Specular IOR Level'].default_value=.25; tr=N.new('ShaderNodeBsdfTranslucent'); oi=N.new('ShaderNodeObjectInfo'); hs=N.new('ShaderNodeHueSaturation'); hs.inputs['Color'].default_value=(*c,1); q=N.new('ShaderNodeMapRange'); q.inputs['To Min'].default_value=.6; q.inputs['To Max'].default_value=1.25; Lk.new(oi.outputs['Random'],q.inputs['Value']); Lk.new(q.outputs[0],hs.inputs['Value'])
        Lk.new(hs.outputs[0],b.inputs['Base Color']); Lk.new(hs.outputs[0],tr.inputs['Color']); ms=N.new('ShaderNodeMixShader'); ms.inputs[0].default_value=.3; ou=N['Material Output']; Lk.new(b.outputs[0],ms.inputs[1]); Lk.new(tr.outputs[0],ms.inputs[2]); Lk.new(ms.outputs[0],ou.inputs[0]); o.append(m)
    return o
if not WIN:
    pal={'spring':[[(.1,.2,.03),(.15,.27,.045),(.21,.34,.07)],[(.075,.16,.03),(.12,.23,.045),(.17,.28,.06)],[(.6,.52,.5),(.55,.38,.42),(.66,.6,.56)]],
     'summer':[[(.04,.092,.018),(.065,.135,.026),(.1,.18,.038)],[(.055,.11,.024),(.085,.155,.034),(.13,.2,.05)],[(.032,.08,.022),(.05,.11,.03),(.075,.145,.036)]],
     'autumn':[[(.42,.13,.018),(.5,.2,.025),(.36,.075,.015)],[(.48,.3,.03),(.55,.38,.05),(.4,.22,.025)],[(.1,.12,.025),(.17,.16,.035),(.26,.2,.04)]]}[season]
    BT=[btree(3,s,leafs('bl%d_'%(s%3),pal[s%3])) for s in range(6)]
else: BT=TR
CF=[conifer(3.3,s) for s in range(4)]
nf=0
for i in range(0 if VAR in 'de' and VAR else 9000 if VAR else 26000):   # густий мішаний ліс на схилах; галявини й узлісся за шумом
    y=57.5+(152-57.5)*random.random()**1.25; x=random.uniform(-1,1)*(D+y)*.76
    if fb(x*.05,y*.05,21,3)>.33+.2*(y<66): continue
    k=fb(x*.035+7,y*.04,5,3); cf=random.random()<(.95 if WIN else .38+.9*k+.004*(y-60)); nf+=1
    if not cf and WIN and random.random()<.55: cf=True
    sc=random.uniform(.72,1.25)*(.8 if WIN and not cf else 1); o=bpy.data.objects.new('w',random.choice(CF if cf else BT[:2]+BT[3:5]+([BT[2]] if SPR and random.random()<.25 else [BT[-1]] if not SPR else []))); C.objects.link(o); o.location=(x,y,gz(x,y)-.08); o.scale=(sc,sc,sc*random.uniform(.88,1.2)); o.rotation_euler=(0,0,random.random()*6.28)
print('forest',nf)
for px,y,sc,q in((1010,33,1.0,0),(1235,24,1.05,1),(55,31,1.15,1),(-40,22,1.1,0),(1590,22,1.0,4),(1690,15,1.05,3),(1500,39,1.0,1),(560,38,.8,3)): x=X(px,y); VAR or put(BT[q%len(BT)],x,y,sc,gz(x,y)-GZ)
for px,y,sc in((1725,17,1.15),(1640,25,1.1),(-130,13,1.05),(-20,27,1.2),(100,36,1.0),(1180,37,.95),(1420,40,1.05)): x=X(px,y); VAR or put(CF[1],x,y,sc,gz(x,y)-GZ)
if VAR: exec(_g)
def bush(rad,seed,cols,fl=None):
    rd=random.Random(seed); V=[];F=[];mi=[]
    for i in range(3800):
        a=Vector((rd.gauss(0,1),rd.gauss(0,1),rd.gauss(0,1))).normalized(); rr=rad*(.78+.2*fb(a.x*2.4+seed,a.y*2.4,a.z*2.4,3)+rd.random()*.14); c=Vector((a.x*rr*1.15,a.y*rr,max(.01,a.z*rr*.8+rad*.55))); u=(a+Vector((rd.gauss(0,.6),rd.gauss(0,.6),rd.gauss(0,.6)))).normalized(); t=u.orthogonal().normalized(); w=u.cross(t); z=rad*.055*rd.uniform(.7,1.3); k=len(V); V+=[tuple(c-t*z*1.5),tuple(c+w*z*.7),tuple(c+t*z*1.5),tuple(c-w*z*.7)]; F.append((k,k+1,k+2,k+3)); mi.append(len(cols) if fl and rd.random()<.17 else rd.randrange(len(cols)))
    me=bpy.data.meshes.new('bu'); me.from_pydata(V,[],F); [me.materials.append(m) for m in cols+([fl] if fl else [])]; me.polygons.foreach_set('material_index',mi); me.update(); return me
gb=[mat('bu%d'%i,c,.6) for i,c in enumerate([(.03,.1,.025),(.05,.15,.03),(.08,.2,.045)])]
if WIN: BU=[bush(.42,s,gb[:2]+[snowm,snowm]) for s in(1,2)]
else: BU=[bush(.42,1,gb,mat('bf0',{'spring':(.9,.75,.1),'summer':(.8,.1,.25),'autumn':(.75,.12,.02)}[season],.5)),bush(.42,2,lm if AUT else gb,mat('bf1',{'spring':(.85,.5,.7),'summer':(.75,.72,.9),'autumn':(.8,.4,.03)}[season],.5))]
for x,y,s,k in() if VAR else ((8.25,-.35,.95,1),(9.0,-.5,1.1,0),(-9.0,-.6,1.15,0),(-9.7,-1.3,.95,1),(-9.2,-3.9,1.1,1),(-8.2,-4.3,.8,0),(8.9,-3.7,1.2,1),(9.8,-3.2,.9,0)): o=bpy.data.objects.new('b',BU[k]); C.objects.link(o); o.location=(x,y,GZ-.03); o.scale=(s,s,s); o.rotation_euler=(0,0,x*3)
gm=mat('gardl',(1,.72,.4),emit=16) if DARK else mat('gardl',(.8,.8,.76),.3)
for x,y in LAMPS_E if VAR=='e' else ((2.0,-1.35),(5.2,-1.35),(7.9,-1.35),(-8.45,-1.6),(-5.0,-1.6),(-1.6,-1.6)) if VAR else ((2.95,-2.75),(5.2,-2.75),(7.9,-2.75),(-8.45,-3.6),(-5.0,-3.6),(-1.6,-3.6),(1.6,-3.6)):
    GZ_=GZ; GZ=gz(x,y) if VAR=='e' else GZ
    tube([(x,y,GZ-.05),(x,y,GZ+.42)],.022,black,False); wbox(x-.05,x+.05,y-.05,y+.05,GZ+.42,GZ+.54,gm,.01); wbox(x-.075,x+.075,y-.075,y+.075,GZ+.54,GZ+.57,black,.008)
    if DARK: light('POINT',(x,y-.1,GZ+.5),5,(1,.68,.36),.06)
    GZ=GZ_
if AUT:
    V=[];F=[]
    for i in range(2600):
        x,y=random.uniform(-10.3,10.3),random.uniform(-5.4,9 if VAR=='e' else -.3); a=random.random()*6.28; z=random.uniform(.03,.055); k=len(V); h=(gz(x,y)+.075 if VAR=='e' else GZ+(.05 if paved(x,y) else .1))+random.uniform(0,.03); c,q=math.cos(a)*z,math.sin(a)*z
        if VAR=='e' and not lawn_e(x,y): continue
        V+=[(x-c,y-q,h),(x+q*.6,y-c*.6,h+random.uniform(0,.03)),(x+c,y+q,h),(x-q*.6,y+c*.6,h)]; F.append((k,k+1,k+2,k+3))
    o=mesh('lvs',V,F); [o.data.materials.append(m) for m in lm]; o.data.polygons.foreach_set('material_index',[random.randrange(3) for _ in F])
# вітряки на гребенях
tw=mat('turb',(.78,.8,.82),.45); rl=mat('rl',(1,.03,.02),emit=30)
def cone(p,q,r0,r1,m_,seg=16):
    d=Vector(q)-Vector(p); bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r0,radius2=r1,depth=d.length); me=bpy.data.meshes.new('cn2'); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth',[len(f.vertices)==4 for f in me.polygons]); o=obj('cn2',me,m_); o.location=(Vector(p)+Vector(q))/2; o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); return o
rw=random.Random(5)
for px,py,y in (((520,184,166),(622,172,156),(700,192,176),(1190,206,166),(1500,172,150)) if VAR=='e' else ((905,176,156),(1000,190,176),(1285,186,166),(1560,172,150))) if VAR in 'de' and VAR else ((112,150,146),(322,140,138),(508,158,152),(905,166,156),(1602,152,144),(1742,140,136)):
    x=X(px,y); zh=Z(py,y); base=gz(x,y)-1; cone((x,y,base),(x,y,zh),.3,.15,tw); wbox(x-.2,x+.2,y-.75,y+.55,zh-.17,zh+.23,tw,.06); cone((x,y-.7,zh),(x,y-1.15,zh),.24,.05,tw); a0=rw.random()*2.09
    for k in range(3):
        a=a0+k*2.094; c,s_=math.cos(a),math.sin(a); V=[];F=[];n=9; R=4.7
        for j in range(n+1):
            t=j/n; w=.05+.3*math.exp(-((t-.2)/.17)**2)+.17*(1-t); r_=.15+R*t; V+=[(x+c*r_+s_*w*.35,y-.95-.12*t,zh+s_*r_-c*w*.35),(x+c*r_-s_*w*.65,y-.88-.12*t,zh+s_*r_+c*w*.65)]
        for j in range(n): F.append((2*j,2*j+1,2*j+3,2*j+2))
        mesh('bld',V,F,tw,True)
    if DARK: wbox(x-.09,x+.09,y-.2,y,zh+.24,zh+.42,rl,0)
# далекі хребти
fc={'winter':(.62,.68,.76),'autumn':(.16,.12,.05),'spring':(.07,.13,.05)}.get(season,(.045,.09,.04))
for y0,h0,hh,sd,sc in () if VAR in 'de' and VAR else ((215,9,15,2,.011),(330,14,27,6,.0075)):
    nx,ny=260,26; v=[];f=[]
    for j in range(ny+1):
        for i in range(nx+1):
            x=(-1+2*i/nx)*y0*.95; u=j/ny; rg=(1-abs(fb(x*sc+sd,sd*3.1,0,6)))**1.6; z=h0+hh*rg; w=fb(x*.05,u*3,sd,5)
            v.append((x+w*2,y0+u*40-20+w*5,-3+(z+3)*(u**.8)+(1.3*w if 0<j<ny else 0)))
    for j in range(ny):
        for i in range(nx): q=j*(nx+1)+i; f.append((q,q+1,q+nx+2,q+nx+1))
    mesh('rg',v,f,mat('ridge%d'%y0,fc,.95,noise_=tuple(c*.45 for c in fc),bump=1,bscale=.55),True)
_before=set(bpy.data.objects); GR={}; _seen=set(_before)
def grp(n):
    global _seen
    now=set(bpy.data.objects); GR.setdefault(n,[]).extend(o for o in now-_seen if o.parent is None); _seen=now
# ---------- технічне приміщення ----------
RD=1.1; x0,x1=X(0),X(975); xi0,xi1=X(16),X(959); zt=Z(ROOF:=400); zc=Z(418); zf=Z(648)
bw=brick('wallb',(.62,.6,.56),(.52,.5,.47),(.4,.39,.37),3.1); bwy=brick('wallby',(.62,.6,.56),(.52,.5,.47),(.4,.39,.37),3.1,'YZ'); bcut=brick('cut',(.42,.13,.065),(.33,.095,.05),(.45,.42,.38),4.4)
wbox(x0,x1,RD,RD+.3,zf,zc,bw,0); wbox(x0,xi0,.03,RD,zf,zc,bwy,0); wbox(xi1,x1,.03,RD,zf,zc,bwy,0); wbox(x0,xi0,0,.04,zf,zc,bcut,0); wbox(xi1,x1,0,.04,zf,zc,bcut,0)
wbox(x0-.1,x1+.1,-.05,RD+.5,zc,zt+.02,conc,.015); wbox(x0-.12,x1+.12,-.08,RD+.55,zt+.0,zt+.06,mat('memb',(.05,.055,.06),.8,bump=.3,bscale=25,grain=(120,.45,.5,.006)),.01)
wbox(x0-.06,x1+.06,-.2,RD+.4,GZ-.1,zf,mat('plinth',(.3,.3,.3),.85,noise_=(.2,.2,.205),bump=.6,bscale=18,grain=(75,.24,.6,.008,.4)),.015); wbox(x0-.1,x1+.1,-.26,.02,zf-.05,zf+.005,conc,.012)
tl=mat('tile',(.3,.31,.32),.22,noise_=(.22,.225,.23),bscale=5); wbox(xi0,xi1,-.0,RD,zf,zf+.025,tl,0); gr_=mat('grout',(.13,.135,.14),.9); [wbox(xi0+i*.3-.003,xi0+i*.3+.003,0,RD,zf+.02,zf+.0262,gr_,0) for i in range(1,int((xi1-xi0)/.3)+1)]; [wbox(xi0,xi1,k-.003,k+.003,zf+.02,zf+.0262,gr_,0) for k in(.3,.6,.9)]
# лоток, труби, світильники
for k in(.72,.95): wbox(xi0,xi1,k,k+.025,zc-.17,zc-.12,galv,.004)
for i in range(60): xx=xi0+.1+i*(xi1-xi0-.2)/59; wbox(xx-.012,xx+.012,.72,.97,zc-.165,zc-.15,galv,0)
for k,cc in enumerate((rub,mat('cb1',(.5,.09,.02),.5),mat('cb2',(.42,.44,.45),.5),rub)): tube([(xi0+.05+i*(xi1-xi0-.1)/14,.76+k*.05+.01*math.sin(i*2+k),zc-.13+.008*math.sin(i*3+k*2)) for i in range(15)],.017,cc)
LMP=[]; LFX=[]; lampm=mat('lampm',(1,.93,.8) if DARK else (1,.98,.95),emit=9 if DARK else 4)
COL=dict(solis=103,micro=254,fox=406,deye=562,battery=724,msb=878)
for c in COL.values():
    wbox(X(c,.4)-.3,X(c,.4)+.3,.36,.46,zc-.055,zc-.0,white,.01); LFX.append(None); LFX[-1]=wbox(X(c,.4)-.28,X(c,.4)+.28,.37,.45,zc-.07,zc-.05,mat('lampoff',(.5,.5,.48),.35) if NOLAMP else lampm,.008)
    if not NOLAMP: LMP.append(light('AREA',(X(c,.4),.4,zc-.09),12 if DARK else 7,(1,.83,.6) if DARK else (1,.95,.88),.5,(0.22,0,0),.12))
if WIN: snowcap(x0-.14,x1+.14,-.1,RD+.55,zt+.05,.13,1)
# ---------- обладнання ----------
def module(cx,y,z,w,h,mt,tilt,yaw=0,roll=0,frame=galv,snow=True):
    M=Matrix.Translation((cx,y,z))@Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(-(math.pi/2-tilt),4,'X')@Matrix.Rotation(roll,4,'Y')
    o=wbox(-w/2,w/2,0,.035,0,h,frame,.004); o.matrix_world=M
    me=bpy.data.meshes.new('p'); me.from_pydata([(-w/2+.004,-.003,.004),(w/2-.004,-.003,.004),(w/2-.004,-.003,h-.004),(-w/2+.004,-.003,h-.004)],[],[(0,1,2,3)]); uv=me.uv_layers.new(); 
    for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))): uv.data[i].uv=c
    p=obj('p',me,mt); p.matrix_world=M
    if WIN and snow:
        nx,ny=72,18; v=[];f=[]
        for j in range(ny+1):
            for i in range(nx+1):
                u,q=i/nx,j/ny; top=h*(.34+.13*fb(cx*3+u*1.9,z,cx,2)+.018*fb(cx*5+u*14,z,cx,2)); e=min(1,min(u,1-u)*9)**.5*(1-q**3)*(1 if j else .7); v.append((-w/2+w*u,-.006-.06*e*(.8+.5*fb(u*3+cx,q*3,2)),top*q-.012))
        for j in range(ny):
            for i in range(nx): a=j*(nx+1)+i; f.append((a,a+1,a+nx+2,a+nx+1))
        s=mesh('sn',v,f,snowm,True); s.matrix_world=M
    return M
def equipment():
    grp('shed')
    global OFF
    rz=zt+.06; tl=math.radians(66)
    def strut(p,q,rad,m_): tube([tuple(p),tuple(q)],rad,m_,False)
    def frame(Mb,Mt,w,h,m_=galv,off=.3,top=.82):
        """Опора за площиною панелей: передня ніжка під нижнім краєм, задня під верхнім, полоз і розкіс.
        Mb, Mt - матриці нижньої та верхньої панелі; усі точки беруться з самих панелей."""
        for sx in(-1,1):
            f=Mb@Vector((sx*w*off,.06,.05)); t=Mt@Vector((sx*w*off,.06,h*top)); f0=Vector((f.x,f.y,rz+.02)); t0=Vector((t.x,t.y,rz+.02))
            strut(f,t,.016,m_); strut(f,f0,.018,m_); strut(t,t0,.018,m_); strut(f0,t0,.018,m_); strut(f.lerp(t,.45),t0.lerp(f0,.12),.011,m_)
            for p in(f0,t0): wbox(p.x-.05,p.x+.05,p.y-.05,p.y+.05,rz-.005,rz+.02,m_,.004)
        for M_,k in((Mb,.12),(Mt,top)): strut(M_@Vector((-w*.46,.05,h*k)),M_@Vector((w*.46,.05,h*k)),.013,m_)
    OFF=3
    # 1 Solis: три великі синьо-чорні
    for i in range(3): M=module(X(46+i*54,.4),.38,rz+.16,.53,1.0,imgmat('mono','mono.png'),tl); frame(M,M,.53,1.0)
    OFF=-14
    # 2 мікро Deye: чотири повністю чорні 2x2 в одній площині
    for i in range(2):
        Ms=[module(X(237+i*63,.4),.36+j*.475*math.cos(tl),rz+.12+j*.475*math.sin(tl),.6,.46,imgmat('black','black.png'),tl,frame=black) for j in range(2)]; frame(Ms[0],Ms[1],.6,.46)
    OFF=-30
    # 3 Fox: дві полікристалічні
    for i in range(2): M=module(X(407+i*58,.4),.4,rz+.14,.56,.95,imgmat('poly','poly.png'),math.radians(70),frame=white); frame(M,M,.56,.95)
    OFF=-50
    # 4 гібрид: двосторонні, схід і захід
    for q in(-1,1): M=module(X(612+q*41,.4),.45,rz+.14,.62,.98,imgmat('bif','bif.png'),math.radians(70),yaw=q*math.radians(14),frame=white); frame(M,M,.62,.98)
    OFF=-78
    # 5 MakeSkyBlue: дві горизонтальні одна над одною
    t5=math.radians(64); Ms=[module(X(956,.4),.38+j*.475*math.cos(t5),rz+.13+j*.475*math.sin(t5),.98,.46,imgmat('msbp','msbp.png'),t5) for j in range(2)]; frame(Ms[0],Ms[1],.98,.46,off=.36)
    OFF=0
    if WIN: [snowcap(X(a,.2),X(b,.2),.0,.35,rz+.05,.07,k) for k,(a,b) in enumerate(((23,183),(192,316),(346,466),(490,634),(808,955)))]
    # DC-кабелі з даху
    for ps in((81,103,125),(538,586),(870,886)):
        for i,p in enumerate(ps): tube([(X(p,.62),.62,zc+.02),(X(p,.62),.62,zc-.3)],.012,red if i%2==0 else rub,False)
    F=.62  # лицьова площина приладів
    OFF=3
    # Solis
    box(46,436,108,68,F,.4,white,.05); box(46,502,108,40,F+.02,.38,mat('sdk',(.055,.06,.07),.45),.05); box(46,500,108,6,F-.006,.05,orange,.004)
    text(80,462,'solis',23,F,mat('stx',(.03,.035,.04),.4)); text(78,487,'S5-GC',11,F,mat('stg',(.055,.06,.07),.4),.0015); box(113,449,34,26,F-.012,.04,black,.012); box(117,453,26,14,F-.018,.02,lcd,.003)
    [cyl(121+i*8,481,2.4,F-.01,.02,ledg if i==0 else steel,14) for i in range(3)]; [cyl(60+i*19,547,5,F+.15,.16,rub,16) for i in range(5)]
    [box(52+i*8,512,3,24,F+.005,.03,dark,.003) for i in range(13)]
    sc_=mat('scr',(.32,.33,.35),.35,.9); gap=mat('gap',(.05,.052,.056),.6); ink=mat('ink',(.02,.05,.03),.5)
    def screws(y,*ps,r=1.5):
        for a,b in ps: cyl(a,b,r,y-.006,.012,sc_,14); box(a-r*.75,b-.18,r*1.5,.36,y-.0075,.004,gap,0)
    box(50,497.6,100,.5,F-.001,.01,gap,0); screws(F,(53,444),(53,493),(147,493)); box(112.2,448.2,35.6,27.6,F-.0115,.03,gap,.012)
    [box(119,455+i*3.1,w_,1.1,F-.0195,.004,ink,0) for i,w_ in enumerate((12,8,13))]; [box(135+i*1.9,464-h_,1.1,h_,F-.0195,.004,ink,0) for i,h_ in enumerate((3,6,8,5))]
    box(114,490,34,5.4,F-.0015,.004,mat('plate',(.62,.64,.66),.4,.5),0); [box(116,491.4+i*1.7,w_,.6,F-.0025,.002,gap,0) for i,w_ in enumerate((20,26))]
    [cyl(60+i*19,547,5.6,F+.19,.05,mat('nut',(.05,.052,.056),.35),6) for i in range(5)]
    OFF=-14
    # Мікро Deye: сріблястий ребристий
    al=mat('al',(.62,.64,.66),.34,.95,bump=.05,bscale=40); box(192,447,152,7,F+.1,.12,galv,.006); box(208,460,120,64,F+.06,.3,al,.02); [box(211+i*6.6,464,2.6,56,F-.02,.1,al,.004) for i in range(18)]
    box(236,476,64,30,F-.035,.03,white,.008); text(268,490,'Deye',16,F-.035,blue); screws(F-.035,(239,479),(297,479),(239,503),(297,503),r=1.1); [box(a,463,5,58,F+.055,.03,al,.006) for a in(203.5,327.5)]; screws(F+.055,(206,468),(206,516),(330,468),(330,516),r=1.3)
    for i in range(4):
        for k in(-6,6): cyl(222+i*31+k,455,4,F+.1,.12,rub if k<0 else blue,14); tube([(X(222+i*31+k,F+.16),F+.16,Z(455,F)),(X(222+i*31+k,F+.16),F+.18,Z(415,F))],.014,rub if k<0 else red,False)
    [tube([(X(p,F),F+.15,Z(q,F)),(X(p,F),F+.15,Z(646,F))],.026,rub,False) for p,q in((268,520),(103+14,540),(532+14,542),(592+14,542))]; cyl(320,514,2.6,F-.03,.03,ledg,14)
    OFF=-30
    # Мікро Fox: компактний чорний
    box(386,456,100,74,F+.02,.3,mat('fxb',(.03,.033,.038),.4,.4),.09); [tube([(X(a,F),F+.012,Z(b,F)),(X(c,F),F+.012,Z(e,F))],.018,mat('fxr',(.07,.075,.085),.4,.4)) for a,b,c,e in((396,466,418,480),(476,466,454,480),(396,520,418,506),(476,520,454,506))]
    cyl(436,493,26,F-.02,.05,orange,64); cyl(436,493,22.5,F-.032,.05,black,64); text(436,493,'Fox',19,F-.034,mat('fxt',(1,.36,.05),.4,emit=.5))
    for p,m_ in((404,rub),(417,red),(455,rub),(468,red)): cyl(p,452,5,F+.1,.12,m_,14); tube([(X(p,F),F+.16,Z(450,F)),(X(p,F),F+.18,Z(415,F))],.014,m_,False)
    cyl(474,493,3,F-.0,.03,mat('ledb',(.1,.4,1),emit=9),14); tube([(X(436,F),F+.15,Z(528,F)),(X(436,F),F+.15,Z(646,F))],.028,rub,False)
    screws(F+.02,(394,464.5),(478,464.5),(394,521.5),(478,521.5),r=1.5); [box(426+i*4,523,2,4,F+.014,.02,gap,0) for i in range(6)]
    OFF=-50
    # Гібрид Deye
    box(557,432,110,114,F-.04,.42,white,.1); box(566,440,92,74,F-.052,.03,mat('hp',(.7,.72,.73),.3),.06); cyl(612,474,30,F-.07,.05,black,72); cyl(612,474,26,F-.078,.05,mat('hl',(.015,.12,.22),.1,emit=.35),72)
    tube([(X(597,F),F-.085,Z(482,F)),(X(606,F),F-.085,Z(472,F)),(X(613,F),F-.085,Z(478,F)),(X(627,F),F-.085,Z(463,F))],.012,mat('cy',(.2,.8,1),emit=5),False)
    text(612,527,'Deye',18,F-.045,blue); [cyl(594+i*12,509,2.6,F-.06,.03,ledg if i<2 else steel,14) for i in range(4)]; [box(558+k*103,452+i*8,5,4,F-.045,.03,dark,.002) for i in range(9) for k in(0,1)]
    box(562,515.4,100,.5,F-.041,.01,gap,0); screws(F-.04,(565,439),(659,439),(565,539),(659,539),r=1.5)
    OFF=-64
    # Акумулятор: стійка, чотири збірки
    fr=mat('fr',(.03,.032,.036),.45,.3); box(730,428,116,6,F-.06,.42,fr,.01); box(730,543,116,7,F-.06,.42,fr,.01); [box(a,430,6,116,F-.06,.42,fr,.008) for a in(730,840)]; box(735,433,106,112,F+.2,.1,black,0)
    for i in range(4):
        y=435+i*27.2; box(737,y,102,24,F-.04,.3,mat('bp',(.66,.68,.69),.35,.35),.012); box(743,y+5,42,14,F-.048,.02,black,.006)
        cyl(804,y+12,5.5,F-.075,.05,red,24); cyl(819,y+12,5.5,F-.075,.05,rub,24); box(828,y+4,4,16,F-.08,.05,steel,.006); screws(F-.04,(739.6,y+3.2),(739.6,y+20.8),(836.4,y+3.2),(836.4,y+20.8),r=1.0); [box(789+k*2.6,y+5,1.2,14,F-.0415,.01,gap,0) for k in range(4)]; box(743,y+20.4,42,.9,F-.0415,.01,gap,0)
        if i<3: tube([(X(804,F),F-.08,Z(y+12,F)),(X(812,F),F-.13,Z(y+26,F)),(X(819,F),F-.08,Z(y+39,F))],.014,red)
    OFF=-78
    # MakeSkyBlue
    box(919,434,74,112,F-.02,.26,al,.02); cyl(956,461,21,F-.03,.03,black,48); cyl(956,461,6,F-.05,.05,dark,24)
    for k in range(7):
        a=k/7*6.283; r1,r2=6,18; tube([(X(956+r1*math.cos(a),F),F-.04,Z(461+r1*math.sin(a),F)),(X(956+r2*math.cos(a+.5),F),F-.036,Z(461+r2*math.sin(a+.5),F))],.022,mat('fan',(.11,.115,.12),.4))
    for r in(11,20): bpy.ops.mesh.primitive_torus_add(location=(X(956,F),F-.055,Z(461,F)),rotation=(math.pi/2,0,0),major_radius=r*K(F),minor_radius=.006); bpy.context.object.data.materials.append(steel)
    box(919,487,74,34,F-.028,.05,orange,.004); box(926,492,36,18,F-.036,.02,black,.004); box(929,495,30,12,F-.042,.02,lcd,.002); [cyl(972+i*11,501,4,F-.04,.03,c,20) for i,c in enumerate((white,green))]
    box(924,524,64,18,F-.06,.12,green,.008); [cyl(931+i*10,533,3.2,F-.068,.02,steel,16) for i in range(6)]
    screws(F-.02,(922.5,438),(989.5,438),(922.5,483),(989.5,483),(922.5,543),(989.5,543),r=1.2); [box(930+i*5,496+j*3.2,3.2,1.2,F-.0435,.004,ink,0) for i in range(5) for j in range(3) if (i*2+j)%4]; [box(922.5+i*64.7,447+j*4.5,3,1.6,F-.021,.01,gap,0) for i in(0,1) for j in range(7)]
    OFF=0
    # DC між приладами
    for a,b in((617,666),(782,841)):
        for z,m_ in((497,red),(504,rub)): tube([(X(a-6,F),F+.1,Z(z,F)),(X((a+b)/2,F),F+.04,Z(z+2,F)),(X(b+6,F),F+.1,Z(z,F))],.026,m_)
    # ---- кабелі ----
    grp('dev'); B=672; gj=mat('gj',(.36,.38,.4),.5); om=mat('or2',(.75,.17,.015),.45); y_=-.3
    def riser(p,q0,q1,rad,m_): tube([(X(p,y_),y_,Z(q0,y_)),(X(p,y_),y_,Z(q1,y_))],rad,m_,False)
    [riser(p,643,B,.058,gj) for p in(103,254,406,532)]
    # мідна шина на ізоляторах уздовж цоколя, далі вгору в лічильник
    wbox(X(95,y_),X(984 if VAR=='e' else 1090,y_),y_-.03,y_+.03,Z(B+8,y_),Z(B-8,y_),copper,.01); VAR=='e' or wbox(X(1077,y_),X(1091,y_),y_-.03,y_+.03,Z(B+8,y_),Z(604,y_),copper,.01)
    for i in range(13): p=140+i*77; p<972 and box(p-7,B-12,14,24,y_+.02,.12,mat('ins',(.4,.07,.03),.4),.01)
    for p in(103,254,406,532,970 if VAR=='e' else 1084): cyl(p,B,9,y_-.1,.08,copper,32); cyl(p,B,5,y_-.13,.05,steel,6)
    grp('shed')
    # резервна лінія: гофра по двору
    yu=-1.05; zu=GZ+.115; pts=[(X(592,y_),y_,Z(643,y_)),(X(592,y_),y_,GZ+.3),(X(592,-.55),-.55,zu+.03),(X(610,yu),yu,zu)]
    n=26
    for i in range(1,n): p=610+(1269-610)*i/n; pts.append((X(p,yu),yu+.05*math.sin(i*.9)*math.sin(math.pi*i/n),zu))
    pts+=[(X(1271,yu),yu,zu),(X(1289,-.5),-.5,zu+.04),(X(1289,-.14),-.14,GZ+.35),(X(1289,-.12),-.12,Z(614,-.12))]
    tube(pts,.066,om)
    bpy.ops.mesh.primitive_torus_add(major_radius=.069,minor_radius=.011,major_segments=22,minor_segments=6); ring=bpy.context.object.data; bpy.data.objects.remove(bpy.context.object); ring.materials.append(om)
    q=[Vector(p) for p in pts[3:-3]]
    for a_,b_ in zip(q,q[1:]):
        k=max(1,int((b_-a_).length/.05))
        for i in range(k): o=bpy.data.objects.new('r',ring); C.objects.link(o); o.location=a_.lerp(b_,i/k); o.rotation_euler=(b_-a_).to_track_quat('Z','Y').to_euler()
    OFF=-81
    # ввід: три кольорові фази в лотку від лічильника до АВР
    yt=-.02; wbox(X(1262,yt),X(1346,yt),yt-.09,yt+.1,Z(594,yt)-.012,Z(594,yt),galv,.003); [wbox(X(1262,yt),X(1346,yt),q_,q_+.012,Z(594,yt),Z(586,yt),galv,.002) for q_ in(yt+.09,)]
    for i,c in enumerate(((.42,.14,.04),(.012,.012,.014),(.4,.42,.44))): z=(i-1)*7+582; tube([(X(1262,yt),yt,Z(z,yt)),(X(1309,yt),yt,Z(z+1.5,yt)),(X(1348,yt),yt,Z(z,yt))],.032,mat('ph%d'%i,c,.38,coat=.3))
    OFF=-81
    grp('shed0' if VAR!='e' else 'drop')
    # ---- лічильник ----
    cab=mat('cab',(.6,.63,.65),.42,.25,bump=.06,bscale=60); m0=1060
    box(m0,238,210,370,.0,.55,cab,.05); box(m0-6,230,222,12,-.05,.66,cab,.03); [box(p,600,12,98,.2,.12,galv,.01) for p in(1100,1218)]
    box(m0+10,274,190,244,-.012,.05,black,.02); box(m0+6,524,198,78,-.012,.04,mat('cab2',(.5,.53,.55),.45,.25),.015); [cyl(m0+a,b,4,-.03,.03,steel,6) for a in(14,196) for b in(531,595)]; cyl(m0+203,430,4,-.05,.05,steel,20)
    [box(m0+22+i*2,0,0,0,0,0,cab) for i in()]
    grp('meter')
    # ---- опора ----
    y=.55; P=[]; zb,zt_=GZ-.1,Z(122,y); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: t=v.co.z>0; v.co=Vector((X(1306,y)+v.co.x*(.17 if t else .3),y+.15+v.co.y*(.17 if t else .28),zt_ if t else zb))
    bmesh.ops.bevel(bm,geom=bm.edges[:],offset=.025,segments=2,affect='EDGES'); me=bpy.data.meshes.new('pl'); bm.to_mesh(me); bm.free(); obj('pl',me,conc)
    for i in range(5): box(1301,215+i*88,10,46,y-.012-.0,.03,concd,.012)
    box(1256,153,100,9,y-.06,.1,galv,.008); [tube([(X(1306+s*40,y),y-.02,Z(162,y)),(X(1306,y),y-.02,Z(198,y))],.018,galv,False) for s in(-1,1)]
    insu=mat('insu',(.8,.82,.8),.12,coat=1)
    for i in range(4):
        px=1264+i*28
        for r,dy in((6,0),(4,-5),(6,-9),(3.5,-14)):
            bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=20,v_segments=10,radius=r*K(y)); me=bpy.data.meshes.new('i'); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o=obj('i',me,insu); o.location=(X(px,y),y-.02,Z(150+dy,y)); o.scale=(1,1,.6)
        a=Vector((X(px,y),y-.02,Z(136,y))); b=Vector((a.x+26,y+16+i*.5,a.z+2.2)); tube([tuple(a.lerp(b,t)+Vector((0,0,-2.6*4*t*(1-t)*.5))) for t in np.linspace(0,1,24)],.012,rub)
    tube([(X(1264,y),y-.02,Z(140,y)),(X(1282,.4),.4,Z(172,.4)),(X(1282,.35),.35,Z(200,.35)),*([(X(1282,.35),.35,GZ)] if VAR=='e' else [(X(1282,.35),.35,Z(400,.35)),(X(1276,.3),.3,Z(418,.3)),(X(1262,.3),.3,Z(420,.3))])],.045,rub)
    [box(1276,p,14,5,.28,.3,galv,.004) for p in(230,300,370)]; box(1295,345,22,26,y-.03,.02,mat('ylw',(.95,.62,.02),.4),.004)
    bolt=mesh('bolt',[(X(1306+a,y),y-.036,Z(358+b,y)) for a,b in((2,-10),(-5,2),(0,2),(-3,10),(6,-3),(1,-3))],[(0,1,2,5),(5,2,3,4)],black)
    grp('pole')
    OFF=0
    # ---- хата ----
    hy,hd=.3,2.7; pl=mat('plas',(.78,.72,.6),.92,noise_=(.7,.64,.53),bump=.3,bscale=28); hx0,hx1=X(1257,hy),X(1597,hy); hz=Z(500,hy); hp=Z(384,hy); xc=(hx0+hx1)/2
    ox0,ox1,zo,zfl=X(1321,hy),X(1588,hy),Z(516,hy),Z(676,hy); rd=1.15
    mesh('hs',[(hx0,hy,zo),(hx1,hy,zo),(hx1,hy,hz),(xc,hy,hp),(hx0,hy,hz),(hx0,hy+hd,GZ),(hx1,hy+hd,GZ),(hx1,hy+hd,hz),(xc,hy+hd,hp),(hx0,hy+hd,hz),(hx0,hy,GZ),(hx1,hy,GZ)],[(0,1,2,3,4),(5,9,8,7,6),(10,4,9,5),(11,6,7,2)],pl)
    wbox(hx0+.004,ox0-.06,hy-.003,hy+.12,GZ,zo+.002,pl,0); wbox(ox1+.06,hx1-.004,hy-.003,hy+.12,GZ,zo+.002,pl,0); cok=brick('cok',(.3,.12,.07),(.22,.09,.055),(.35,.33,.3),4)
    wbox(hx0-.03,ox0-.05,hy-.03,hy+hd,GZ-.05,GZ+.42,cok,.01)
    for bx in((ox0-.07,ox0,GZ,zo),(ox1,ox1+.07,GZ,zo),(ox0-.07,ox1+.07,zo,zo+.07)): wbox(bx[0],bx[1],hy-.02,hy+.14,bx[2],bx[3],bcut,.004)
    wbox(ox0-.07,ox1+.07,hy-.06,hy+rd,GZ-.05,zfl,conc,.012); wbox(ox0,ox1,hy-.0,hy+rd,zfl,zfl+.015,mat('tile2',(.3,.17,.1),.3,noise_=(.22,.12,.07),bscale=6),0)
    iw=mat('iw',(.7,.74,.74),.55,noise_=(.63,.68,.69),bscale=2); wbox(ox0-.05,ox1+.05,hy+rd,hy+rd+.1,GZ,zo+.1,iw,0); wbox(ox0-.05,ox0,hy+.139,hy+rd,GZ,zo+.1,iw,0); wbox(ox1,ox1+.05,hy+.139,hy+rd,GZ,zo+.1,iw,0); wbox(ox0-.05,ox1+.05,hy+.1,hy+rd,zo,zo+.06,white,0)
    light('AREA',((ox0+ox1)/2,hy+.35,zo-.03),14 if DARK else 12,(1,.84,.62) if DARK else (1,.95,.88),2.1,(.2,0,0),.1); wbox((ox0+ox1)/2-.5,(ox0+ox1)/2+.5,hy+.4,hy+.47,zo-.04,zo-.005,mat('lampm'),.006)
    # --- котельня ---
    G=1.0
    def vc(px,q0,q1,rp,y,m,dome=True):
        rr=rp*K(y); a_,b_=Z(q1,y),Z(q0,y); bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=48,radius1=rr,radius2=rr,depth=b_-a_)
        if dome: bmesh.ops.bevel(bm,geom=[e for e in bm.edges if max(len(f.verts) for f in e.link_faces)>4],offset=rr*.45,segments=7,affect='EDGES',profile=.5)
        me=bpy.data.meshes.new('v'); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth',[len(p.vertices)==4 for p in me.polygons]); o=obj('v',me,m); o.location=(X(px,y),y+rr,(a_+b_)/2); return o
    pc=mat('pcop',(.72,.33,.16),.3,1); hot=mat('hot',(.6,.05,.03),.4); cold=mat('cold',(.03,.12,.5),.4)
    def pipe(ps,m,rad=.017,y=1.2): tube(bend([(X(p,y),y,Z(q,y)) for p,q in ps],.045),rad,m,False)
    for px in(1354,1406):
        vc(px,532,624,16.5,G,white); cyl(px,606,6,G-.03,.05,black,28); cyl(px,606,3.8,G-.045,.05,steel,20); box(px-9,560,18,5,G-.012,.05,mat('bstr',(.05,.2,.5),.4),.004)
        pipe([(px-6,622),(px-6,660)],cold); pipe([(px+6,622),(px+6,650)],hot); [cyl(px+q_,632,3,1.13,.06,steel,16) for q_ in(-6,6)]
    OFF=-34
    # газовий котел на стіні, димохід угору
    box(1486,534,38,64,G,.26,white,.025); box(1491,582,28,11,G-.012,.04,mat('gpan',(.12,.13,.15),.35),.006); box(1496,585,12,5,G-.018,.03,lcd,.002); cyl(1513,587.5,2.4,G-.02,.03,steel,16)
    cyl(1505,560,6,G-.01,.03,black,28); cyl(1505,560,4.3,G-.018,.03,mat('flame',(.12,.35,1),emit=5),28); tube([(X(1505,1.1),1.1,Z(536,1.1)),(X(1505,1.1),1.1,Z(512,1.1))],.05,steel,False)
    pipe([(1492,596),(1492,650)],hot); pipe([(1499,596),(1499,660)],cold); pipe([(1506,596),(1506,668)],mat('gasp',(.85,.6,.04),.4)); pipe([(1516,596),(1516,650)],pc,.013)
    # автоматика з датчиками
    box(1487,612,34,24,G+.02,.1,mat('ctl',(.78,.8,.8),.4),.01); box(1490,615,18,10,G+.01,.03,lcd,.002); [cyl(1512+i*5,620,1.7,G+.01,.02,c,12) for i,c in enumerate((ledg,mat('leda',(1,.45,.05),emit=8)))]
    for q_ in((1388,640),(1440,640),(1545+22,592)): tube([(X(1504,1.0),1.05,Z(634,1.0)),(X((1504+q_[0])/2,1.0),.98,Z(max(646,q_[1]+10),1.0)),(X(q_[0]+3,1.0),1.02,Z(q_[1],1.0))],.006,rub)
    OFF=-12
    # твердопаливний котел
    sb=mat('sb',(.42,.045,.03),.42,.2); box(1534,582,46,86,.86,.42,sb,.025); box(1531,577,52,7,.83,.47,dark,.01); box(1538,592,38,22,.845,.04,dark,.012); box(1538,618,38,26,.845,.04,dark,.012); box(1545,624,24,12,.835,.03,mat('fire',(1,.28,.03),emit=9),.006); box(1538,648,38,14,.845,.04,dark,.01)
    [box(1572,q_,3,8,.82,.03,steel,.002) for q_ in(599,627)]; cyl(1557,585,0.1,.9,.01,steel,8); tube([(X(1566,1.12),1.12,Z(580,1.12)),(X(1566,1.12),1.12,Z(510,1.12))],.065,mat('flue',(.09,.09,.095),.5,.5),False)
    light('POINT',(X(1557,.6),.62,Z(632,.6)),.9,(1,.35,.08),.05)
    OFF=0
    # колектор: подача, обратка, насоси
    pipe([(1332,650),(1524,650)],hot,.024); pipe([(1332,660),(1524,660)],cold,.024)
    for px,q_ in((1380,650),(1428,660)): cyl(px,q_,6,1.1,.12,green,28); cyl(px,q_,3.5,1.08,.05,steel,20)
    tube([(X(1502,1.2),1.2,Z(650,1.2)),(X(1502,1.2),1.2,Z(660,1.2))],.018,pc,False); cyl(1502,655,5,1.1,.12,orange,24)
    [box(1580,650+i*0,0.1,0.1,1,.01,steel,0) for i in()]
    rf=mat('rf',(.16,.045,.03),.5,.1); w=rf.node_tree.nodes.new('ShaderNodeTexWave'); w.bands_direction='Y'; w.inputs['Scale'].default_value=2.6; g=rf.node_tree.nodes.new('ShaderNodeNewGeometry'); rf.node_tree.links.new(g.outputs['Position'],w.inputs['Vector']); bp=rf.node_tree.nodes.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=.05; rf.node_tree.links.new(w.outputs['Fac'],bp.inputs['Height']); rf.node_tree.links.new(bp.outputs[0],rf.node_tree.nodes['Principled BSDF'].inputs['Normal'])
    ang=math.atan2(hp-hz,xc-hx0); ln=(xc-hx0)/math.cos(ang)+.26
    for s in(-1,1):
        M=Matrix.Translation((xc,0,hp+.02))@Matrix.Rotation(s*ang,4,'Y'); 
        for a,b,c,m_ in((.0,.06,0,rf),(-.05,.0,.02,mat('wood',(.25,.12,.05),.6))): o=wbox(min(0,s*ln),max(0,s*ln),hy-.22,hy+hd+.2,a,b,m_,.008); o.matrix_world=M
        if WIN: o=snowcap(min(0,s*ln)-.02,max(0,s*ln)+.02,hy-.26,hy+hd+.2,.05,.11,4+s); o.matrix_world=M
    bk=brick('chm',(.4,.12,.06),(.3,.09,.05),(.4,.38,.34),5); wbox(xc+.62,xc+.92,hy+1.0,hy+1.3,hz,hp+.12,bk,.004); wbox(xc+.58,xc+.96,hy+.96,hy+1.34,hp+.12,hp+.18,conc,.01)
    if WIN: snowcap(xc+.57,xc+.97,hy+.95,hy+1.35,hp+.17,.08,2)
    gl=mat('gl',(1,.62,.25),.2,emit=5.5) if DARK else mat('gl',(.05,.08,.1),.04,coat=1); wf=mat('wf',(.82,.8,.75),.4)
    def win(px,py,w,h):
        box(px-5,py-5,w+10,h+10,hy-.045,.06,wf,.008); box(px,py,w,h,hy-.052,.03,gl,0); box(px+w/2-1.5,py,3,h,hy-.065,.03,wf,.003); box(px,py+h*.36,w,3,hy-.065,.03,wf,.003); box(px-9,py+h+5,w+18,4,hy-.12,.12,wf,.006)
        if WIN: snowcap(X(px-9,hy),X(px+w+9,hy),hy-.13,hy,Z(py+h+5,hy),.05,px)
    c0=1427; cyl(c0,462,18,hy-.05,.08,wf,48); cyl(c0,462,14,hy-.058,.05,gl,48); box(c0-1.5,448,3,28,hy-.075,.03,wf,.002); box(c0-14,460.5,28,3,hy-.075,.03,wf,.002)
    cyl(1291,528,5,hy-.12,.1,black,20)
    if DARK: light('POINT',(X(1291,hy),hy-.25,Z(534,hy)),4,(1,.7,.38),.04)
    OFF=-81; box(1342,556,56,62,-.04,.3,cab,.03); box(1346,560,48,54,-.052,.03,mat('cab2'),.012)
    grp('house')
    if WIN: snowcap(X(1056,0),X(1274,0),-.05,.6,Z(230,0),.09,6); grp('meter'); snowcap(X(1340,0),X(1400,0),-.05,.3,Z(557,0),.07,7); grp('house'); snowcap(X(1254,y),X(1358,y),y-.07,y+.05,Z(153,y),.05,9); grp('pole')
    OFF=0
if not bare: equipment()
grp('house')
if VAR=='e': place_e()
if VAR:   # у воді відбиваються дерева й небо, а не стіна
    for o in set(bpy.data.objects)-_before: o.visible_glossy=False
# паркан
if not VAR:
    wd=mat('fen',(.3,.2,.12),.85,noise_=(.16,.1,.06),bump=.5,bscale=10); fy=3.4
    for i in range(60):
        xx=X(1040,fy)+i*.2
        if xx>13: break
        wbox(xx,xx+.13,fy,fy+.03,GZ,GZ+.72+.05*math.sin(i*1.7),wd,.01)
        if WIN: snowcap(xx-.01,xx+.14,fy-.02,fy+.05,GZ+.72+.05*math.sin(i*1.7),.05,i,6)
    [wbox(X(1040,fy),13,fy+.03,fy+.07,GZ+k,GZ+k+.07,wd,.005) for k in(.18,.5)]
# ---------- небо, світло ----------
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; N=W.node_tree.nodes; Lk=W.node_tree.links; N.clear()
o=N.new('ShaderNodeOutputWorld'); bg=N.new('ShaderNodeBackground'); Lk.new(bg.outputs[0],o.inputs[0]); tc=N.new('ShaderNodeTexCoord'); sp=N.new('ShaderNodeSeparateXYZ'); Lk.new(tc.outputs['Generated'],sp.inputs[0])
mr=N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=-.01; mr.inputs['From Max'].default_value=.26; Lk.new(sp.outputs['Z'],mr.inputs['Value']); r=N.new('ShaderNodeValToRGB'); Lk.new(mr.outputs[0],r.inputs[0])
sky={'day':[(.62,.78,.93),(.3,.53,.86),(.1,.27,.68)],'afternoon':[(1.15,.5,.16),(.85,.55,.4),(.16,.3,.62)],'evening':[(.75,.27,.16),(.26,.16,.32),(.035,.045,.16)],'night':[(.018,.035,.085),(.008,.017,.05),(.003,.006,.022)]}[tod]
if VDAY: sky={'d':[(1.55,1.12,.66),(1.05,.96,.8),(.2,.38,.72)],'a':[(1.7,1.15,.62),(1.0,.9,.74),(.3,.5,.8)],'b':[(.8,.88,.95),(.42,.62,.9),(.14,.33,.74)],'c':[(1.05,1.02,.9),(.6,.76,.86),(.22,.42,.62)]}['d' if VAR=='e' else VAR]
e=r.color_ramp.elements; e[0].color=(*sky[0],1); e[1].color=(*sky[2],1); q=e.new(.17 if VDAY and VAR in 'de' else .3 if VAR=='e' else .38); q.color=(*sky[1],1)
if VDAY and VAR in 'de': r.color_ramp.elements.new(.46).color=(.4,.56,.8,1)
mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(3.6,1,14); mp.inputs['Location'].default_value=(2.3,0,{'winter':.6,'spring':5.1,'summer':3.4,'autumn':7.7}[season]); Lk.new(tc.outputs['Generated'],mp.inputs[0]); cn=N.new('ShaderNodeTexNoise'); cn.inputs['Scale'].default_value=1.15; cn.inputs['Detail'].default_value=12; cn.inputs['Roughness'].default_value=.56; cn.inputs['Distortion'].default_value=.25; Lk.new(mp.outputs[0],cn.inputs['Vector'])
cr=N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.5; cr.color_ramp.elements[1].position=.74
if VAR: cr.color_ramp.elements[0].position,cr.color_ramp.elements[1].position={'d':(.6,.86),'a':(.56,.8),'b':(.4,.62),'c':(.42,.6)}['d' if VAR=='e' else VAR]; mp.inputs['Scale'].default_value={'d':(3.4,1,22),'a':(3.2,1,15),'b':(3,1,8),'c':(6.5,1,17)}['d' if VAR=='e' else VAR]
cr.color_ramp.elements[1].color=(.9,.9,.9,1); Lk.new(cn.outputs['Fac'],cr.inputs[0]); mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; Lk.new(cr.outputs[0],mx.inputs[0]); Lk.new(r.outputs[0],mx.inputs[6])
mx.inputs[7].default_value=(*{'day':(1.15,1.17,1.2),'afternoon':(1.25,.86,.58),'evening':(.42,.2,.27),'night':(.028,.036,.07)}[tod],1); last=mx.outputs[2]
if DARK:
    v=N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=95; Lk.new(tc.outputs['Generated'],v.inputs['Vector']); sr=N.new('ShaderNodeValToRGB'); sr.color_ramp.elements[0].color=(1,1,1,1); sr.color_ramp.elements[1].position=.055; sr.color_ramp.elements[1].color=(0,0,0,1); Lk.new(v.outputs['Distance'],sr.inputs[0])
    wn=N.new('ShaderNodeMix'); wn.data_type='RGBA'; wn.blend_type='MULTIPLY'; wn.inputs[0].default_value=1; Lk.new(sr.outputs[0],wn.inputs[6]); Lk.new(v.outputs['Color'],wn.inputs[7]); ad=N.new('ShaderNodeMix'); ad.data_type='RGBA'; ad.blend_type='ADD'; ad.inputs[0].default_value=.9 if tod=='night' else .3; Lk.new(last,ad.inputs[6]); Lk.new(wn.outputs[2],ad.inputs[7]); last=ad.outputs[2]
if VDAY and VAR in 'de':   # тепле світанкове сяйво ліворуч
    a_=N.new('ShaderNodeMapRange'); a_.interpolation_type='SMOOTHSTEP'; a_.inputs['From Min'].default_value=.05; a_.inputs['From Max'].default_value=-.5; Lk.new(sp.outputs['X'],a_.inputs['Value'])
    b_=N.new('ShaderNodeMapRange'); b_.interpolation_type='SMOOTHSTEP'; b_.inputs['From Min'].default_value=.2; b_.inputs['From Max'].default_value=.0; Lk.new(sp.outputs['Z'],b_.inputs['Value'])
    c_=N.new('ShaderNodeMath'); c_.operation='MULTIPLY'; Lk.new(a_.outputs[0],c_.inputs[0]); Lk.new(b_.outputs[0],c_.inputs[1]); d_=N.new('ShaderNodeMix'); d_.data_type='RGBA'; Lk.new(c_.outputs[0],d_.inputs[0]); Lk.new(last,d_.inputs[6]); d_.inputs[7].default_value=(2.,1.5,.85,1); last=d_.outputs[2]
Lk.new(last,bg.inputs[0]); bg.inputs[1].default_value={'day':1.05,'afternoon':.9,'evening':.95,'night':1.9}[tod]
def sun(az,el,e,col,ang): 
    d=Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el))); l=light('SUN',(0,0,0),e,col,ang); l.visible_glossy=not DARK; l.rotation_euler=d.to_track_quat('Z','Y').to_euler(); return l
R_=math.radians
EQ=os.environ.get('EQ')=='1'   # лише обладнання з прозорим тлом і тінню: під зображення Ігоря
if EQ and tod=='evening': sun(R_(-118),R_(12),1.1,(1,.45,.3),.05); light('AREA',(0,-13,7),210,(.78,.62,1),12,(math.radians(62),0,0),6).visible_glossy=False
elif EQ and tod=='night': light('AREA',(0,-13,7),26,(.5,.68,1),12,(math.radians(62),0,0),6).visible_glossy=False
elif EQ: sun(R_(-122),R_(29),6.5,(1,.84,.62),.02); light('AREA',(0,-13,7),1150,(1,.97,.92),12,(math.radians(62),0,0),6).visible_glossy=False
elif VAR=='e' and tod=='afternoon': sun(R_(58),R_(21),7.,(1,.74,.46),.013); light('AREA',(0,-13,7),650,(1,.93,.86),12,(math.radians(62),0,0),6).visible_glossy=False
elif VDAY: sun(*{'d':(R_(-99),R_(19),9.5,(1,.8,.5),.012),'a':(R_(-124),R_(27),9.,(1,.8,.52),.014),'b':(R_(-48),R_(46),4.6,(1,.95,.86),.03),'c':(R_(-112),R_(31),5.2,(1,.88,.66),.02)}['d' if VAR=='e' else VAR]); light('AREA',(0,-13,7),{'d':1300,'a':1500,'b':200,'c':520}['d' if VAR=='e' else VAR],{'d':(1,.95,.88),'a':(1,.92,.82),'b':(1,1,1),'c':(.9,.96,1)}['d' if VAR=='e' else VAR],12,(math.radians(62),0,0),6).visible_glossy=False
elif tod=='day': sun(R_(-40),R_(43),4.2,(1,.95,.87),.012)
if tod=='afternoon' and VAR!='e': sun(R_(52),R_(19),3.6,(1,.72,.47),.015)
if tod=='evening' and not EQ: sun(R_(-35),R_(35),.9 if VAR=='e' else .35,(.6,.65,1),.03)
if tod=='night': sun(R_(-50),R_(38),1.0 if VAR=='e' else .42,(.55,.68,1),.02)
if DARK:
    px,py=((600,135) if tod=='evening' else (640,140)) if VAR=='e' else (620,130) if tod=='evening' else (985,130); y=900; bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=48,v_segments=24,radius=21*K(y)); me=bpy.data.meshes.new('moon'); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    m=mat('moon',(1,1,1),1,noise_=(.35,.38,.45),bscale=.075); b=m.node_tree.nodes['Principled BSDF']; m.node_tree.links.new(b.inputs['Base Color'].links[0].from_socket,b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1.1; o=obj('moon',me,m); o.location=(X(px,y),y,Z(py,y))
if NOLAMP:  # прилади сплять: екрани й індикатори згасли
    for k in('ledg','ledb','lcd','hl','cy','fxt'):
        if k in MATS: b_=MATS[k].node_tree.nodes['Principled BSDF']; b_.inputs['Emission Strength'].default_value=0; b_.inputs['Base Color'].default_value=tuple(c*.25 for c in b_.inputs['Base Color'].default_value[:3])+(1,)
if VAR=='e':   # окреме світло лише для будівель: краєвид лишається яким був
    bc=bpy.data.collections.new('bud'); S.collection.children.link(bc)
    for o in bpy.data.objects:
        if o.type in('MESH','CURVE') and o.parent and (o.parent.name=='villa' or o.parent.name in('Gshed','Ghouse','Gmeter','Gpole')): bc.objects.link(o)
    if tod=='day': sun(R_(-52),R_(33),4.2,(1,.93,.82),.01).light_linking.receiver_collection=bc
# ---------- серпанок ----------
hz={'day':(.5,.68,.88),'afternoon':(.84,.66,.54),'evening':(.4,.2,.25),'night':(.016,.03,.066)}[tod]; hL={'day':330,'afternoon':330,'evening':300,'night':260}[tod]
for m in bpy.data.materials:
    if not m.use_nodes or m.name.startswith('moon') or m.name in('vw','vt','vroof','vs','vb','vf','vd','vg','vsd'): continue
    N=m.node_tree.nodes; Lk=m.node_tree.links; ou=next((n for n in N if n.type=='OUTPUT_MATERIAL'),None)
    if not ou or not ou.inputs[0].links: continue
    src=ou.inputs[0].links[0].from_socket; cdn=N.new('ShaderNodeCameraData'); q=N.new('ShaderNodeMath'); q.operation='SUBTRACT'; q.inputs[1].default_value=34; Lk.new(cdn.outputs['View Distance'],q.inputs[0])
    e1=N.new('ShaderNodeMath'); e1.operation='DIVIDE'; e1.inputs[1].default_value=-hL; Lk.new(q.outputs[0],e1.inputs[0]); e2=N.new('ShaderNodeMath'); e2.operation='EXPONENT'; Lk.new(e1.outputs[0],e2.inputs[0]); e3=N.new('ShaderNodeMath'); e3.operation='SUBTRACT'; e3.use_clamp=True; e3.inputs[0].default_value=1; Lk.new(e2.outputs[0],e3.inputs[1])
    em=N.new('ShaderNodeEmission'); em.inputs[0].default_value=(*hz,1)
    if VAR:
        q.inputs[1].default_value={'d':45,'a':24,'b':34,'c':21}['d' if VAR=='e' else VAR]; e1.inputs[1].default_value=-{'d':300,'a':105,'b':240,'c':46}['d' if VAR=='e' else VAR]; hc=(hz,hz) if not VDAY else {'d':((1.45,.95,.45),(.75,.78,.78)),'a':((1.15,.78,.42),(.62,.66,.66)),'b':((.6,.76,.9),(.55,.72,.9)),'c':((1.05,.95,.68),(.34,.5,.54))}['d' if VAR=='e' else VAR]
        t2=N.new('ShaderNodeTexCoord'); sx=N.new('ShaderNodeSeparateXYZ'); Lk.new(t2.outputs['Window'],sx.inputs[0]); m2=N.new('ShaderNodeMapRange'); m2.interpolation_type='SMOOTHSTEP'; m2.inputs['From Min'].default_value=.12; m2.inputs['From Max'].default_value=.8; Lk.new(sx.outputs[0],m2.inputs['Value']); m3=N.new('ShaderNodeMix'); m3.data_type='RGBA'; Lk.new(m2.outputs[0],m3.inputs[0]); m3.inputs[6].default_value=(*hc[0],1); m3.inputs[7].default_value=(*hc[1],1); Lk.new(m3.outputs[2],em.inputs[0]); mx=N.new('ShaderNodeMixShader'); Lk.new(e3.outputs[0],mx.inputs[0]); Lk.new(src,mx.inputs[1]); Lk.new(em.outputs[0],mx.inputs[2]); Lk.new(mx.outputs[0],ou.inputs[0])
# ---------- камера, рендер ----------
cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); C.objects.link(cam); cam.location=(0,-D,EYE); cam.rotation_euler=(math.pi/2,0,0); cd.sensor_width=36; cd.lens=36*D/20; cd.shift_y=-EYE/20; cd.clip_end=3000; S.camera=cam
S.render.engine='CYCLES'; cy=S.cycles; cy.device='CPU'; S.render.threads_mode,S.render.threads=('FIXED',int(os.environ['THREADS'])) if 'THREADS' in os.environ else ('AUTO',4); cy.samples=spp; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03; cy.use_denoising=True; cy.denoising_input_passes='RGB_ALBEDO_NORMAL'; cy.denoising_prefilter='ACCURATE'; cy.max_bounces=6; cy.diffuse_bounces=3; cy.glossy_bounces=3; cy.sample_clamp_indirect=4; cy.caustics_reflective=cy.caustics_refractive=False
S.render.resolution_x,S.render.resolution_y=2000,900; S.render.resolution_percentage=int(scale*100); S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast' if DARK else 'AgX - High Contrast'; S.view_settings.exposure={'day':.1,'afternoon':.15,'evening':.55,'night':1.05}[tod]
if VDAY: S.view_settings.exposure={'e':.3,'d':.3,'a':.35,'b':.22,'c':.3}[VAR]
S.render.image_settings.file_format='PNG'; S.render.filepath=out; 
if NOLAMP: S.render.use_border=S.render.use_crop_to_border=True; S.render.border_min_x,S.render.border_max_x=200/2000,(1256 if bare else 1180)/2000; S.render.border_min_y,S.render.border_max_y=(1-652/900,1-270/900) if bare else (1-656/900,1-396/900)
print('OBJ',len(bpy.data.objects),'POLY',sum(len(m.polygons) for m in bpy.data.meshes),flush=True)
import resource; print('MEM',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024,flush=True)
if EQ:
    keep=set(GR['shed']+GR['dev']+GR['meter']+GR['cab'])
    for o in bpy.data.objects:
        if o.type not in('LIGHT','EMPTY','CAMERA') and o not in keep: o.hide_render=True
        if o.type=='LIGHT' and o.data.type=='POINT': o.hide_render=True
    TG.hide_render=True
    gp=mesh('catch',[(-14,-6.3,GZ),(16,-6.3,GZ),(16,30,GZ),(-14,30,GZ)],[(0,1,2,3)],mat('catch',(.20,.215,.235) if WIN else (.09,.16,.04),1)); gp.is_shadow_catcher=True   # відсвіт від землі: сніг або трава
    S.render.film_transparent=True; S.render.image_settings.color_mode='RGBA'; S.render.use_border=S.render.use_crop_to_border=True
    # LAYERS: які шари рахувати. Рендеримо лише ділянки з навісом і лічильником (схема 1600×900), решта кадру прозора; off і wall картка показує тільки над навісом. CROP=x0,y0,x1,y1: пробний фрагмент
    import cv2
    L_=os.environ.get('LAYERS','equip,off,wall').split(','); S.render.use_persistent_data=True; CR=os.environ.get('CROP'); CR=CR and [tuple(float(v) for v in CR.split(','))]; kx=S.render.resolution_x*scale; ky=S.render.resolution_y*scale
    def shoot(path,regs):
        full=np.zeros((round(630*scale),round(1600*scale),4),np.uint8)
        for x0,y0,x1,y1 in CR or regs:
            S.render.border_min_x,S.render.border_max_x=(200*scale+x0*scale+.2)/kx,(200*scale+x1*scale+.2)/kx; S.render.border_min_y,S.render.border_max_y=1-(y1*scale-.2)/ky,1-(y0*scale-.2)/ky; S.render.filepath=path+'.part.png'; bpy.ops.render.render(write_still=True)
            q=cv2.imread(path+'.part.png',-1); os.remove(path+'.part.png'); a,b=round(x0*scale),round((y0-270)*scale)
            if CR: full=q
            else: assert q.shape[:2]==(round((y1-y0)*scale),round((x1-x0)*scale)),(q.shape,x0,y0,x1,y1); full[b:b+q.shape[0],a:a+q.shape[1]]=q
        cv2.imwrite(path,full)
    SH=[(0,290,830,690)]
    if 'equip' in L_: shoot(out,[(0,290,870,725),(870,445,1225,665),(1225,440,1500,850),(1500,270,1600,850)])   # навіс, кабелі над двором, лічильник, кабель на стовпі
    lo=mat('lampoff',(.5,.5,.48),.35)
    for o in LMP: o.hide_render=True
    for o in LFX: o.data.materials.clear(); o.data.materials.append(lo)
    for k in('ledg','ledb','lcd','hl','cy','fxt'):
        if k in MATS: b_=MATS[k].node_tree.nodes['Principled BSDF']; b_.inputs['Emission Strength'].default_value=0; b_.inputs['Base Color'].default_value=tuple(c*.25 for c in b_.inputs['Base Color'].default_value[:3])+(1,)
    if 'off' in L_: shoot(out.replace('.png','-off.png'),SH)
    for o in GR['dev']: o.hide_render=True
    if 'wall' in L_: shoot(out.replace('.png','-wall.png'),SH)
    raise SystemExit
bpy.ops.render.render(write_still=True)
if VAR=='e' and os.environ.get('PARTS')=='1':   # фрагменти навісу: лампи й екрани згасли; той самий без обладнання
    import cv2
    x0,x1,y0,y1=200,1010,285,660; S.render.use_border=S.render.use_crop_to_border=True; S.render.border_min_x,S.render.border_max_x=x0/2000,x1/2000; S.render.border_min_y,S.render.border_max_y=1-y1/900,1-y0/900
    for o in LMP: o.hide_render=True
    lo=mat('lampoff',(.5,.5,.48),.35)
    for o in LFX: o.data.materials.clear(); o.data.materials.append(lo)
    for k in('ledg','ledb','lcd','hl','cy','fxt'):
        if k in MATS: b_=MATS[k].node_tree.nodes['Principled BSDF']; b_.inputs['Emission Strength'].default_value=0; b_.inputs['Base Color'].default_value=tuple(c*.25 for c in b_.inputs['Base Color'].default_value[:3])+(1,)
    S.render.filepath=out.replace('.png','-off.png'); bpy.ops.render.render(write_still=True)
    for o in GR['dev']: o.hide_render=True
    S.render.filepath=out.replace('.png','-wall.png'); bpy.ops.render.render(write_still=True)
