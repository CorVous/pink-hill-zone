import bpy,sys,os,json,math,importlib,random,time
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
from reg import *
import kit,roofs,wonk
for q in range(8):
    if os.path.exists(os.path.join(HERE,f'd{q}.py')):importlib.import_module(f'd{q}')
from bpy_extras.object_utils import world_to_camera_view as wcv
J=json.load(open(os.path.join(HERE,'homes.json')))
arg=sys.argv[sys.argv.index('--')+1:];PRE='draft' in arg;ns=[int(a) for a in arg if a.isdigit()] or sorted(D)
VIEWS=[a for a in arg if a in('hero','cut','plan','sprite')] or ['hero','cut','plan','sprite']
S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=16 if PRE else 48;S.cycles.use_denoising=True;S.cycles.max_bounces=4;S.render.use_persistent_data=False
try:
    cp=bpy.context.preferences.addons['cycles'].preferences;cp.compute_device_type='OPTIX';cp.get_devices()
    for d in cp.devices:d.use=d.type=='OPTIX'
    S.cycles.device='GPU'
except Exception as e:print('cpu',e)
try:S.view_settings.view_transform='Standard'
except TypeError:pass
W=bpy.data.worlds.new('w');W.use_nodes=True;n=W.node_tree.nodes;l=W.node_tree.links;bg=next(x for x in n if x.type=='BACKGROUND')
co=n.new('ShaderNodeTexCoord');se=n.new('ShaderNodeSeparateXYZ');r=n.new('ShaderNodeValToRGB');e=r.color_ramp.elements
e[0].position=0;e[0].color=lin('f6cfc6');e[1].position=.5;e[1].color=lin('3a98a8');x=e.new(.07);x.color=lin('f7e6d0');x=e.new(.22);x.color=lin('84cac8')
l.new(co.outputs['Generated'],se.inputs[0]);l.new(se.outputs['Z'],r.inputs[0]);l.new(r.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=1.12;S.world=W
def clear():
    for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
    for c in (bpy.data.meshes,bpy.data.cameras,bpy.data.lights):
        for m in list(c):
            if m.users==0:c.remove(m)
def build(h,mode):
    b=wonk.make(h,mode,J['Q'][h['q']],D,H_);D[h['n']]['f'](b);R=b.rooms
    n=h['count'] if b.beds is None else b.beds;b.put=0
    for i in range(n if R else 0):
        x,y,z,rx,ry=R[i%len(R)];k=i//len(R);sc=max(.45,min(1,rx/1.15,ry/.8));b.put+=1
        z+=.62*(k//4)
        u,v=((-.38,.3),(.38,.3),(-.38,-.4),(.38,-.4))[k%4]
        b.bed(x+rx*u,y+ry*v,z+.02,'pgtrvseb'[(i+h['n'])%8],0 if rx>=ry else 90,sc*.62)
    for i,(x,y,z,rx,ry) in enumerate(R):
        S_=min(1,rx/1.5,ry/1.1)
        if S_<.45:continue
        b.box(x,y+ry*.78,z,rx*.7,.22,.75*S_,PLANK())
        for j in range(5):b.jar(x+(j/4-.5)*rx*.55,y+ry*.76,z+.76*S_,'tgrpc'[(i+j+h['n'])%5],.24*S_)
        b.lamp(x-rx*.1,y+ry*.2,z+1.85*S_,r=.12*S_);b.stool(x+rx*.75,y-.1,z,'gpt'[i%3])
        b.box(x,y-ry*.05,z+.01,rx*.8,ry*.5,.02,CLOTH('rbtgv'[(i+h['n'])%5]))
    if getattr(b,'bend',None):b.labels=[(t,tuple(b.bend(V(p)))) for t,p in b.labels]
    b.bend=None
    if mode=='cut' and b.edge is None:b.person(b.lo.x-.6,0,0,'g')
    return b
def surround(b,h,mode,cx,size):
    g=H_(h,'hero' if mode!='plan' else 'plan',b.Q);g.fit=False;g.pz=1e9;rn=g.r;f=b.edge
    if mode in('cut','sprite'):
        if mode=='cut' and f is None:g.box(cx,0,-.6,(b.hi.x-b.lo.x)+3,.06,.6,C('5d2d78'))
        if f is None or mode=='sprite':return g
    if f is None:
        g.poly([(cx-400,-200,0),(cx+400,-200,0),(cx+400,700,0),(cx-400,700,0)],[(0,1,2,3)],('rug',))
    else:
        wide=size if mode=='cut' else 130;rows=[[((lambda X_:(cx+X_,f+.8*sin(X_*.36)+a+o*sin(X_*.75),z+.4*o*sin(X_*.5)))(x*wide/20)) for x in [i/3 for i in range(-60,61)]] for a,z,o in ((120,0,0),(8,0,0),(1.2,0,0),(0,-.35,.1),(-.5,-1.4,.4),(.1,-3.2,.7),(.7,-5.5,.9),(.2,-8.5,1.2),(.9,-13,1.4))]
        g.grid(rows,('rug',));g.tube(rows[3],.2,ROPE('d96a91'),6,False)
        for i in range(-8,9):g.sheaf(cx+i*(wide if mode=='cut' else 30)/10+rn.random(),f+rn.uniform(-.2,.2),-.3,.7,n=6)
    if mode in('cut','sprite'):return g
    if mode=='hero':
        for i in range(100):
            x,y=cx+rn.uniform(-3,3.6)*size,rn.uniform(2.2,5.5)*size
            if i<70:
                t=rn.uniform(5,11);m=('far',('5f7f6c','6f8f74','8a7f78')[i%3])
                g.tube([(x,y,0),(x,y,t)],[.2,.03],('far','6a4f5c'),5,False)
                for j in range(11):
                    q=j/9;rr=t*.14*(1-q);zz=t*(.2+.8*q);g.poly([(x,y,zz+t*.07)]+[(x+rr*(1 if a%2 else .45)*sin(a*pi/7),y+rr*(1 if a%2 else .45)*cos(a*pi/7),zz-t*.07*(a%2)-t*.02) for a in range(14)],[(0,a+1,(a+1)%14+1) for a in range(14)],m)
            elif i<86:g.sheaf(x,y*.6,0,1.6,n=16)
            else:
                t=rn.uniform(5,8);g.tube([(x,y,0),(x+.4,y,t*.8)],[.3,.15],('far','6a4f5c'),5,False)
                for j in range(14):g.ball(x+.4+t*.36*sin(j*2.4)*rn.random()**.4,y+t*.3*cos(j*2.4),t*rn.uniform(.8,.95),t*rn.uniform(.1,.17),('far',('c9688e','d98a68')[i%2]),.45,n=7)
    for i in range(260):
        x,y=cx+rn.uniform(-1.6,1.9)*size,rn.uniform(b.lo.y-8,b.hi.y+7)
        if (f is not None and y<f+1.5) or (b.lo.x-.3<x<b.hi.x+.3 and b.lo.y-1<y<b.hi.y+.3):continue
        k=rn.uniform(.3,.75)*(1.6 if i%17==0 else 1);g.tuft((x,y,0),k*.6,('4f6f4a','7f9c5c'),roof=False,n=8);g.tuft((x,y,k*.2),k,('eaa3bf','f6cfdc','d982a8'),roof=False,n=14)
    if mode=='hero':
        gy=b.lo.y-.5
        for i,c in enumerate('tgbwpr'[h['n']%4:][:1+(h['count']>4)]):
            px=b.lo.x+(b.hi.x-b.lo.x)*(.78-.5*i)
            if f is not None:
                py,pz=f+2.2,0
                px=b.lo.x-1.2 if i else b.hi.x+1
            else:py,pz=gy-i*.6,0
            g.person(px,py,pz,c)
    return g
def lookat(o,t):o.rotation_euler=(V(t)-o.location).to_track_quat('-Z','Y').to_euler()
def corners(lo,hi):return [V((a,b,c)) for a in (lo.x,hi.x) for b in (lo.y,hi.y) for c in (lo.z,hi.z)]
if 'audit' in arg:
    for n_ in ns:
        h=J['H'][n_-1];b=build(h,'hero');print('BEDS',n_,h['count'],b.put,[round(b.hi[i]-b.lo[i],1) for i in range(3)],flush=True)
    sys.exit()
META={}
for n_ in ns:
    h=J['H'][n_-1];t0=time.time();meta={}
    for mode in VIEWS:
        clear();b=build(h,'cut' if mode=='cut' else 'plan' if mode=='plan' else 'hero')
        lo,hi=b.lo.copy(),b.hi.copy();cx=(lo.x+hi.x)/2;size=max(hi.x-lo.x,hi.z-lo.z,7);lift=min([r[2] for r in b.rooms] or [0])
        b.pz=(lift if b.plan_z is None else b.plan_z)+1.55;b.flush('h')
        g=surround(b,h,mode,cx,size);g.flush('g')
        cd=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd);bpy.context.collection.objects.link(cam);S.camera=cam
        sd=bpy.data.lights.new('s','SUN');sd.energy=3.5;sd.color=lin('ffd6a0')[:3];sd.color=(1,.8,.58);sd.angle=rad(3)
        so=bpy.data.objects.new('s',sd);bpy.context.collection.objects.link(so);so.location=(-3,-9,5) if mode=='cut' else (-9,-7,8) if mode!='plan' else (-4,-3,10);lookat(so,(0,0,0))
        pts=[p for (v,_,_,_) in b.M.values() for p in v];S.render.film_transparent=mode!='hero'
        S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA'
        if mode=='hero':
            rx,ry=1200,900;cd.lens=58;cd.sensor_width=36;cd.sensor_fit='HORIZONTAL';az=b.cam.get('az',22 if n_%2 else -20);el=b.cam.get('el',10)
            fw=V((-sin(rad(az))*cos(rad(el)),cos(rad(az))*cos(rad(el)),-sin(rad(el))));right=fw.cross(V((0,0,1))).normalized();up=right.cross(fw);tx,tz=18/58*.86,18/58*.75*.84
            # tightest camera that holds every point
            R0=max(p.dot(right)-tx*p.dot(fw) for p in pts);R1=max(-p.dot(right)-tx*p.dot(fw) for p in pts);U0=max(p.dot(up)-tz*p.dot(fw) for p in pts);U1=max(-p.dot(up)-tz*p.dot(fw) for p in pts)
            d=max((R0+R1)/(2*tx),(U0+U1)/(2*tz));cam.location=right*(R0-R1)/2+up*(U0-U1)/2-fw*d;lookat(cam,cam.location+fw)
            S.render.resolution_x,S.render.resolution_y=rx,ry
        else:
            cd.type='ORTHO';cd.clip_end=500
            if mode=='plan':
                P_=[p for p in pts if p.z<=b.pz] or pts;a,c=[min(p[i] for p in P_) for i in (0,1)],[max(p[i] for p in P_) for i in (0,1)]
                cam.location=((a[0]+c[0])/2,(a[1]+c[1])/2,27);cam.rotation_euler=(0,0,0);w,hh=c[0]-a[0]+1,c[1]-a[1]+1;rx,ry=600,460
            else:
                z0=min(lo.z,-.6 if mode=='cut' else 0);ctr=V((cx,0,(z0+hi.z)/2));cam.location=ctr+V((0,-27,.8 if mode=='cut' else 1.3));lookat(cam,ctr)
                w,hh=hi.x-lo.x+1,hi.z-z0+1;rx,ry=(600,460) if mode=='cut' else (440,440)
            cd.ortho_scale=max(w,hh*rx/ry)
            meta[mode]=dict(ppm=rx/cd.ortho_scale)
            if mode=='sprite':meta[mode].update(base=ry/2+(hi.z+z0)/2*meta[mode]['ppm'])
            S.render.resolution_x,S.render.resolution_y=rx,ry
        S.render.resolution_percentage=100;bpy.context.view_layer.update()
        if mode=='hero':
            meta['labels']=[(t,[c for c in wcv(S,cam,V(p))[:2]]) for t,p in b.labels]
            meta.update(dim=[hi.x-lo.x,hi.y-lo.y,hi.z-min(0,lo.z)],low=lo.z,rooms=len(b.rooms))
        S.render.filepath=os.path.join(HERE,'out',f"{n_}_{mode}_{os.environ.get('TAG') or os.environ.get('ROOF','now') or 'now'}.png");bpy.ops.render.render(write_still=True)
    meta.update({k:D[n_][k] for k in ('form','why','inside')})
    p=os.path.join(HERE,'out',f'{n_}.json')
    old=json.load(open(p)) if os.path.exists(p) else {}
    old.update(meta);json.dump(old,open(p,'w'))
    print('HOUSE',n_,round(time.time()-t0,1),'s',flush=True)
