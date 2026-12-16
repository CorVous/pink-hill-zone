import bpy,sys,os,json,math,random
HERE=os.path.dirname(os.path.abspath(__file__));sys.argv=[sys.argv[0],'--','audit','1']
src=open(os.path.join(HERE,'shot.py')).read().split("if 'audit' in arg:")[0];exec(compile(src,'shot','exec'))
import numpy as np,mathutils
OLD=os.environ.get('PLAN')=='old';VIEW=os.environ.get('VIEW','air');PRE=os.environ.get('DRAFT')
P2=os.path.join(HERE,'..','plan2');T=json.load(open(P2+'/town.json'));P=json.load(open(P2+'/plan.json'))
HM=np.fromfile(P2+'/height.bin','<f4').reshape(1201,1201)
def ht(x,z):
    a=min(max(z+600,0),1199.);b=min(max(x+600,0),1199.);i,j=int(a),int(b);u,v=a-i,b-j
    return float((HM[i,j]*(1-v)+HM[i,j+1]*v)*(1-u)+(HM[i+1,j]*(1-v)+HM[i+1,j+1]*v)*u)
C0=tuple(float(v) for v in os.environ.get("C0","122,-212").split(","));R=float(os.environ.get('R',150))
PICK={0:'leaf',1:'shake',2:'rug',3:'rug',4:'shake',5:'leaf',6:'rug',7:'shake'}
lots=P['lots'] if OLD else T['put'];sheds=([o for L in P['lots'] for o in L['out']]+[o[:5] for o in P['shared']]) if OLD else T['sheds']
lanes=[(s['p'],s['w']) for s in P['streets']] if OLD else [(T['lanes'][k]['p'],T['lanes'][k]['w']) for k in('main','rope','pile','knot','spin')]
near=lambda x,z,r=R:math.hypot(x-C0[0],z-C0[1])<r
clear();n=0
for L in lots:
    if not near(L['x'],L['z']) or L['n'] in wonk.OUT:continue
    roofs.KIND='rug';was=set(bpy.data.objects);h=J['H'][L['n']-1];b=build(h,'hero');b.pz=1e9;b.flush(f"h{L['n']}_")
    rot=L['face']+math.pi/2;c=V(((b.lo.x+b.hi.x)/2,(b.lo.y+b.hi.y)/2,0));M=mathutils.Matrix.Translation((L['x'],L['z'],ht(L['x'],L['z'])))@mathutils.Matrix.Rotation(rot,4,'Z')@mathutils.Matrix.Translation(-c)
    for o in set(bpy.data.objects)-was:o.matrix_world=M
    n+=1
print('houses',n,flush=True)
g=H_(J['H'][0],'hero',J['Q'][0]);g.fit=False;g.pz=1e9;rn=random.Random(4)
st=1.5;ax=np.arange(C0[0]-260,C0[0]+261,st);az=np.arange(C0[1]-260,C0[1]+261,st)
g.grid([[(float(x),float(z),ht(x,z)) for x in ax] for z in az],('rug',))
for p,w in lanes:
    p=np.array(p,float);t=np.gradient(p,axis=0);t/=np.hypot(*t.T)[:,None]+1e-9;v=np.c_[-t[:,1],t[:,0]]
    idx=[i for i in range(len(p)) if near(*p[i],R+60)]
    for s0 in np.split(np.array(idx),np.where(np.diff(idx)>1)[0]+1) if idx else []:
        if len(s0)>2:g.grid([[(*map(float,p[i]+v[i]*f*w/2),ht(*(p[i]+v[i]*f*w/2))+(.07 if abs(f)<1 else -.1)) for f in np.linspace(-1,1,11)] for i in s0],C('9c7f6a'))
if not OLD:
    for x,z,r in T['sq']:
        if near(x,z):g.grid([[(x+q*math.cos(a),z+q*math.sin(a),ht(x+q*math.cos(a),z+q*math.sin(a))+(.09 if q<r else -.1)) for a in np.linspace(0,2*math.pi,60)] for q in np.linspace(.1,r,20)],C('a88a72'))
