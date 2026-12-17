import re,os
R=r"..\..\..\Assets\PinkHillZone\Rug"; O="var"; os.makedirs(O,exist_ok=True)
c=open(R+r"\RugCommon.cginc",encoding='utf-8-sig').read().replace('\r\n','\n')
def r(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a); return s.replace(a,b)
c=r(c,'PINKHILL_RUG_COMMON','PHZPROF_RUG_COMMON',2)
# exact: trail noise can't matter this far from the path's middle
c=r(c,'    [branch] if (trail.y > 0.001)\n    {\n        float2 w = rugPos','''#if defined(T_NOTRAIL)
    trail.y = 0;
#endif
#if defined(T_FAST)
    [branch] if (trail.y > 0.001 && trail.x < 3.4)
#else
    [branch] if (trail.y > 0.001)
#endif
    {
        float2 w = rugPos''')
c=r(c,'    float near = saturate((_DepthEnd - dist) / (_DepthEnd - _DepthStart));','''    float near = saturate((_DepthEnd - dist) / (_DepthEnd - _DepthStart));
#if defined(T_NONEAR)
    near = 0;
#endif''')
a=c.index('        float2 bdx = pdx * wide, bdy = pdy * wide;'); b=c.index('        col = lerp(col, weave, gone);\n    }')
blk=c[a:b]
blk=r(blk,'        float blend = 0.07 + 0.06 * soft;\n','')
c=c[:a]+'''        float blend = 0.07 + 0.06 * soft;
#if defined(T_FAST)
        // Where enough wool stands that no thread could show through, the backing isn't looked up at all.
        [branch] if (pile.r * 0.85 + 0.02 - bare < blend)
#endif
        {
'''+blk+'        col = lerp(col, weave, gone);\n        }\n    }'+c[b+len('        col = lerp(col, weave, gone);\n    }'):]
c=c.replace('    [branch] if (farMix > 0)\n','#if defined(T_NOBIG)\n    farMix = 0;\n#endif\n    [branch] if (farMix > 0)\n')
open(O+'/RugCommonT.cginc','w',encoding='utf8',newline='\n').write(c)
g=open(R+r"\RugGround.shader",encoding='utf-8-sig').read().replace('\r\n','\n')
for n,d in dict(Copy='',Fast='#define T_FAST',NoTrail='#define T_NOTRAIL',NoNear='#define T_NONEAR',NoBig='#define T_NOBIG',NoDepth='').items():
    s=r(g,'Shader "PinkHillZone/RugGround"','Shader "Hidden/PHZProf/Rug%s"'%n)
    s=r(s,'#include "Assets/PinkHillZone/Rug/RugCommon.cginc"',d+'\n    #include "Assets/_PerfTest/RugCommonT.cginc"')
    if n=='NoDepth':
        s=s.replace('half4 frag(v2f i, out float depth : SV_DepthLessEqual) : SV_Target\n            {','half4 frag(v2f i) : SV_Target\n            {\n                float depth;',1)
    open(O+'/Rug%s.shader'%n,'w',encoding='utf8',newline='\n').write(s)
print(os.listdir(O))
