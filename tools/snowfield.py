"""Засніжена земля й замерзлий ставок для зимових фонів: 3D-сцена під кутом вихідного знімка. Замети пологі, тіні дерев довгі від низького сонця.
Запуск: python3 snowfield.py field.npy [ширина] [семпли]; для вечора й ночі ще раз без сонця: SUN=0 python3 snowfield.py field-sky.npy, і саме лише світло ліхтарів: LAMPS=1 python3 snowfield.py field-lamp.npy. Результат: RGB у лінійному світлі, 1 — освітлений рівний сніг."""
import sys,os,math,numpy as np,bpy,mathutils
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from winter import POND,CAM,BANK,LAMPS,DRIFT
out=sys.argv[1]; PX=int(sys.argv[2]) if len(sys.argv)>2 else 2688; SPP=int(sys.argv[3]) if len(sys.argv)>3 else 24
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; f,hor,cam=CAM['f'],CAM['hor'],CAM['h']; R=np.random.RandomState(4)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def perlin(x,y):
    P=R.permutation(4096); g=lambda i,j:P[(P[i%4096]+j)%4096]*2*math.pi/4096; i,j=np.floor(x).astype(int),np.floor(y).astype(int); u,v=x-i,y-j; w=lambda t:t*t*t*(t*(t*6-15)+10)
    n=lambda a,b:np.cos(g(i+a,j+b))*(u-a)+np.sin(g(i+a,j+b))*(v-b); return (n(0,0)*(1-w(u))+n(1,0)*w(u))*(1-w(v))+(n(0,1)*(1-w(u))+n(1,1)*w(u))*w(v)
# земля: рядки сітки рівномірні в кадрі
ys=np.linspace(228,820,760); d=cam*f/(ys-hor); xs=np.linspace(-800,800,1000); X=(xs[None]/f)*d[:,None]; Y=np.repeat(d[:,None],len(xs),1)
def shore(X,Y):   # відстань до берега в метрах, усередині ставка від'ємна
    D=np.full(X.shape,1e9); ins=np.zeros(X.shape,bool)
    for p in POND:
        q=[((x-672)*(cam+BANK)/(y-hor),(cam+BANK)*f/(y-hor)) for x,y in p]
        for (x0,y0),(x1,y1) in zip(q,q[1:]+q[:1]):
            ex,ey=x1-x0,y1-y0; t=np.clip(((X-x0)*ex+(Y-y0)*ey)/(ex*ex+ey*ey),0,1); D=np.minimum(D,np.hypot(X-x0-t*ex,Y-y0-t*ey)); c=(y0>Y)!=(y1>Y); ins^=c&(X<x0+(Y-y0)*ex/np.where(ey==0,1e-9,ey))
    return np.where(ins,-D,D)
D=shore(X,Y)+.10*perlin(X*1.1,Y*1.1)+.05*perlin(X*3.1,Y*3.1); wx=perlin(X*.2,Y*.2)*1.5
Z=.45*perlin(X*.085+3,Y*.060)+.16*perlin(X*.21+wx,Y*.17); Z*=ss(.0,2.6,D); Z=.5*(Z+np.sqrt(Z*Z+.02))-.07                               # пологі замети
mound=lambda k,a,lo,hi,dx=0: a*ss(lo,hi,perlin(X*k+dx+.22*perlin(X*k*1.7,Y*k*1.7),Y*k*.92+dx))           # засипані снігом купини трави: опуклі зверху, рівно між ними
many=.35+.65*ss(-.25,.25,perlin(X*.16+9,Y*.16)); H_=mound(.80,.185,-.02,.60)+mound(1.55,.088,-.02,.60,5)+mound(3.1,.020,-.1,.6,11)
Z+=H_*many*ss(.05,.9,D)+.006*perlin(X*7.5,Y*7.1)*np.clip(22/Y,0,1)
Z+=-BANK*(1-ss(-.05,.95,D)**.75)-.25*ss(.05,-.5,D)
# ліхтарі: точка на землі, яку видно в кадрі під стовпчиком, і замет навколо неї
def spot(x,y): px=672+X/Y*f; py=hor+(cam-Z)/Y*f; q=np.hypot(px-x,py-y)+(Y-Y.min())*.004; return np.unravel_index(q.argmin(),q.shape)
LP=[]
for x,y,h in LAMPS:
    i,j=spot(x,y+h); x0,y0=X[i,j],Y[i,j]; r=np.hypot(X-x0,(Y-y0)*.9); a=np.arctan2(Y-y0,X-x0); z0=Z[i,j]; Z+=DRIFT*np.exp(-(r/(.17+.03*np.sin(a*3+x)))**2)*(1+.25*perlin(X*9,Y*9)); LP.append((x0,y0,z0+h*y0/f))