for o in sheds:
    x,z,w,d,t=o[:5]
    if not near(x,z):continue
    u=(math.cos(t),math.sin(t));v=(-u[1],u[0]);y=ht(x,z)-.3;q=lambda a,b,h:(x+u[0]*a*w/2+v[0]*b*d/2,z+u[1]*a*w/2+v[1]*b*d/2,y+h)
    g.poly([q(a,b,h) for h in(0,2.6) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],PLANK())
    g.poly([q(-1.1,-1.2,2.5),q(1.1,-1.2,2.5),q(1.1,1.2,2.5),q(-1.1,1.2,2.5),q(-1.1,0,3.9),q(1.1,0,3.9)],[(0,1,5,4),(2,3,4,5)],C('7a6a58' if OLD else '8a4a72'))
for l in open('D:/VRChat Worlds/PinkHillZone/Scene Backups/hill grove tools/data/groves.txt'):
    if not l.strip():continue
    x,z=map(float,l.split()[1:3])
    if not near(x,z,240):continue
    y=ht(x,z);t=rn.uniform(6,10);g.tube([(x,z,y-.3),(x+.3,z,y+t*.75)],[.28,.14],C('6a4f5c'),6)
    for j in range(12):g.ball(x+t*.3*math.sin(j*2.4)*rn.random()**.4,z+t*.3*math.cos(j*2.4),y+t*rn.uniform(.72,.95),t*rn.uniform(.1,.17),C(('c9688e','d98a68','8f9a76')[int(x)%3]),.55,n=8)
for L in lots:
    if near(L['x'],L['z'],90):
        for k in range(2):
            a=L['face']+rn.uniform(-.5,.5);r=rn.uniform(7,11);x,z=L['x']+r*math.cos(a),L['z']+r*math.sin(a);g.person(x,z,ht(x,z)+.15,'tgbwpr'[(L['n']+k)%6])
g.flush('g')
cd=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd);bpy.context.collection.objects.link(cam);S.camera=cam;cd.sensor_width=36;cd.clip_end=900
a=rad(float(os.environ.get('AZ','215')));D_=float(os.environ.get('DIST','85'));E_=float(os.environ.get('UP','38'));cd.lens=float(os.environ.get('LENS','34'))
tx,tz=[float(v) for v in os.environ.get('AIM','122,-212').split(',')];x,z=tx+D_*math.cos(a),tz+D_*math.sin(a);cam.location=(x,z,(ht(tx,tz) if VIEW=='air' else ht(x,z))+E_);lookat(cam,(tx,tz,ht(tx,tz)+(2 if VIEW=='air' else 3.5)))
sd=bpy.data.lights.new('s','SUN');sd.energy=2.7;sd.color=(1,.8,.58);sd.angle=rad(3);so=bpy.data.objects.new('s',sd);bpy.context.collection.objects.link(so);so.location=(-9,-5,8);lookat(so,(0,0,0))
S.view_layers[0].use_pass_mist=True;W.mist_settings.start=25 if VIEW!='air' else 120;W.mist_settings.depth=(230 if VIEW!='air' else 520);W.mist_settings.falloff='LINEAR'
S.use_nodes=True;nt=S.node_tree;nt.nodes.clear();rl=nt.nodes.new('CompositorNodeRLayers');mx=nt.nodes.new('CompositorNodeMixRGB');ml=nt.nodes.new('CompositorNodeMath');ml.operation='MULTIPLY';ml.inputs[1].default_value=.75;co=nt.nodes.new('CompositorNodeComposite')
nt.links.new(rl.outputs['Mist'],ml.inputs[0]);nt.links.new(ml.outputs[0],mx.inputs[0]);nt.links.new(rl.outputs['Image'],mx.inputs[1]);mx.inputs[2].default_value=lin('b9b3c4');nt.links.new(mx.outputs[0],co.inputs[0])
S.render.film_transparent=False;S.render.resolution_x,S.render.resolution_y=1600,1000;S.render.resolution_percentage=50 if PRE else 100;S.cycles.samples=16 if PRE else 64;S.render.image_settings.file_format='PNG'
S.render.filepath=os.path.join(HERE,'out',f"street_{'old' if OLD else 'new'}_{VIEW}{os.environ.get('TAG','')}.png");bpy.ops.render.render(write_still=True);print('DONE',S.render.filepath)
