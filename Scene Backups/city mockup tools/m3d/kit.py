# Throwaway mockup kit, written from scratch. Runs only in a background Blender.
import bpy, math, random, os
from mathutils import Vector as V, Matrix
from math import sin, cos, pi, radians as rad
HERE=os.path.dirname(os.path.abspath(__file__))
COL=dict(t='2f9d98',g='d6a032',p='d96a91',c='e7d2ad',b='2c3d94',r='a5362f',w='f1eadc',k='241a33',v='69438f',n='7c4a33',e='6f9152',o='d9692c',s='8fb8d2',i='4452a6',d='4a2b3c',a='b08458',q='9c8f86',u='c98f6c',m='8f5f72',l='ffc36b')
def lin(c):
    h=COL.get(c,c)
    return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
THATCH=dict(muhly=(0,('8a3f69','c26a92','eaa3bf')),fir=(8,('4b6653','7f9c78','a98f55')),blade=(9,('2f5149','547a66','8a8a55')),leaf=(10,('5c6f52','92a27a','c5c79c')),skein=(11,('a5763a','d1a24c','7d3e70')),pile=(0,('a3356f','d6699c','6f3484')),gold=(3,('9a7436','d6b05c','e8cf8c'),'c9a052'),dark=(9,('3d3347','625a66','8d8270')))
MATS={}
def mat(key):
    if key in MATS: return MATS[key]
    kind,*a=key;m=bpy.data.materials.new(str(key)[:60]);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links
    b=next(x for x in n if x.type=='BSDF_PRINCIPLED');b.inputs['Roughness'].default_value=.88;b.inputs['Specular IOR Level'].default_value=.2
    if kind=='c': b.inputs['Base Color'].default_value=lin(a[0])
    elif kind=='e':
        b.inputs['Base Color'].default_value=(0,0,0,1);b.inputs['Emission Color'].default_value=lin(a[0]);b.inputs['Emission Strength'].default_value=a[1]
    elif kind=='x':
        name,tint,scale=a;uv=n.new('ShaderNodeUVMap');mp=n.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(scale,scale,scale)
        t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(os.path.join(HERE,'tex',name+'.png'),check_existing=True)
        l.new(uv.outputs[0],mp.inputs[0]);l.new(mp.outputs[0],t.inputs[0])
        mx=n.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';s=[i for i in mx.inputs if i.type=='RGBA'];mx.inputs[0].default_value=1
        k=(9.5 if name in('Plant4','Plant5') else 6.2) if tint!='ffffff' else 2.6;s[1].default_value=tuple(k*v for v in lin(tint)[:3])+(1,)
        l.new(t.outputs[0],s[0]);l.new(next(o for o in mx.outputs if o.type=='RGBA'),b.inputs['Base Color'])
        p=os.path.join(HERE,'tex',name+'_N.png')
        if os.path.exists(p):
            i=n.new('ShaderNodeTexImage');i.image=bpy.data.images.load(p,check_existing=True);i.image.colorspace_settings.name='Non-Color'
            q=n.new('ShaderNodeNormalMap');l.new(mp.outputs[0],i.inputs[0]);l.new(i.outputs[0],q.inputs[1]);l.new(q.outputs[0],b.inputs['Normal'])
    elif kind=='rug':
        co=n.new('ShaderNodeTexCoord');z=n.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=.17;z.inputs['Detail'].default_value=1
        r=n.new('ShaderNodeValToRGB');r.color_ramp.interpolation='CONSTANT';el=r.color_ramp.elements
        cs='7b3a8c a8417c c7588f 5d2d78 d9789f b04a80 8e3f86 c7588f a8417c e08fae 5d2d78 b04a80'.split()
        if a:cs='3a2f63 4a4f86 2c3d66 5d4a86 2a2a50 5a7aa0 3f3a78 4a4f86 2f5f7a 6a5a96 2a2a50 4a4f86'.split()
        el[0].position=.25;el[0].color=lin(cs[0]);el[1].position=.75;el[1].color=lin(cs[-1])
        for i,c in enumerate(cs[1:-1]): e=el.new(.31+i*.04);e.color=lin(c)
        f=n.new('ShaderNodeTexNoise');f.inputs['Scale'].default_value=14;u=n.new('ShaderNodeBump');u.inputs['Strength'].default_value=.9;u.inputs['Distance'].default_value=.12
        l.new(co.outputs['Object'],z.inputs[0]);l.new(z.outputs[0],r.inputs[0]);l.new(r.outputs[0],b.inputs['Base Color']);l.new(co.outputs['Object'],f.inputs[0]);l.new(f.outputs[0],u.inputs['Height']);l.new(u.outputs[0],b.inputs['Normal'])
    elif kind=='water':
        b.inputs['Base Color'].default_value=lin(a[0]);b.inputs['Roughness'].default_value=.06;b.inputs['Specular IOR Level'].default_value=.8
    if kind in('rug','far'):
        if kind=='far':b.inputs['Base Color'].default_value=lin(a[0])
        out=next(x for x in n if x.type=='OUTPUT_MATERIAL');cd=n.new('ShaderNodeCameraData');mr=n.new('ShaderNodeMapRange');mr.inputs[1].default_value=30;mr.inputs[2].default_value=160;mr.inputs[4].default_value=.93
        em=n.new('ShaderNodeEmission');em.inputs[0].default_value=lin('eec5c4');ms=n.new('ShaderNodeMixShader')
        l.new(cd.outputs['View Distance'],mr.inputs[0]);l.new(mr.outputs[0],ms.inputs[0]);l.new(b.outputs[0],ms.inputs[1]);l.new(em.outputs[0],ms.inputs[2]);l.new(ms.outputs[0],out.inputs['Surface'])
    MATS[key]=m;return m
