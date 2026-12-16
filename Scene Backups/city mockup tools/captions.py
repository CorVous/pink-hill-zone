for f,a,b in (('View-city','and the three looms the city takes in.','and the three looms the city takes in. Houses are drawn about twice life size so they read.'),
('Street-night',"A lit door means somebody is home, and the door cloth glows with that household's colours.","A lit door means somebody is home."),
('Rim-section','One house from each quarter, left to right.','Houses from all eight quarters, left to right.')):
    p=f'canvas/project/{f}.dc.html';s=open(p,encoding='utf8').read();assert s.count(a)==1,f
    open(p,'w',encoding='utf8',newline='\n').write(s.replace(a,b))
