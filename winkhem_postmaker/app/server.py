#!/usr/bin/env python3
# Webserver (poort 8080): uploadpagina + start + status + resultaten. Geen uploadlimiet: bestanden worden direct naar schijf gestreamd.
import os, json, re, subprocess, threading, time, mimetypes, shutil
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import unquote, urlparse, parse_qs
HERE=os.path.dirname(os.path.abspath(__file__)); BASIS=os.environ.get('WINKHEM_DIR','/userdata/wedstrijd'); INBOX=BASIS+'/inbox'; UIT=BASIS+'/uitvoer'
os.makedirs(INBOX,exist_ok=True); os.makedirs(UIT,exist_ok=True)
bezig={'naam':None}; cbezig={'naam':None}
PROMPT=open(HERE+'/claude_prompt.md').read()
_cpu={'tot':0,'idle':0,'pct':0.0}
def systeem():
    v=list(map(int,open('/proc/stat').readline().split()[1:])); idle=v[3]+v[4]; tot=sum(v)
    if tot-_cpu['tot']>0: _cpu['pct']=round(100*(1-(idle-_cpu['idle'])/(tot-_cpu['tot'])),1)
    _cpu['tot'],_cpu['idle']=tot,idle
    mem={}
    for l in open('/proc/meminfo'):
        k,x=l.split(':'); mem[k]=int(x.split()[0])
    t,a=mem['MemTotal'],mem['MemAvailable']; r={'cpu':_cpu['pct'],'ram':round(100*(1-a/t),1),'ram_gb':round((t-a)/1048576,2),'ram_totaal_gb':round(t/1048576,1)}
    try: r['temp']=round(int(open('/sys/class/thermal/thermal_zone0/temp').read())/1000,1)
    except Exception: pass
    return r
def stat(naam,tekst,pct,nieuw=False):
    os.makedirs(f'{UIT}/{naam}',exist_ok=True); fp=f'{UIT}/{naam}/status.json'
    try: oud={} if nieuw else json.load(open(fp))
    except Exception: oud={}
    log=oud.get('log',[])
    if not log or log[-1]['t']!=tekst: log.append({'t':tekst,'tijd':time.time()})
    json.dump({'tekst':tekst,'pct':pct,'tijd':time.time(),'begin':oud.get('begin',time.time()),'log':log[-60:]},open(fp,'w'))
MODEL='claude-sonnet-5-5'; CONTEXT=200000; CHAT={}
def kort(x,n=400):
    if isinstance(x,list): x=' '.join(b.get('text','[afbeelding]') if isinstance(b,dict) else str(b) for b in x)
    x=str(x); return x if len(x)<=n else x[:n]+' ...'
def verwerk(naam,regel):
    try: e=json.loads(regel)
    except Exception: return
    c=CHAT[naam]; t=e.get('type')
    if t=='assistant':
        m=e.get('message',{}); u=m.get('usage',{})
        c['in']+=u.get('input_tokens',0); c['uit']+=u.get('output_tokens',0); c['cache']+=u.get('cache_read_input_tokens',0)+u.get('cache_creation_input_tokens',0)
        c['ctx']=u.get('input_tokens',0)+u.get('cache_read_input_tokens',0)+u.get('cache_creation_input_tokens',0)
        for b in m.get('content',[]):
            if b.get('type')=='text' and b.get('text','').strip(): c['ev'].append({'r':'claude','t':b['text']})
            elif b.get('type')=='tool_use': c['ev'].append({'r':'tool','t':b.get('name','')+' '+kort(json.dumps(b.get('input',{}),ensure_ascii=False),300)})
    elif t=='user':
        for b in (e.get('message',{}).get('content') or []):
            if isinstance(b,dict) and b.get('type')=='tool_result': c['ev'].append({'r':'res','t':kort(b.get('content',''),300)})
    elif t=='result':
        c['kosten']=e.get('total_cost_usd'); c['klaar']=True
def chatstand(naam,van):
    c=CHAT.get(naam)
    if not c:
        try: c=json.load(open(f'{UIT}/{naam}/chat.json'))
        except Exception: return {'ev':[],'n':0,'in':0,'uit':0,'cache':0,'ctx':0,'pct':0,'klaar':False}
    return {'ev':c['ev'][van:],'n':len(c['ev']),'in':c['in'],'uit':c['uit'],'cache':c['cache'],'ctx':c['ctx'],'pct':round(100*c['ctx']/CONTEXT,1),'klaar':c.get('klaar',False),'kosten':c.get('kosten'),'model':MODEL}
def opties():
    try: return json.load(open('/data/options.json'))
    except Exception: return {}
