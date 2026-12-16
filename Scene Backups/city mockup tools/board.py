import json
HEAD='''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>%s</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Young+Serif&amp;family=Figtree:wght@400;500;700&amp;display=swap">
<style>body{margin:0}a{color:#8fe0d8}a:hover{color:#ffffff}</style>
</helmet>
'''
TAIL='''
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{"$preview":{"width":%d,"height":%d}}'>
class Component extends DCLogic {
renderVals() { return {}; }
}
</script>
</body>
</html>
'''
SERIF="font-family:'Young Serif',Georgia,serif;font-weight:400;"
ROOT="box-sizing:border-box;background:#22173d;color:#f7e6d0;font-family:'Figtree','Segoe UI',sans-serif;"
def write(name,title,w,h,body):
    open('canvas/project/%s.dc.html'%name,'w',encoding='utf8',newline='\n').write(HEAD%title+f'<div style="width:{w}px;height:{h}px;{ROOT}{body}</div>'+TAIL%(w,h))
def index(boards,notes={}):
    json.dump({"v":3,"createdOnFiles":{"v":1,"at":"2026-12-15T22:00:00Z"},"title":"Pink Hill Zone city mockups","launch":{"view":"canvas","page":"city"},
      "pages":[{"id":"city","name":"The city"},{"id":"homes","name":"The 96 households"},{"id":"notes","name":"References"}],
      "boards":boards,"order":list(boards),"notes":notes,"designSystems":[]},open('canvas/project/canvas.json','w',encoding='utf8'),indent=1)
