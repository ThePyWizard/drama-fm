"""python build.py: puts src/ together into docs/index.html and docs/stories/*.html (no packages needed)"""
import json,os,urllib.parse
os.chdir(os.path.dirname(os.path.abspath(__file__)))
j=lambda p:json.dumps(json.load(open(p,encoding='utf-8')),ensure_ascii=False,separators=(',',':'))
L=json.load(open('src/logo.json'));f=lambda v:f'{v:.1f}'
logo=f'<svg viewBox="{f(L["x"])} {f(L["y"])} {f(L["w"])} {f(L["h"])}" aria-hidden="true"><path class="eyes" fill-rule="evenodd" d="{L["eyes"]}"/><path class="word" d="{L["word"]}"/></svg>'
def eyes(dy): # same shape as the logo eyes, lids at dy
    return ''.join(f'M{c-202} {dy}H{c+202}A202 202 0 0 1 {c-202} {dy}ZM{c-8} {dy}A88 88 0 0 0 {c+168} {dy}Z' for c in (202,638))
icon=urllib.parse.quote(f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='-92 -319 1024 1024'><rect x='-92' y='-319' width='1024' height='1024' rx='230' fill='#140A10'/><path fill='#FFC928' fill-rule='evenodd' d='{eyes(92)}'/></svg>",safe=" ='/:")
load=open('src/loader.html',encoding='utf-8').read().replace('%EYES404%',eyes(202))
read=lambda p:open(p,encoding='utf-8').read()
def write(p,s,parts):
    for a,b in parts.items(): s=s.replace(a,b)
    open(p,'w',encoding='utf-8',newline='\n').write(s)
dump=lambda v:json.dumps(v,ensure_ascii=False,separators=(',',':'))
scenes=json.loads(read('src/scenes.json'));stories=json.loads(read('src/stories.json'))
FREE=3 # episodes at the start of every story that cost nothing
shared={'%BASE%':read('src/base.css'),'%LOGO%':logo,'%ICON%':icon}

# home page
talk=''.join(f"<p><small>{c['who']}</small>{c['text']}</p>" for c in scenes['room-9']['cues'][3:6])
crop=['30%','52%','48%','46%','84%'] # which part of each Room 9 picture to keep when narrow
room9=next(s for s in stories if s['id']=='room-9')
ep=[[t,n,int(i<FREE),crop[i]] for i,(t,n,_) in enumerate(room9['episodes'])]
write('docs/index.html',read('src/template.html'),{'%TALK%':talk,'%LOADER%':load,'%SCENES%':j('src/scenes.json'),'%ART%':j('src/art.json'),'%EP%':dump(ep),
 '%STORIES%':dump([[s[k] for k in ('id','title','genre','moods','premise')] for s in stories]),**shared})

# one page per story
def episode(i,e,s):
    title,length,blurb=e;n=i+1;free=i<FREE;d=scenes[s['id']]['dur']
    if n==1: panel=f'''<div class="cap"><p class="who" id="who">Episode 1</p><p class="line" id="line">Hear how it starts.</p></div><button class="btn" id="play" type="button"><svg viewBox="0 0 22 22" aria-hidden="true"><use href="#pl"/></svg><span>Hear the opening</span></button><div class="seek"><span id="now">0:00</span><input type="range" id="seek" min="0" max="{d}" step="0.1" value="0" aria-label="Position in the scene"><span>{int(d//60)}:{int(d%60):02}</span></div>'''
    else: panel=f'''<p class="note">Episode {n} isn’t out yet. {"It will be free to hear when Drama FM launches." if free else "You’ll be able to unlock it when Drama FM launches."}</p><a class="btn" href="../index.html#join">Get early access</a>'''
    return f'''<details id="ep{n}"{" open" if n==1 else ""}><summary><span class="num">{n}</span><span><b>{title}</b><span class="blurb">{blurb}</span></span><span class="len">{length}<em{' class="free"' if free else ''}>{"Free" if free else "Unlock"}</em></span><svg class="chev" viewBox="0 0 18 18" aria-hidden="true"><path d="m3 6 6 6 6-6"/></svg></summary><div class="panel">{panel}</div></details>'''
os.makedirs('docs/stories',exist_ok=True)
page=read('src/story.html')
for s in stories:
    sc=scenes[s['id']]
    write(f"docs/stories/{s['id']}.html",page,{'%ID%':s['id'],'%TITLE%':s['title'],'%GENRE%':s['genre'],'%PREMISE%':s['premise'],'%SYNOPSIS%':''.join(f'<p>{p}</p>' for p in s['synopsis']),
     '%EPISODES%':''.join(episode(i,e,s) for i,e in enumerate(s['episodes'])),'%CUES%':dump(sc['cues']),'%DUR%':str(sc['dur']),**shared})