def claude_start(naam,meta):
    tok=(opties().get('claude_token') or '').strip()
    if not tok: return 'Geen Claude-token ingesteld in de add-on (Configuratie). Gebruik de snelle versie.'
    if cbezig['naam'] or bezig['naam']: return 'Er is al een post bezig.'
    cbezig['naam']=naam
    def st(t,p): stat(naam,t,p)
    def w():
        try:
            stat(naam,'Claude bekijkt de foto\'s en video\'s en kiest de beste',3,nieuw=True)
            env=dict(os.environ); env['ANTHROPIC_API_KEY' if tok.startswith('sk-ant-api') else 'CLAUDE_CODE_OAUTH_TOKEN']=tok
            pr=PROMPT.format(naam=naam,uit=meta.get('uit',''),score=meta.get('score',''))
            CHAT[naam]={'ev':[],'in':0,'uit':0,'cache':0,'ctx':0}
            p=subprocess.Popen(['claude','-p',pr,'--model',MODEL,'--output-format','stream-json','--verbose','--allowedTools','Read','Bash(curl:*)','--max-turns','60'],cwd=BASIS,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
            t0=time.time()
            for regel in p.stdout:
                verwerk(naam,regel)
                if time.time()-t0>2400: p.kill(); break
            p.wait()
            try: json.dump(CHAT[naam],open(f'{UIT}/{naam}/chat.json','w'))
            except Exception: pass
            if not bezig['naam'] and p.returncode:
                letste=[x['t'] for x in CHAT[naam]['ev'][-2:]]; st('Claude kon geen keuze doorgeven: '+' | '.join(letste)[-250:],-1)
        except Exception as e: st('Fout: '+str(e)[:250],-1)
        finally: cbezig['naam']=None
    threading.Thread(target=w,daemon=True).start(); return None
def veilig(s): return re.sub(r'[^A-Za-z0-9._ -]','_',s)[:120].strip('. ') or 'bestand'
def start(naam,meta):
    if bezig['naam']: return False
    bezig['naam']=naam; meta['naam']=naam; stat(naam,'Claude heeft gekozen, bouwen gestart' if cbezig['naam']==naam else 'Wordt gestart',8 if cbezig['naam']==naam else 1,nieuw=(cbezig['naam']!=naam))
    def w():
        try:
            os.makedirs(f'{UIT}/{naam}',exist_ok=True)
            r=subprocess.run(['python3',HERE+'/maakpost.py',f'{INBOX}/{naam}',json.dumps(meta)],capture_output=True,text=True)
            if r.returncode: json.dump({'tekst':'Fout: '+r.stderr[-300:],'pct':-1,'tijd':time.time()},open(f'{UIT}/{naam}/status.json','w'))
        finally: bezig['naam']=None
    threading.Thread(target=w,daemon=True).start(); return True
def status(naam):
    try: s=json.load(open(f'{UIT}/{naam}/status.json')); s['bezig']=naam in (bezig['naam'],cbezig['naam']); s['nu']=time.time(); return s
    except Exception: return {'tekst':'nog niet gestart','pct':0,'bezig':False}
def videolijst(naam):
    """Video's in de inboxmap met duur en door geluid gevonden aanvalsmomenten (per map onthouden)."""
    import maakpost as M
    d=f'{INBOX}/{naam}'; cache=f'{d}/_pieken.json'
    try: c=json.load(open(cache))
    except Exception: c={}
    uit=[]
    for v in sorted(f for f in os.listdir(d) if f.lower().endswith(('.mp4','.mov','.m4v'))) if os.path.isdir(d) else []:
        if v not in c:
            try: dur=M.duur(f'{d}/{v}'); pk=[{'t':round(t,1),'sterkte':round(r,1)} for t,r in sorted(M.pieken(f'{d}/{v}')) if 1.0<t<dur-0.8]
            except Exception: dur,pk=0,[]
            c[v]={'duur':round(dur,1),'momenten':pk}
        uit.append(dict(c[v],video=v))
    json.dump(c,open(cache,'w'))
    return uit
VERSIE=open(HERE+'/versie.txt').read().strip()
PAGINA=open(HERE+'/pagina.html').read().replace('__VERSIE__',VERSIE)
VOORBEELD=open(HERE+'/voorbeeld.html').read()
SUBPAGINAS={'/'+n:open(f'{HERE}/{n}.html').read().replace('__VERSIE__',VERSIE) for n in ('opstelling','aankondiging','uitslag','meetrainen')}
DATA=BASIS+'/data'; os.makedirs(DATA,exist_ok=True)
DATANAMEN={'teams':[],'opstellingen':{}}   # wat de app bewaart en de beginwaarde
class H(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def send(self,code,body,ct='application/json'):
        b=body if isinstance(body,bytes) else body.encode(); self.send_response(code); self.send_header('Content-Type',ct); self.send_header('Content-Length',str(len(b))); self.send_header('Access-Control-Allow-Origin','*'); self.send_header('Cache-Control','no-store'); self.end_headers(); self.wfile.write(b)
    def bestand(self,f,dl=None):
        size=os.path.getsize(f); a,b,code=0,size-1,200; r=re.match(r'bytes=(\d*)-(\d*)',self.headers.get('Range') or '')
        if r and (r.group(1) or r.group(2)):
            if r.group(1): a=int(r.group(1)); b=min(int(r.group(2)),size-1) if r.group(2) else size-1
            else: a=max(0,size-int(r.group(2)))
            if a>b or a>=size: self.send_response(416); self.send_header('Content-Range',f'bytes */{size}'); self.end_headers(); return
            code=206
        self.send_response(code); self.send_header('Content-Type',mimetypes.guess_type(f)[0] or 'application/octet-stream'); self.send_header('Accept-Ranges','bytes'); self.send_header('Content-Length',str(b-a+1))
        if code==206: self.send_header('Content-Range',f'bytes {a}-{b}/{size}')
        if dl: self.send_header('Content-Disposition',f'attachment; filename="{dl}"')
        self.end_headers()
        try:
            with open(f,'rb') as fh:
                fh.seek(a); n=b-a+1
                while n>0:
                    x=fh.read(min(1<<20,n))
                    if not x: break
                    self.wfile.write(x); n-=len(x)
        except (BrokenPipeError,ConnectionResetError): pass
    def do_OPTIONS(self):
        self.send_response(204); [self.send_header(k,v) for k,v in (('Access-Control-Allow-Origin','*'),('Access-Control-Allow-Methods','GET,PUT,POST'),('Access-Control-Allow-Headers','*'))]; self.end_headers()
    def do_GET(self):
        p=unquote(urlparse(self.path).path)
        if p=='/': return self.send(200,PAGINA,'text/html; charset=utf-8')
        if p=='/api/wedstrijden':
            return self.send(200,json.dumps(sorted(d for d in os.listdir(UIT) if os.path.isdir(f'{UIT}/{d}'))))
        m=re.match(r'^/api/status/([^/]+)$',p)
        if m: return self.send(200,json.dumps(status(m.group(1))))
        if p=='/api/status':  # voor Home Assistant: laatste wedstrijd
            ds=sorted((d for d in os.listdir(UIT)),key=lambda d:os.path.getmtime(f'{UIT}/{d}'),reverse=True)
            s=status(ds[0]) if ds else {'tekst':'geen','pct':0,'bezig':False}; s['naam']=ds[0] if ds else ''
            s['klaar']=s.get('pct')==100; return self.send(200,json.dumps(s))
        m=re.match(r'^/(uit|bron)/([^/]+)/([^/]+)$',p)
        if m and not m.group(2).startswith('.') and not m.group(3).startswith('.'):
            f=f"{UIT if m.group(1)=='uit' else INBOX}/{m.group(2)}/{m.group(3)}"
            if os.path.isfile(f): return self.bestand(f,m.group(3) if 'dl=1' in urlparse(self.path).query else None)
        if re.match(r'^/voorbeeld/[^/]+$',p): return self.send(200,VOORBEELD,'text/html; charset=utf-8')
        if p.rstrip('/') in SUBPAGINAS: return self.send(200,SUBPAGINAS[p.rstrip('/')],'text/html; charset=utf-8')
        m=re.match(r'^/static/([a-z0-9_]+\.(css|js))$',p)
        if m and os.path.isfile(f'{HERE}/static/{m.group(1)}'):
            return self.send(200,open(f'{HERE}/static/{m.group(1)}','rb').read(),'text/css' if m.group(2)=='css' else 'application/javascript')
        m=re.match(r'^/api/data/([a-z]+)$',p)
        if m and m.group(1) in DATANAMEN:
            try: return self.send(200,open(f'{DATA}/{m.group(1)}.json').read())
            except Exception: return self.send(200,json.dumps(DATANAMEN[m.group(1)]))
        m=re.match(r'^/api/videos/([^/]+)$',p)
        if m: return self.send(200,json.dumps(videolijst(veilig(m.group(1)))))
        m=re.match(r'^/api/beeld/([^/]+)/([^/]+)$',p)
        if m:
            try: t=max(0.0,float((parse_qs(urlparse(self.path).query).get('t') or ['0'])[0]))
            except ValueError: t=0.0
            raw=subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.2f}','-i',f'{INBOX}/{veilig(m.group(1))}/{veilig(m.group(2))}','-frames:v','1','-vf','scale=270:-2','-f','image2pipe','-vcodec','mjpeg','-'],capture_output=True).stdout
            return self.send(200 if raw else 404,raw or b'','image/jpeg')
        if p=='/api/systeem': return self.send(200,json.dumps(systeem()))
        m=re.match(r'^/assets/([A-Za-z0-9_.-]+\.(png|ttf))$',p)
        if m and os.path.isfile(f'{HERE}/assets/{m.group(1)}'):
            return self.send(200,open(f'{HERE}/assets/{m.group(1)}','rb').read(),'image/png' if m.group(2)=='png' else 'font/ttf')
        m=re.match(r'^/api/chat/([^/]+)$',p)
        if m:
            q=urlparse(self.path).query; van=int(q.split('van=')[1]) if 'van=' in q else 0
            return self.send(200,json.dumps(chatstand(m.group(1),van)))
        m=re.match(r'^/api/zip/([^/]+)$',p)
        if m:
            import zipfile
            d=f'{UIT}/{m.group(1)}'; z=f'{d}/_alles.zip'
            if not os.path.isdir(d): return self.send(404,'{}')
            with zipfile.ZipFile(z,'w',zipfile.ZIP_STORED) as zf:
                for fn in sorted(os.listdir(d)):
                    if fn.endswith(('.jpg','.mp4','.txt')): zf.write(f'{d}/{fn}',fn)
            self.send_response(200); self.send_header('Content-Type','application/zip'); self.send_header('Content-Length',str(os.path.getsize(z))); self.send_header('Content-Disposition',f'attachment; filename="Winkhem-{m.group(1)}.zip"'); self.end_headers()
            with open(z,'rb') as fh: shutil.copyfileobj(fh,self.wfile)
            return
        m=re.match(r'^/api/lijst/([^/]+)$',p)
        if m:
            d=f'{UIT}/{m.group(1)}'; return self.send(200,json.dumps(sorted(os.listdir(d)) if os.path.isdir(d) else []))
        self.send(404,'{}')
    def do_PUT(self):
        m=re.match(r'^/api/data/([a-z]+)$',unquote(urlparse(self.path).path))
        if m and m.group(1) in DATANAMEN:
            n=int(self.headers.get('Content-Length',0))
            if n>3_000_000: return self.send(413,'{}')
            try: j=json.loads(self.rfile.read(n) or b'null')
            except Exception: return self.send(400,'{}')
            if type(j) is not type(DATANAMEN[m.group(1)]): return self.send(400,'{}')
            tmp=f'{DATA}/{m.group(1)}.json.tmp'; json.dump(j,open(tmp,'w')); os.replace(tmp,f'{DATA}/{m.group(1)}.json')
            return self.send(200,'{"ok":true}')
        m=re.match(r'^/api/upload/([^/]+)/([^/]+)$',unquote(urlparse(self.path).path))
        if not m: return self.send(404,'{}')
        d=f'{INBOX}/{veilig(m.group(1))}'; os.makedirs(d,exist_ok=True); n=int(self.headers.get('Content-Length',0)); fp=f'{d}/{veilig(m.group(2))}'
        with open(fp,'wb') as fh:
            while n>0:
                b=self.rfile.read(min(1<<20,n)); 
                if not b: break
                fh.write(b); n-=len(b)
        self.send(200,'{"ok":true}')
    def do_POST(self):
        if self.path=='/api/overzicht':
            n=veilig(json.loads(self.rfile.read(int(self.headers.get('Content-Length',0))) or b'{}').get('naam',''))
            r=subprocess.run(['python3',HERE+'/overzicht.py',f'{INBOX}/{n}'],capture_output=True,text=True)
            return self.send(200 if r.returncode==0 else 500,json.dumps({'map':f'{INBOX}/{n}/_overzicht','log':(r.stdout+r.stderr)[-300:]}))
        if self.path!='/api/start': return self.send(404,'{}')
        meta=json.loads(self.rfile.read(int(self.headers.get('Content-Length',0))) or b'{}'); naam=veilig(meta.get('naam') or time.strftime('wedstrijd-%Y%m%d-%H%M'))
        if not os.path.isdir(f'{INBOX}/{naam}'): return self.send(400,'{"fout":"geen bestanden geupload"}')
        if meta.get('modus')=='claude':
            fout=claude_start(naam,meta)
            return self.send(400 if fout else 200,json.dumps({'fout':fout} if fout else {'naam':naam,'gestart':True}))
        self.send(200 if start(naam,meta) else 409,json.dumps({'naam':naam,'gestart':True}))
if __name__=='__main__': ThreadingHTTPServer(('0.0.0.0',int(os.environ.get('PORT','8080'))),H).serve_forever()
