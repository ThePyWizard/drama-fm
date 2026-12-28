"""python build.py: puts src/ together into docs/index.html (no packages needed)"""
import json,os,urllib.parse
os.chdir(os.path.dirname(os.path.abspath(__file__)))
j=lambda p:json.dumps(json.load(open(p,encoding='utf-8')),ensure_ascii=False,separators=(',',':'))
L=json.load(open('src/logo.json'));f=lambda v:f'{v:.1f}'
logo=f'<svg viewBox="{f(L["x"])} {f(L["y"])} {f(L["w"])} {f(L["h"])}" aria-hidden="true"><path class="eyes" fill-rule="evenodd" d="{L["eyes"]}"/><path class="word" d="{L["word"]}"/></svg>'
def eyes(dy): # same shape as the logo eyes, lids at dy
    return ''.join(f'M{c-202} {dy}H{c+202}A202 202 0 0 1 {c-202} {dy}ZM{c-8} {dy}A88 88 0 0 0 {c+168} {dy}Z' for c in (202,638))
icon=urllib.parse.quote(f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='-92 -319 1024 1024'><rect x='-92' y='-319' width='1024' height='1024' rx='230' fill='#140A10'/><path fill='#FFC928' fill-rule='evenodd' d='{eyes(92)}'/></svg>",safe=" ='/:")
load=open('src/loader.html',encoding='utf-8').read().replace('%EYES404%',eyes(202))
q=json.load(open('src/scenes.json',encoding='utf-8'))['room-9']['cues'][3:6]
talk=''.join(f"<p><small>{c['who']}</small>{c['text']}</p>" for c in q)
s=open('src/template.html',encoding='utf-8').read()
for a,b in {'%TALK%':talk,'%LOADER%':load,'%LOGO%':logo,'%ICON%':icon,'%SCENES%':j('src/scenes.json'),'%ART%':j('src/art.json')}.items(): s=s.replace(a,b)
open('docs/index.html','w',encoding='utf-8',newline='\n').write(s)
