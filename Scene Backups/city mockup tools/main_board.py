from board import *
Q=[('#79c7c0','A','The Drip','Bath houses, water nets, kitchens and the sick house, grown as root-lattice rooms beside the fog'),
('#e3b75c','B','Ropewalks','Long houses of bundled cord, where the Bundle Hall\'s rope is twisted down the lanes'),
('#e79bb0','C','The Pile','Homes under lifted rug: nurseries, elders, gardens, and the place the dead are tufted back in'),
('#f3e3c8','D','The Knot','Net-roofed market, school and moot, where every warp street is tied to a weft'),
('#b9d7e8','E','Dye Steps','Vats and drying galleries stepping down to the Hoop Loom'),
('#f0ede6','F','Spindle Rows','Tall yarn-wound houses that spin by day and tell the time by their shadows'),
('#d9604f','G','The Selvedge','Menders who live on the hem and in its folds, and argue over how far the island should grow'),
('#5766b8','H','Cloud Landing','Stilt nests, net lofts and hoists of the families who fish cloud from the Pier Loom')]
rows=''.join(f'''<div style="display:flex;gap:16px;align-items:flex-start"><div style="flex:none;width:40px;height:40px;border-radius:20px;background:{c};color:{'#ffffff' if k=='H' else '#22173d'};display:flex;align-items:center;justify-content:center;font-weight:700;font-size:20px">{k}</div><div style="display:flex;flex-direction:column;gap:2px"><div style="{SERIF}font-size:25px">{n}</div><div style="font-size:18px;line-height:1.35;color:#d9c8d8">{d}</div></div></div>''' for c,k,n,d in Q)
facts=''.join(f'''<div style="display:flex;flex-direction:column;gap:2px"><div style="{SERIF}font-size:38px;color:#e3b75c">{a}</div><div style="font-size:17px;color:#d9c8d8">{b}</div></div>''' for a,b in (('34.3 ha','one third of the island\'s 102.9 ha'),('96','households, each with a story'),('8','quarters, each with its own trade'),('About 750','roofs, with sheds, stalls and halls')))
write('Main','Thrum, the city on the island',2160,1440,f'''display:flex;gap:56px;padding:60px">
<img src="/_blob/f42a628e941ef575f475bd6b81a408e8" alt="Plan of the city over the south-east third of the real island, north up" style="flex:none;width:1320px;height:1320px;object-fit:cover">
<div style="flex:1;display:flex;flex-direction:column;gap:26px">
<div style="display:flex;flex-direction:column;gap:10px"><h1 style="{SERIF}margin:0;font-size:88px;line-height:1">Thrum</h1><div style="font-size:20px;line-height:1.4;color:#8fe0d8">A working name. Thrums are the warp ends left on a loom when the finished cloth is cut away.</div></div>
<p style="margin:0;font-size:22px;line-height:1.45">When the first cloth was cut from the Giant Loom Banyan, its leftover threads had nowhere to go, so they knotted themselves into a town. The city is still woven like cloth: warp streets run from the fog column out to the looms, and weft lanes cross them along the hills. Every crossing is a knot where people meet.</p>
<div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px 24px">{facts}</div>
<div style="display:flex;flex-direction:column;gap:13px">{rows}</div>
</div>''')
index({"Main.dc.html":dict(x=0,y=0,w=2160,h=1440,page='city',title='The city on the real island')})
