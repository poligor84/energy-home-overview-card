"""Зимовий кущ: гілки ростуть рекурсивно, сніг осідає зверху на воксельній сітці, рендер у Blender (Cycles).
Види: bare — голий із тонким снігом, twig — голий засніжений, leaf — вічнозелений, fir — хвойний, grass — пучок трави, reed — окремі сухі стебла.
Запуск: python3 bush.py <вид> <зерно> <нахил камери, °> <куди.npz> [ширина, px] [семпли]
У файлі: rgba (кущ, помножений на прозорість, лінійне світло), sh (тінь на снігу, 1 — без тіні), foot (x,y основи, px), ppu (px на одиницю)."""
import sys,os,math,tempfile,numpy as np,bpy
from scipy.ndimage import gaussian_filter as gf, zoom
from skimage.measure import marching_cubes
kind,seed,elev,out=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),sys.argv[4]; PX=int(sys.argv[5]) if len(sys.argv)>5 else 700; SPP=int(sys.argv[6]) if len(sys.argv)>6 else 48
R=np.random.RandomState(seed); un=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
CF=dict(twig=dict(stems=34,th=70,len=.60,kids=(7,6,5),rat=(.52,.50,.48),ang=(.55,.6,.65),r=.0085,up=.10),
        bare=dict(stems=17,th=74,len=.74,kids=(6,5,5),rat=(.56,.52,.50),ang=(.55,.6,.65),r=.0105,up=.07),
        reed=dict(stems=15,th=30,len=.72,kids=(3,2,0),rat=(.24,.35,.4),ang=(.5,.6,.5),r=.0036,up=.02),
        leaf=dict(stems=46,th=88,len=.46,kids=(7,6,4),rat=(.46,.45,.42),ang=(.7,.75,.8),r=.007,up=.05),
        grass=dict(stems=150,th=34,len=.62,kids=(0,0,0),rat=(.4,.4,.4),ang=(.5,.5,.5),r=.0042,up=-.05),
        fir =dict(stems=30,th=86,len=.64,kids=(9,6,3),rat=(.40,.38,.40),ang=(.75,.7,.6),r=.007,up=.02))[kind]
# ---- гілки: ламані з радіусами
P=[]   # (точки n×3, радіус на початку, радіус у кінці, рівень)
def grow(p,d,L,r,lv):
    n=[8,7,6,5][lv]; pts=[p]; 
    for i in range(n-1): d=un(d+R.normal(0,[.10,.14,.17,.2][lv],3)+np.array([0,0,CF['up']*(1 if lv<2 else .5)])); pts.append(pts[-1]+d*L/(n-1))
    pts=np.array(pts); pts[:,2]=np.maximum(pts[:,2],.012); P.append((pts,r,r*.45,lv))
    if lv==3 or kind=='grass' or (kind=='reed' and lv==2): return
    k=max(2,int(CF['kids'][lv]*R.uniform(.75,1.3)))
    for t in np.linspace(.28 if lv==0 else .18,1,k):
        f=t*(n-1); i=min(int(f),n-2); q=pts[i]+(pts[i+1]-pts[i])*(f-i); a=un(pts[i+1]-pts[i]); s=un(np.cross(a,R.normal(0,1,3))); g=CF['ang'][lv]*R.uniform(.7,1.3) if t<.97 else .15
        grow(q,un(a*math.cos(g)+s*math.sin(g)),L*CF['rat'][lv]*R.uniform(.7,1.25)*(1.15-.4*t),r*.58,lv+1)
for i in range(CF['stems']):
    th=math.radians(CF['th'])*math.sqrt((i+.5)/CF['stems']); ph=i*2.39996+R.uniform(-.3,.3); b=np.array([math.cos(ph),math.sin(ph),0])*.16*R.uniform(.2,1)
    grow(b,np.array([math.sin(th)*math.cos(ph),math.sin(th)*math.sin(ph),math.cos(th)]),CF['len']*R.uniform(.8,1.15),CF['r'],0)
# ---- сітка гілок (трикутні трубки)
V=[];F=[];n0=0; S_=[]
for pts,r0,r1,lv in P:
    n=len(pts); t=un(np.gradient(pts,axis=0)); u=un(np.cross(t,[.31,.47,.83])); w=np.cross(t,u); r=np.linspace(r0,r1,n)[:,None]; k=4 if lv<2 else 3
    for j in range(k): a=2*math.pi*j/k; V.append(pts+r*(math.cos(a)*u+math.sin(a)*w))
    for j in range(k):
        a=np.arange(n-1)+n0+j*n; b=np.arange(n-1)+n0+((j+1)%k)*n; F.append(np.stack([a,a+1,b+1,b],1))
    n0+=k*n; m=max(2,int(np.linalg.norm(np.diff(pts,axis=0),axis=1).sum()/.004)); x=np.linspace(0,n-1,m); S_.append(np.stack([np.interp(x,np.arange(n),pts[:,c]) for c in range(3)],1))
