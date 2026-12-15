#!/usr/bin/env python3
# Webserver (poort 8080): uploadpagina + start + status + resultaten. Geen uploadlimiet: bestanden worden direct naar schijf gestreamd.
import os, json, re, subprocess, threading, time, mimetypes, shutil
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import unquote, urlparse
HERE=os.path.dirname(os.path.abspath(__file__)); BASIS=os.environ.get('WINKHEM_DIR','/userdata/wedstrijd'); INBOX=BASIS+'/inbox'; UIT=BASIS+'/uitvoer'
os.makedirs(INBOX,exist_ok=True); os.makedirs(UIT,exist_ok=True)
bezig={'naam':None}; cbezig={'naam':None}
PROMPT=open(HERE+'/claude_prompt.md').read()
def opties():
    try: return json.load(open('/data/options.json'))
    except Exception: return {}
def claude_start(naam,meta):
    tok=(opties().get('claude_token') or '').strip()
    if not tok: return 'Geen Claude-token ingesteld in de add-on (Configuratie). Gebruik de snelle versie.'
    if cbezig['naam'] or bezig['naam']: return 'Er is al een post bezig.'
    cbezig['naam']=naam
    def st(t,p): os.makedirs(f'{UIT}/{naam}',exist_ok=True); json.dump({'tekst':t,'pct':p,'tijd':time.time()},open(f'{UIT}/{naam}/status.json','w'))
    def w():
        try:
            st('Claude bekijkt de foto\'s en video\'s en kiest de beste',3)
            env=dict(os.environ); env['ANTHROPIC_API_KEY' if tok.startswith('sk-ant-api') else 'CLAUDE_CODE_OAUTH_TOKEN']=tok
            pr=PROMPT.format(naam=naam,uit=meta.get('uit',''),score=meta.get('score',''))
            r=subprocess.run(['claude','-p',pr,'--allowedTools','Read','Bash(curl:*)','--max-turns','60'],cwd=BASIS,env=env,capture_output=True,text=True,timeout=2400)
            if not bezig['naam']: st('Claude kon geen keuze doorgeven: '+(r.stderr or r.stdout)[-250:],-1)
        except Exception as e: st('Fout: '+str(e)[:250],-1)
        finally: cbezig['naam']=None
    threading.Thread(target=w,daemon=True).start(); return None
def veilig(s): return re.sub(r'[^A-Za-z0-9._ -]','_',s)[:120].strip('. ') or 'bestand'
def start(naam,meta):
    if bezig['naam']: return False
    bezig['naam']=naam; meta['naam']=naam
    def w():
        try:
            os.makedirs(f'{UIT}/{naam}',exist_ok=True)
            r=subprocess.run(['python3',HERE+'/maakpost.py',f'{INBOX}/{naam}',json.dumps(meta)],capture_output=True,text=True)
            if r.returncode: json.dump({'tekst':'Fout: '+r.stderr[-300:],'pct':-1,'tijd':time.time()},open(f'{UIT}/{naam}/status.json','w'))
        finally: bezig['naam']=None
    threading.Thread(target=w,daemon=True).start(); return True
def status(naam):
    try: s=json.load(open(f'{UIT}/{naam}/status.json')); s['bezig']=naam in (bezig['naam'],cbezig['naam']); return s
    except Exception: return {'tekst':'nog niet gestart','pct':0,'bezig':False}
PAGINA=open(HERE+'/pagina.html').read()
class H(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def send(self,code,body,ct='application/json'):
        b=body if isinstance(body,bytes) else body.encode(); self.send_response(code); self.send_header('Content-Type',ct); self.send_header('Content-Length',str(len(b))); self.send_header('Access-Control-Allow-Origin','*'); self.end_headers(); self.wfile.write(b)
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
        m=re.match(r'^/uit/([^/]+)/([^/]+)$',p)
        if m:
            f=f'{UIT}/{m.group(1)}/{m.group(2)}'
            if os.path.isfile(f):
                self.send_response(200); self.send_header('Content-Type',mimetypes.guess_type(f)[0] or 'application/octet-stream'); self.send_header('Content-Length',str(os.path.getsize(f))); self.end_headers()
                with open(f,'rb') as fh: shutil.copyfileobj(fh,self.wfile)
                return
        m=re.match(r'^/api/lijst/([^/]+)$',p)
        if m:
            d=f'{UIT}/{m.group(1)}'; return self.send(200,json.dumps(sorted(os.listdir(d)) if os.path.isdir(d) else []))
        self.send(404,'{}')
    def do_PUT(self):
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
