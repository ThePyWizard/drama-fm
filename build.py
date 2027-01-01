"""python build.py: puts src/ together into docs/index.html, docs/stories/*.html and docs/watch/*.html (no packages needed)"""
import html,json,os,re,shutil,sys,urllib.parse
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
shared={'%BASE%':read('src/base.css'),'%LOGO%':logo,'%ICON%':icon}

# one page per story
def episode(i,e): return f'''<li id="ep{i+1}"><span class="num">{i+1}</span><span><b>{e[0]}</b><span class="blurb">{e[1]}</span></span></li>'''
os.makedirs('docs/stories',exist_ok=True)
page=read('src/story.html')
for s in stories:
    sc=scenes[s['id']]
    write(f"docs/stories/{s['id']}.html",page,{'%ID%':s['id'],'%TITLE%':s['title'],'%GENRE%':s['genre'],'%PREMISE%':s['premise'],'%SYNOPSIS%':''.join(f'<p>{p}</p>' for p in s['synopsis']),
     '%EPISODES%':''.join(episode(i,e) for i,e in enumerate(s['episodes'])),'%CUES%':dump(sc['cues']),'%DUR%':str(sc['dur']),**shared})

# "--preview" builds a private copy of the whole site in preview/site, with the files in preview/media laid over it
preview='--preview' in sys.argv;out='docs'
if preview:
    out='preview/site'
    shutil.rmtree(out,ignore_errors=True);shutil.copytree('docs',out)
    if os.path.isdir('preview/media'): shutil.copytree('preview/media',out,dirs_exist_ok=True)

# video series: one player page each, from src/series.json. An episode shows as "Coming soon" until its video file is there.
shutil.rmtree(out+'/watch',ignore_errors=True)
def here(path): return os.path.isfile(f'{out}/{path}')
def need(path,s):
    if not here(path): sys.exit(f"{s['id']}: {out}/{path} doesn't exist")
    return path
series=json.loads(read('src/series.json'))
for s in series:
    if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*',s['id']): sys.exit(f"{s['id']}: use only small letters, numbers and dashes in an id")
    eps=[]
    for n,e in enumerate(s['episodes'],1):
        src=e.get('src')
        if src and n>s['free']: sys.exit(f"{s['id']}: episode {n} isn't free, but everything in docs/ is public. Remove its src.")
        need(e['cover'],s)
        e['out']=bool(src) and here(src)
        if src and not e['out']: print(f"{s['id']}: episode {n} shows as coming soon, because {out}/{src} isn't there yet")
        eps.append({'title':e['title'],'src':'../'+src if e['out'] else None,'captions':'../'+need(e['captions'],s) if e['out'] and e.get('captions') else None})
    need(s['cover'],s);need(s['poster'],s);s['live']=s['episodes'][0]['out']
    if not s['live']: continue
    os.makedirs(out+'/watch',exist_ok=True)
    write(f"{out}/watch/{s['id']}.html",read('src/watch.html'),{'%TITLE%':html.escape(s['title']),'%PREMISE%':html.escape(s['premise']),'%POSTER%':'../'+s['poster'],
     '%SERIES%':dump({'id':s['id'],'title':s['title'],'episodes':eps}).replace('<','\\u003c'),**shared})

# home page: leads with the first series in the list, then a row of covers for each of the others
s=series[0];t=html.escape(s['title']);teaser=s.get('teaser')
def tile(n,e,s=s):
    t=html.escape(s['title'])
    link=f"watch/{s['id']}.html#ep{n}" if e['out'] else '#join'
    status='Watch free' if e['out'] else 'Coming soon'
    return f"""<li><a href="{link}" aria-label="{t}, episode {n}: {html.escape(e['title'])}. {'Watch free' if e['out'] else 'Coming soon, get an email when it’s out'}"><span class="pic"><img src="{e['cover']}" alt="" width="720" height="1280" loading="lazy"></span><span class="{'free' if e['out'] else 'soon'}">{status}</span></a></li>"""
def tiles(s): return ''.join(tile(n,e,s) for n,e in enumerate(s['episodes'],1))
def row(s): return f"""
<section id="{s['id']}"><div class="wrap"><div class="tale"><h2>{html.escape(s['title'])}</h2><p>{html.escape(s['premise'])}</p></div><ol class="hall" tabindex="0" aria-label="{html.escape(s['title'])} episodes">{tiles(s)}</ol></div></section>
"""
def step(n,e): return f"<p><i>{n}</i>{html.escape(e['title'])}<em{' class=free' if n<=s['free'] else ''}>{'Free' if n<=s['free'] else 'Coming soon'}</em></p>"
write(out+'/index.html',read('src/template.html'),{
 '%WATCH%':f"watch/{s['id']}.html" if s['live'] else '#join','%WATCHLABEL%':'Watch episode 1' if s['live'] else 'Tell me when it’s out',
 '%TEASER%':f'<video class="loop" id="film" src="{teaser}" muted loop playsinline preload="none" aria-hidden="true" tabindex="-1"></video><button class="still" id="still" type="button"><svg viewBox="0 0 22 22" aria-hidden="true"><use href="#pa"/></svg></button>' if teaser and here(teaser) else '',
 '%TITLE%':t,'%SGENRE%':html.escape(s['genre']),'%PREMISE%':html.escape(s['premise']),'%POSTER%':s['poster'],'%PLAYICON%':'<svg viewBox="0 0 22 22" aria-hidden="true"><use href="#pl"/></svg>' if s['live'] else '','%FINE%':'The first three episodes are free. No app and no account needed.' if s['live'] else 'Coming soon. The first three episodes will be free.','%COVER%':s['cover'],
 '%TILES%':tiles(s),'%MORE%':''.join(map(row,series[1:])),'%STEPS%':''.join(step(n,e) for n,e in enumerate(s['episodes'][:4],1)),
 '%LOADER%':load,'%STORIES%':dump([[x[k] for k in ('id','title','genre','premise')] for x in stories]),**shared})