V=np.concatenate(V);F=np.concatenate(F);S_=np.concatenate(S_)
# ---- листя або хвоя
LV=LF=None
if kind in('leaf','fir'):
    c=[];d=[]
    for pts,_,_,lv in P:
        if lv<2: continue
        m=(5 if kind=='leaf' else 16)*(1 if lv==3 else 2); x=R.uniform(.1,1,m)*(len(pts)-1); i=np.minimum(x.astype(int),len(pts)-2); a=pts[i+1]-pts[i]; c.append(pts[i]+a*(x-i)[:,None]); d.append(un(a))
    c=np.concatenate(c);d=np.concatenate(d);N=len(c); s=un(np.cross(d,R.normal(0,1,(N,3))))
    if kind=='leaf': ax=un(d*.6+s*.9+[0,0,.25]); ln=R.uniform(.022,.040,N)[:,None]; wd=ln*.30; nr=un(np.cross(ax,np.cross([0,0,1.],ax))+R.normal(0,.35,(N,3)))
    else: ax=un(d*.9+s*.55); ln=R.uniform(.020,.034,N)[:,None]; wd=ln*.05; nr=un(R.normal(0,1,(N,3)))
    sd=un(np.cross(ax,nr)); LV=np.stack([c,c+ax*ln*.5+sd*wd,c+ax*ln,c+ax*ln*.5-sd*wd],1).reshape(-1,3); LF=np.arange(4*N).reshape(-1,4); S_=np.concatenate([S_,c+ax*ln*.3,c+ax*ln*.6,c+ax*ln*.9])
