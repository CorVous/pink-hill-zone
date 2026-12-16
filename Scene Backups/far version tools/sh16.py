import shutil
G='D:/VRChat Worlds/PinkHillZone/Assets/PinkHillZone/Forest/Game/'
f=G+'ForestImpostor.shader';s=open('D:/VRChat Worlds/PinkHillZone/Scene Backups/2026-12-16 before LODs matched/ForestImpostor.shader',newline='').read();crlf='\r\n' in s;s=s.replace('\r\n','\n')
def r(a,b,c=1):
    global s
    assert s.count(a)==c,(s.count(a),a);s=s.replace(a,b)
r('''// Textures: 4 x 2 grid of views, view 0 bottom left. Colour (RGB) coverage (A), and object-space normals.
''','''// Textures: 4 x 2 grid of views, view 0 bottom left. Colour (RGB) coverage (A), and object-space normals with depth in A:
// how far in front of the trunk's axis that pixel is, 0.5 = level with it, 1 = the picture's half width nearer.
// The depth turns a view from the side to the viewer's own direction, so a tree doesn't jump from one view to the next.
''')
r('"Views: object-space normals"','"Views: object-space normals (RGB) depth (A)"')
r('''                views = Around(d.xy, 8);
                float4 m0''','''                float around = frac(atan2(d.x, d.y) / 6.2831853 + 1) * 16;
                views = Around(d.xy, 16);
                float4 m0''')
r('''                float both = v.uv.x > 0.5 ? max(x0, x1) : min(x0, x1);
                at.x = views.z <= 0 ? x0 : (views.z >= 1 ? x1 : both);
''','''                // The tree's outline from between the two directions is never wider than this.
                float turn = saturate(around - views.x);
                at.x = (x0 * sin((1 - turn) * 0.39269908) + x1 * sin(turn * 0.39269908)) * 1.41421356;
                views.x += min(turn, 0.999);    // Views() needs how far round the viewer is
''')
r('''            float view = noise < views.z ? views.y : views.x;
            above = view > 7.5;
            if (above) view -= 8;
''','''            float turn = frac(views.x);
            bool next = noise < views.z;
            float view = next ? views.y : floor(views.x);
            above = view > 7.5;
            if (above) view -= 8;
''')
r('''            uv = (cell + clamp(b ? local.zw : local.xy, 0.002, 0.998)) * size;
        }''','''            float2 at = b ? local.zw : local.xy;
            UNITY_BRANCH if (!above)
            {
                // Find the part of the picture that lands here once the tree is turned from the view's direction to the viewer's.
                float sn, cs;
                sincos((turn - next) * 0.39269908, sn, cs);
                float across = at.x * 2 - 1, x = across;
                for (int i = 0; i < 2; i++)
                {
                    float depth = tex2Dgrad(_NormalTex, (cell + clamp(float2(x * 0.5 + 0.5, at.y), 0.002, 0.998)) * size, dx, dy).a * 2 - 1;
                    x = (across - depth * sn) / cs;
                }
                at.x = x * 0.5 + 0.5;
            }
            uv = (cell + clamp(at, 0.002, 0.998)) * size;
        }''')

r('shows the nearest of\n// 24 baked views','shows the nearest of\n// 32 baked views')
r('The views are 8 from the side, 8 from','The views are 16 from the side, 8 from')
r('View n looks at the tree from the direction (sin, cos)(n x 45 degrees)','View n looks at the tree from the direction (sin, cos)(n x 22.5 degrees)')
r('Textures: 4 x 2 grid of views','Textures: 4 x 4 grid of views')
r('views from above are a 4 x 4 grid','views from above are another 4 x 4 grid')
r("UV1 and UV2 = this edge's distance from the trunk axis (m) in views 0-3 and 4-7.","UV1 and UV2 = this edge's distance from the trunk axis (m) seen from every 45 degrees round, 0-3 and 4-7.")
r('Around(d.xy, 8) + float3(8, 8, 0)','Around(d.xy, 8) + float3(16, 16, 0)')
r('Around(d.xy, 7) + float3(16, 16, 0)','Around(d.xy, 7) + float3(24, 24, 0)')
r('float3(23, 23, 0)','float3(31, 31, 0)')
r('above = view > 7.5;\n            if (above) view -= 8;','above = view > 15.5;\n            if (above) view -= 16;')
r('float2 size = float2(0.25, above ? 0.25 : 0.5);','const float size = 0.25;')
# outline: the mesh keeps its eight directions, 45 degrees apart
a=s.index('                float around =');b=s.index('                #ifdef _MERGED\n                at.y',a)
s=s[:a]+'''                // The outline from between two of the mesh's eight directions is never wider than this.
                float around = frac(atan2(d.x, d.y) / 6.2831853 + 1) * 8;
                float e0 = min(floor(around), 7), e1 = e0 > 6.5 ? 0 : e0 + 1, turn = saturate(around - e0);
                float x0 = dot(float4(fmod(e0, 4) == float4(0, 1, 2, 3)), e0 < 3.5 ? v.edgeA : v.edgeB);
                float x1 = dot(float4(fmod(e1, 4) == float4(0, 1, 2, 3)), e1 < 3.5 ? v.edgeA : v.edgeB);
                at.x = (x0 * sin((1 - turn) * 0.78539816) + x1 * sin(turn * 0.78539816)) * 1.41421356;

                views = Around(d.xy, 16);
                views.x += min(frac(around * 2), 0.999);    // Views() needs how far round the viewer is
'''+s[b:]
r("""            float a = frac(atan2(d.x, d.y) / 6.2831853 + 1) * n;
            float v0 = min(floor(a), n - 1);
""","""            float a = HowFarRound(d) * n;
            float v0 = min(floor(a), n - 1);
""")
r("frac(atan2(d.x, d.y) / 6.2831853 + 1) * 8","HowFarRound(d.xy) * 8")
r("""        // The two views either side of""","""        // The viewer's direction round the tree, 0 to just under 1. Never 1, which would pick a view that isn't there.
        float HowFarRound(float2 d)
        {
            float a = atan2(d.x, d.y) / 6.2831853;
            a += a < 0 ? 1 : 0;
            return a < 0.999999 ? a : 0;
        }

        // The two views either side of""")
open(f,'w',newline='').write(s.replace('\n','\r\n') if crlf else s)
import glob,sys
if len(sys.argv)>1:
    for p in glob.glob('out/*.png'):shutil.copy(p,G+'Textures/')