def add(n,V,F,m,smooth=True,cam_=True):
    M=bpy.data.meshes.new(n); M.from_pydata(V.tolist(),[],F.tolist()); M.polygons.foreach_set('use_smooth',[smooth]*len(M.polygons)); M.materials.append(m); o=bpy.data.objects.new(n,M); sc.collection.objects.link(o); o.visible_camera=cam_; return o
def mat(n,c,r): m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; return m,m.node_tree,b
def bump(nt,b,sc_,st,ds,det=6):
    g=nt.nodes.new('ShaderNodeNewGeometry'); t=nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=sc_; t.inputs['Detail'].default_value=det; p=nt.nodes.new('ShaderNodeBump'); p.inputs['Strength'].default_value=st; p.inputs['Distance'].default_value=ds; nt.links.new(g.outputs['Position'],t.inputs['Vector']); nt.links.new(t.outputs['Fac'],p.inputs['Height']); nt.links.new(p.outputs['Normal'],b.inputs['Normal']); return g
n,m=Z.shape; idx=np.arange(n*m).reshape(n,m); snow,nt,b=mat('snow',(.90,.925,.96),.6); bump(nt,b,17,.70,.022,10)
add('land',np.stack([X,Y,Z],-1).reshape(-1,3),np.stack([idx[1:,:-1],idx[1:,1:],idx[:-1,1:],idx[:-1,:-1]],-1).reshape(-1,4),snow)
# лід: темна гладінь, місцями наметений сніг
ice,nt,b=mat('ice',(.16,.25,.31),.16); g=nt.nodes.new('ShaderNodeNewGeometry'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.30,.42,1); mp.inputs['Rotation'].default_value=(0,0,.5); t=nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=1.; t.inputs['Detail'].default_value=9; t.inputs['Roughness'].default_value=.62; t.inputs['Distortion'].default_value=.5
r=nt.nodes.new('ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; r.inputs['From Min'].default_value=.44; r.inputs['From Max'].default_value=.60; s2=nt.nodes.new('ShaderNodeBsdfPrincipled'); s2.inputs['Base Color'].default_value=(.88,.91,.95,1); s2.inputs['Roughness'].default_value=.7; mx=nt.nodes.new('ShaderNodeMixShader'); o_=nt.nodes['Material Output']
nt.links.new(g.outputs['Position'],mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'],t.inputs['Vector']); nt.links.new(t.outputs['Fac'],r.inputs['Value']); nt.links.new(r.outputs[0],mx.inputs[0]); nt.links.new(b.outputs[0],mx.inputs[1]); nt.links.new(s2.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o_.inputs['Surface'])
add('ice',np.array([(-60,3,-BANK),(60,3,-BANK),(60,120,-BANK),(-60,120,-BANK)]),np.array([(0,1,2,3)]),ice)
# дерева, яких камера не бачить: лише тіні на снігу й відбиття в льоду
bark,_,_=mat('bark',(.06,.05,.045),.9)
def tree(x,y,h,w,con):
    N=2300 if con else 1100; u=R.rand(N)**(.6 if con else 1.); a=R.uniform(0,2*math.pi,N); rr=np.sqrt(R.rand(N))
    if con: z=h*(1-u*.9); rad=w*(1-z/h)*(.55+.45*np.abs(np.sin(z*5.2)))*rr
    else: z=h*(.62+.38*np.sin(R.uniform(-1.2,1.5,N))); rad=w*np.sqrt(np.clip(1-((z/h-.62)/.40)**2,0,1))*rr
    c=np.stack([x+rad*np.cos(a),y+rad*np.sin(a),z],1); s=(.13 if con else .085)*h/9; v=(c[:,None]+R.normal(0,s,(N,3,3))).reshape(-1,3); add('t',v,np.arange(3*N).reshape(-1,3),bark,False,False)
    if not con:   # голі гілки
        for _ in range(26):
            z0=h*R.uniform(.25,.85); a_=R.uniform(0,2*math.pi); ln=w*R.uniform(.6,1.1); p0=np.array([x,y,z0]); p1=p0+np.array([ln*math.cos(a_),ln*math.sin(a_),ln*R.uniform(.5,1.1)]); t_=.005*h; add('b',np.array([p0-[0,0,t_],p0+[0,0,t_],p1,p0+[t_,t_,0]]),np.array([(0,1,2,2)])[:,:3],bark,False,False)
    k=8; q=np.arange(k)*2*math.pi/k; rt=.013*h; V=np.concatenate([np.stack([x+rt*np.cos(q),y+rt*np.sin(q),q*0-.3],1),np.stack([x+rt*.3*np.cos(q),y+rt*.3*np.sin(q),q*0+h*.95],1)]); add('k',V,np.array([(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]),bark,True,False)
for x,y,h,w,c in((-12.2,17,8,1.7,0),(-15,22.5,9,1.5,1),(-17,27,9,2.3,0),(-19,34,10,2.4,0),(-17,39,11,1.9,1),(-14.5,43,10,2.2,0),(-8.5,48,8,2.0,0),(1.9,47,8,1.7,0),(-8.4,10.5,5,1.2,0)): tree(x,y,h,w,c)
for i in range(46): x=R.uniform(-60,60); tree(x,R.uniform(92,112),R.uniform(7,12),R.uniform(1.8,3.2),int(R.rand()<.5))
LM=os.environ.get('LAMPS')=='1'
# світло: низьке тепле сонце позаду ліворуч, блакитне небо
E_,az,el=8.2,math.radians(144),math.radians(17); L=bpy.data.lights.new('s','SUN'); L.energy=0 if LM else E_*float(os.environ.get('SUN','1')); L.angle=.016; L.color=(1.,.88,.70); lo=bpy.data.objects.new('s',L); sc.collection.objects.link(lo); lo.rotation_euler=mathutils.Vector((math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el))).to_track_quat('Z','Y').to_euler()
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']; tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); cr=nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.0; cr.color_ramp.elements[0].color=(.58,.76,.90,1); cr.color_ramp.elements[1].position=.55; cr.color_ramp.elements[1].color=(.27,.54,.90,1); nt.links.new(tc.outputs['Generated'],sp.inputs[0]); nt.links.new(sp.outputs[2],cr.inputs[0]); nt.links.new(cr.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=0 if LM else .80
if LM:   # плафон світить убік і вниз, кришка затуляє небо
    for x0,y0,z0 in LP:
        p=bpy.data.lights.new('p','POINT'); p.energy=6.5; p.shadow_soft_size=.035; o=bpy.data.objects.new('p',p); sc.collection.objects.link(o); o.location=(x0,y0,z0)
c=bpy.data.cameras.new('c'); c.sensor_width=36; c.lens=36*f/1344; c.shift_y=-(378-hor)/1344; co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; co.location=(0,0,cam); co.rotation_euler=(math.pi/2,0,0)
sc.render.engine='CYCLES'; cy=sc.cycles; cy.samples=SPP; cy.use_denoising=True; cy.max_bounces=4; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03; sc.view_settings.view_transform='Raw'; sc.render.resolution_x=PX; sc.render.resolution_y=PX*756//1344; sc.render.threads_mode='FIXED'; sc.render.threads=int(os.environ.get('THREADS','4'))
sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_depth='32'; sc.render.filepath=out+'.exr'; bpy.ops.render.render(write_still=True)
im=bpy.data.images.load(sc.render.filepath); im.colorspace_settings.name='Non-Color'; A=np.array(im.pixels[:],np.float32).reshape(im.size[1],im.size[0],-1)[::-1,:,:3]; lit=math.sin(el)*E_/math.pi*np.array([1,.88,.70])*.92+.72*np.array([.37,.62,.90]); np.save(out,(A/lit.mean()).astype(np.float16)); print('поле',A.shape,'світле',np.percentile(A[A.shape[0]//2:,:,1],[5,50,95]).round(3),'опорне',lit.round(3)); os.remove(out+'.exr')