# ---- сніг: осідає згори, товстіше на щільних місцях і під відкритим небом
lo=np.array([S_[:,0].min(),S_[:,1].min(),0])-.06; hi=S_.max(0)+.10; vx=max((hi-lo).max()/250,.0052); D=np.ceil((hi-lo)/vx).astype(int)
I=((S_-lo)/vx).astype(int); occ=np.zeros(D,np.float32); occ[I[:,0],I[:,1],I[:,2]]=1
den=gf(occ,2.2); nz=zoom(R.rand(*(D//9+2)),9.2,order=1)[:D[0],:D[1],:D[2]].astype(np.float32); sol=(den>(.13 if kind=='bare' else .085 if kind in('twig','grass','reed') else .14)+.10*(nz-.5)).astype(np.float32)
cov=np.cumsum(gf(np.maximum(occ*.5,sol),(3,3,0))[:,:,::-1],2)[:,:,::-1]*vx; sky=np.exp(-np.maximum(cov-.02,0)*(7 if kind in('twig','grass','bare','reed') else 13))
AM=dict(bare=.42,reed=.3,twig=.62,leaf=.88,fir=.92,grass=.5)[kind]*R.uniform(.85,1.15); Sn=np.zeros(D,np.float32); U=lambda a,k:np.concatenate([np.zeros_like(a[:,:,:k]),a[:,:,:-k]],2) if k else a
for a,T,mx in((occ,(1.1+2.4*nz)*sky**.8*AM**.6+(.2 if kind!='bare' else .0),5),(sol,(1.6+(9. if kind not in('grass','reed','bare') else 3.)*nz*gf(sol,(4,4,1))**.7)*sky**1.1*AM-.3,11)):
    top=a*(1-np.concatenate([a[:,:,1:],np.zeros_like(a[:,:,:1])],2))*np.maximum(T,0)
    for k in range(mx): Sn=np.maximum(Sn,np.clip(U(top,k)-k,0,1))
Sn=gf(Sn,(1.05,1.05,.85)); v,f,_,_=marching_cubes(np.pad(Sn,1),min(.27,float(Sn.max())*.5)); SV=(v-1)*vx+lo+vx*.5; SF=f[:,::-1]
print(kind,seed,'гілок',len(P),'сітка',tuple(D),'сніг',len(SF))
# ---- сцена
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def mesh(n,V,F,smooth=True):
    m=bpy.data.meshes.new(n); m.from_pydata(V.tolist(),[],F.tolist()); m.polygons.foreach_set('use_smooth',[smooth]*len(m.polygons)); m.update(); o=bpy.data.objects.new(n,m); sc.collection.objects.link(o); return o
def mat(n,col,rough=.8,**k):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough
    for a,v in k.items(): b.inputs[a.replace('_',' ')].default_value=v
    return m,b
snow,bs=mat('snow',(.90,.93,.97),.55,Subsurface_Weight=.35,Subsurface_Scale=.03); bs.inputs['Subsurface Radius'].default_value=(.6,.8,1.)
nt=snow.node_tree; no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=55; no.inputs['Detail'].default_value=5; bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.01; nt.links.new(no.outputs['Fac'],bp.inputs['Height']); nt.links.new(bp.outputs['Normal'],bs.inputs['Normal'])
def frost(m,b,col,amt):   # іній: світліший верхній бік
    nt=m.node_tree; g=nt.nodes.new('ShaderNodeNewGeometry'); s=nt.nodes.new('ShaderNodeSeparateXYZ'); r=nt.nodes.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value=-.2; r.inputs['From Max'].default_value=1.; r.inputs['To Max'].default_value=amt
    x=nt.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.inputs[6].default_value=(*col,1); x.inputs[7].default_value=(.80,.85,.92,1); nt.links.new(g.outputs['Normal'],s.inputs[0]); nt.links.new(s.outputs[2],r.inputs['Value']); nt.links.new(r.outputs[0],x.inputs[0]); nt.links.new(x.outputs[2],b.inputs['Base Color'])
bark,bb=mat('bark',(.11,.075,.055),.85); frost(bark,bb,(.11,.075,.055) if kind=='twig' else (.060,.040,.030) if kind=='bare' else (.46,.33,.16) if kind in('grass','reed') else (.06,.045,.035),dict(twig=.55,bare=.34,reed=.62,grass=.42).get(kind,.30))
B=[mesh('br',V,F)]; B[0].data.materials.append(bark)
if LV is not None:
    gc=(.035,.055,.026) if kind=='leaf' else (.030,.052,.036); leaf,bl=mat('leaf',gc,.55); frost(leaf,bl,gc,.34); o=mesh('lf',LV,LF,False); o.data.materials.append(leaf); B.append(o)
o=mesh('sn',SV,SF); o.data.materials.append(snow); B.append(o)
n=300; X,Y=np.meshgrid(np.linspace(-7,7,n),np.linspace(-7,14,n)); q=R.uniform(0,6,4); rad=np.hypot(X,Y); Z=.075*np.exp(-(rad/.42)**2)*(1+.35*np.sin(5*np.arctan2(Y,X)+q[0]))+.018*np.exp(-(rad/1.3)**2)*np.sin(X*5+q[1])*np.sin(Y*6+q[2]); idx=np.arange(n*n).reshape(n,n)
gr=mesh('ground',np.stack([X,Y,Z],-1).reshape(-1,3),np.stack([idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]],-1).reshape(-1,4)); gr.data.materials.append(snow)
# світло як на знімку: сонце позаду ліворуч, блакитне небо
L=bpy.data.lights.new('sun','SUN'); L.energy=5.2; L.angle=.035; L.color=(1.,.91,.78); lo_=bpy.data.objects.new('sun',L); sc.collection.objects.link(lo_); az,el=math.radians(144),math.radians(23); import mathutils
lo_.rotation_euler=mathutils.Vector((math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el))).to_track_quat('Z','Y').to_euler()
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.60,.74,1.,1); w.node_tree.nodes['Background'].inputs[1].default_value=.78
# камера
e=math.radians(elev); H_=S_[:,2].max()+.05; span=max(np.ptp(S_[:,0])*1.12+.10,(H_*math.cos(e)+np.ptp(S_[:,1])*math.sin(e))*1.12); WW=span*1.75; cx=(S_[:,0].min()+S_[:,0].max())/2+.25*span; cz=H_*.42
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=WW; co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; co.location=(cx,-8*math.cos(e),cz+8*math.sin(e)); co.rotation_euler=(math.pi/2-e,0,0)
sc.render.engine='CYCLES'; cy=sc.cycles; cy.samples=SPP; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.max_bounces=6; cy.diffuse_bounces=4; cy.seed=seed; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03; sc.render.film_transparent=True; sc.view_settings.view_transform='Raw'; sc.render.threads_mode='FIXED'; sc.render.threads=int(os.environ.get('THREADS','4'))
sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_mode='RGBA'; sc.render.image_settings.color_depth='32'; T=tempfile.mkdtemp()
def ren(name,w,spp):
    sc.render.resolution_x=w; sc.render.resolution_y=int(w*.78); cy.samples=spp; sc.render.filepath=f'{T}/{name}.exr'; bpy.ops.render.render(write_still=True); im=bpy.data.images.load(sc.render.filepath); im.colorspace_settings.name='Non-Color'; a=np.array(im.pixels[:],np.float32).reshape(im.size[1],im.size[0],4)[::-1]; return a.copy()
gr.is_holdout=True; A=ren('a',PX,SPP); gr.is_holdout=False
for o in B: o.visible_camera=False
G1=ren('b',PX//2,24)
for o in B: o.hide_render=True
G0=ren('c',PX//2,24)
ratio=np.clip(G1[...,:3]/np.maximum(G0[...,:3],1e-3),0,1.2); ppu=PX/WW; fy=A.shape[0]/2+cz*math.cos(e)*ppu
np.savez_compressed(out,rgba=A.astype(np.float16),sh=ratio.astype(np.float16),foot=np.array([PX/2-cx*ppu,fy]),ppu=ppu,ground=np.median(G0[...,:3].reshape(-1,3),0))