C=lambda c:('c',c)
X=lambda t,tint='ffffff',s=.5:('x',t,COL.get(tint,tint),s)
GLOW=('e','f0964a',1.25);WATER=lambda c='t':('water',c)
BARK=lambda t='n':X('Cord0',t,.7)
ROOT=lambda t='7c5040':X('Plant6',t,.7)
ROPE=lambda t='b08458':X('Cord7',t,1.2)
PLANK=lambda t='a27554':X('Cord5',t,.45)
WICK=lambda t='b98a60':X('Plant1',t,.55)
SPLIT=lambda t='b98a60':X('Plant2',t,.6)
REED=lambda t='c3a070':X('Plant3',t,.6)
CLOTH=lambda t='c':X('Plant4',t,.8)
WOOL=lambda t='w':X('Plant5',t,.9)

def smooth(pts,k=4):
    p=[V(x) for x in pts]
    if len(p)<3:return p
    o=[]
    for i in range(len(p)-1):
        a,b,c,d=p[max(i-1,0)],p[i],p[i+1],p[min(i+2,len(p)-1)]
        for j in range(k):
            t=j/k;o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o+[p[-1]]

class B:
    """one building. mode: hero, cut, plan"""
    def __init__(s,h,mode,q):
        s.h,s.mode,s.Q=h,mode,q;s.r=random.Random(h['n']);s.M={};s.lo=V((9e9,)*3);s.hi=-s.lo;s.labels=[];s.rooms=[];s.plan_z=None;s.beds=None;s.edge=None;s.cam={};s.plane=None;s.fit=True
    def poly(s,pts,faces,m,uv=None,smooth=False,shell=None,roof=False):
        pts=[V(p) for p in pts]
        if s.fit:
            for p in pts:
                for i in range(3):
                    s.lo[i]=min(s.lo[i],p[i]);s.hi[i]=max(s.hi[i],p[i])
        key=(m,bool(shell is not None),bool(roof));d=s.M.setdefault(key,[[],[],[],[]]);off=len(d[0]);d[0]+=pts
        for f in faces:
            c=sum((pts[i] for i in f),V())/len(f)
            if s.mode=='cut' and shell is not None and c.y<shell-.02:continue
            d[1].append([off+i for i in f]);d[3].append((smooth,c.z,roof))
            if uv: d[2]+= [uv[i] for i in f]
            else:
                n=(pts[f[1]]-pts[f[0]]).cross(pts[f[-1]]-pts[f[0]]);ax=max(range(3),key=lambda i:abs(n[i]));u,w=[i for i in range(3) if i!=ax]
                d[2]+=[(pts[i][u],pts[i][w]) for i in f]
    def grid(s,rows,m,closed=False,shell=None,roof=False,smooth=True):
        nu=len(rows[0]);pts=[];uv=[];v=0
        for j,r in enumerate(rows):
            if j:v+=max((V(r[i])-V(rows[j-1][i])).length for i in range(0,nu,max(1,nu//6)))
            u=0
            for i in range(nu+(1 if closed else 0)):
                if i:u+=(V(r[i%nu])-V(r[i-1])).length
                pts.append(r[i%nu]);uv.append((u,v))
        w=nu+(1 if closed else 0)
        s.poly(pts,[(j*w+i,j*w+i+1,(j+1)*w+i+1,(j+1)*w+i) for j in range(len(rows)-1) for i in range(w-1)],m,uv,smooth,shell,roof)
    def tube(s,pts,r,m,n=8,bend=True,shell=None,roof=False,wobble=0.):
        p=smooth(pts) if bend else [V(x) for x in pts];k=len(p);R=r if isinstance(r,(list,tuple)) else [r,r];rows=[];pn=None
        for i,q in enumerate(p):
            t=(p[min(i+1,k-1)]-p[max(i-1,0)]).normalized()
            if pn is None:pn=t.cross(V((0,0,1)) if abs(t.z)<.9 else V((1,0,0))).normalized()
            pn=(pn-t*pn.dot(t)).normalized();bn=t.cross(pn);f=i/max(k-1,1)*(len(R)-1);a=min(int(f),len(R)-2);rr=R[a]+(R[a+1]-R[a])*(f-a)
            rows.append([q+(pn*cos(g*2*pi/n)+bn*sin(g*2*pi/n))*rr*(1+wobble*sin(g*2.4+i*.8)) for g in range(n)])
        s.grid(rows,m,True,shell,roof)
        return p
    def bound(s,pts,r,cols='gpb',every=1.5,m=None,shell=None):
        """a cord bundle with dyed bindings"""
        p=s.tube(pts,r,m or ROPE(),9,shell=shell);d=every*.5;i=0
        for a,b in zip(p,p[1:]):
            L=(b-a).length
            while d<L and L>1e-4:
                c=a.lerp(b,d/L);t=(b-a).normalized();s.tube([c-t*.11,c+t*.11],r*1.2,C(cols[i%len(cols)]),9,False,shell);d+=every;i+=1
            d-=L
    def box(s,x,y,z,w,d,h,m,rot=0,shell=None,roof=False):
        c,si=cos(rad(rot)),sin(rad(rot));p=[]
        for zz in (z,z+h):
            for a,b in ((-1,-1),(1,-1),(1,1),(-1,1)):
                u,v=a*w/2,b*d/2;p.append((x+u*c-v*si,y+u*si+v*c,zz))
        F=[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0)]
        for f in F:
            pts=[p[i] for i in f];o=[(0,0),(math.dist(pts[0],pts[1]),0),(math.dist(pts[0],pts[1]),math.dist(pts[1],pts[2])),(0,math.dist(pts[1],pts[2]))]
            s.poly(pts,[(0,1,2,3)],m,o,False,shell,roof)
    def rev(s,x,y,z,prof,m,sy=1,n=32,shell=None,roof=False,ox=0,oy=0,arc=(0,360)):
        zs=[p[1] for p in prof];top=max(map(abs,zs)) or 1;full=arc[1]-arc[0]>=360
        rows=[[(x+ox*dz/top+r*sin(a),y+oy*dz/top-r*sy*cos(a),z+dz) for a in [rad(arc[0]+(arc[1]-arc[0])*i/n) for i in range(n if full else n+1)]] for r,dz in prof]
        s.grid(rows,m,full,shell,roof)
    def disc(s,x,y,z,r,m,sy=1,n=28,roof=False,shell=None):
        s.poly([(x+r*sin(i*2*pi/n),y-r*sy*cos(i*2*pi/n),z) for i in range(n)],[list(range(n))],m,None,False,shell,roof)
    def ball(s,x,y,z,r,m,sz=1,n=12,shell=None,roof=False,sy=1):
        s.rev(x,y,z,[(max(.001,r*sin(pi*i/7)),-r*sz*cos(pi*i/7)) for i in range(8)],m,sy,n,shell,roof)
    def lab(s,text,x,y,z): s.labels.append((text,(x,y,z)))

    def flush(s,name):
        for j,((m,sh,rf),(v,f,uv,info)) in enumerate(s.M.items()):
            keep=[i for i,(sm,z,r) in enumerate(info) if not (s.mode=='plan' and (r or z>s.pz))]
            if not keep:continue
            luv=[];k=0;starts=[]
            for ff in f:starts.append(k);k+=len(ff)
            for i in keep:luv+=uv[starts[i]:starts[i]+len(f[i])]
            me=bpy.data.meshes.new(f'{name}{j}');me.from_pydata(v,[],[f[i] for i in keep]);me.materials.append(mat(m))
            me.polygons.foreach_set('use_smooth',[info[i][0] for i in keep]);u=me.uv_layers.new(name='UVMap');u.data.foreach_set('uv',[c for p in luv for c in p])
            me.update();ob=bpy.data.objects.new(me.name,me);bpy.context.collection.objects.link(ob)
