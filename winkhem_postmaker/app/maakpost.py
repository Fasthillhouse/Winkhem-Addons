#!/usr/bin/env python3
# Maakt automatisch een Instagram-post (voorkant, video ~1 min, actiefoto's, eindfoto, bijschrift) uit een map met foto's en video's.
import re, sys, os, json, glob, subprocess, shutil, math, time
import numpy as np, cv2
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import fotos as F
from PIL import Image, ImageOps, ImageEnhance
BASIS=os.environ.get('WINKHEM_DIR','/userdata/wedstrijd'); UIT=BASIS+'/uitvoer'; LICHT=os.environ.get('WINKHEM_LICHT')=='1'
def run(cmd):
    r=subprocess.run(cmd,capture_output=True,text=True)
    if r.returncode: raise RuntimeError(f'ffmpeg code {r.returncode}: '+(r.stderr[-800:] or 'geen melding (waarschijnlijk te weinig geheugen)'))
    return r.stdout
def status(uitdir,tekst,pct):
    try: oud=json.load(open(uitdir+'/status.json'))
    except Exception: oud={}
    log=oud.get('log',[])
    if not log or log[-1]['t']!=tekst: log.append({'t':tekst,'tijd':time.time()})
    json.dump({'tekst':tekst,'pct':pct,'tijd':time.time(),'begin':oud.get('begin',time.time()),'log':log[-60:]},open(uitdir+'/status.json','w'))
    print(f'[{pct}%] {tekst}',flush=True)
# ---------- foto's kiezen ----------
_hog=cv2.HOGDescriptor(); _hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())
def analyseer(p):
    im=ImageOps.exif_transpose(Image.open(p).convert('RGB')); g=np.array(im.convert('L'))
    h,w=g.shape; k=640/max(h,w); gs=cv2.resize(g,(int(w*k),int(h*k)))
    scherp=cv2.Laplacian(gs,cv2.CV_64F).var(); hel=gs.mean()
    kk=480/w if w>480 else 1.0; sm=cv2.resize(g,(int(w*kk),int(h*kk)))
    rects,wts=_hog.detectMultiScale(sm,winStride=(8,8),padding=(8,8),scale=1.07)
    keep=[(r,wt) for r,wt in zip(rects,np.ravel(wts)) if wt>0.3]
    n=len(keep)
    if n: cx=np.mean([(r[0]+r[2]/2)/sm.shape[1] for r,_ in keep]); cy=np.mean([(r[1]+r[3]/2)/sm.shape[0] for r,_ in keep])
    else: cx,cy=.5,.4
    klein=cv2.resize(gs,(16,16)).astype(np.float32)
    return dict(pad=p,scherp=float(scherp),hel=float(hel),n=n,fx=float(cx),fy=float(cy),klein=klein,staand=h>=w)
def kies_fotos(paden,uitsluit=()):
    A=[analyseer(p) for p in paden if p not in uitsluit]
    A=[a for a in A if 40<a['hel']<225]
    if not A: raise RuntimeError('geen bruikbare foto\'s')
    med=np.median([a['scherp'] for a in A])
    for a in A: a['score']=a['scherp']/med
    for a in A: a['k2']=klein_van(a['pad'])
    def uniek(a,gekozen): return not any(zelfde(a['k2'],b['k2']) for b in gekozen)
    team=sorted([a for a in A if a['n']>=5],key=lambda a:-a['score'])
    eind=[];
    for a in team:
        if uniek(a,eind): eind.append(a)
        if len(eind)==2: break
    rest=[a for a in A if a not in eind and a['n']>=1] or [a for a in A if a not in eind]
    rest=sorted(rest,key=lambda a:-(a['score']*(1.25 if a['staand'] else 1)))
    gekozen=[]
    for a in rest:
        if uniek(a,gekozen+eind): gekozen.append(a)
        if len(gekozen)==8: break
    if not eind: eind=gekozen[-2:]; gekozen=gekozen[:-2]
    return gekozen,eind
# ---------- video ----------
def duur(p): return float(run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]))
def pieken(p):
    raw=subprocess.run(['ffmpeg','-v','error','-i',p,'-vn','-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout
    x=np.frombuffer(raw,np.int16).astype(np.float32)/32768
    if len(x)<16000: return []
    hp=np.abs(np.diff(x,prepend=0)); k=160; env=np.convolve(hp,np.ones(k)/k,'same')[::80]  # 200 Hz
    loc=np.array([np.median(env[max(0,i-200):i+200]) for i in range(0,len(env),20)]); loc=np.repeat(loc,20)[:len(env)]+1e-5
    r=env/loc; res=[]; order=np.argsort(-r)
    for i in order:
        if r[i]<4: break
        t=i/200
        if all(abs(t-u)>3.0 for u,_ in res): res.append((t,float(r[i])))
        if len(res)>=6: break
    return res
FADE_RAND=0.5; FADE_KLEUR='0x040c3c'  # seconden en kleur van de in- en uitfade van de video
GRADE="eq=contrast=1.06:saturation=1.1,unsharp=5:5:0.5:5:5:0.0,vignette=PI/6"
def zexpr(Z0,Z1,D,base=1080,hh=1920,fx=.5,fy=.5):
    return (f"scale=w='trunc({base}*(1+{Z0}+({Z1}-{Z0})*t/{D})/2)*2':h='trunc({hh}*(1+{Z0}+({Z1}-{Z0})*t/{D})/2)*2':eval=frame:flags=lanczos,"
            f"crop=1080:1920:x='(in_w-1080)*{fx}':y='(in_h-1920)*{fy}'")
def seg_video(R,name,src,start,dsrc,speed=1.0,Z0=0.0,Z1=0.05):
    D=dsrc/speed; out=f'{R}/{name}.mov'
    mi=("minterpolate=fps=30:mi_mode=blend," if LICHT else "minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,") if speed<1 else "fps=30,"
    v=f"[0:v]setpts=PTS/{speed},{mi}scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,{zexpr(Z0,Z1,D)},{GRADE},format=yuv420p[vv]"
    af="highpass=f=90,afftdn=nr=14:nf=-32:tn=1,"+("atempo=%s,lowpass=f=3500,volume=0.85,"%speed if speed<1 else "")+"equalizer=f=2600:t=q:w=1:g=1.5,aresample=44100,aformat=sample_fmts=s16:channel_layouts=stereo"
    run(['ffmpeg','-v','error','-y','-ss',f'{start:.3f}','-t',f'{dsrc:.3f}','-i',src,'-filter_complex',v,'-map','[vv]','-map','0:a','-af',af,'-t',f'{D:.3f}','-r','30','-c:v','libx264','-crf','15','-preset',('veryfast' if LICHT else 'medium'),'-pix_fmt','yuv420p','-c:a','pcm_s16le',out]); return out,D
def seg_foto(R,name,a,D,amb,Z0=0.0,Z1=0.08):
    out=f'{R}/{name}.mov'; im=ImageOps.exif_transpose(Image.open(a['pad']).convert('RGB'))
    im=ImageOps.fit(im,(1296,2304),Image.LANCZOS,centering=(min(max(a['fx'],.3),.7),min(max(a['fy']-.1,.15),.5))); im=ImageEnhance.Contrast(im).enhance(1.05); png=f'{R}/{name}.png'; im.save(png); k=1080/1296
    v=f"[0:v]{zexpr(k*(1+Z0)-1,k*(1+Z1)-1,D,base=1296,hh=2304)},{GRADE},format=yuv420p[vv]"
    af="highpass=f=90,afftdn=nr=12:nf=-32:tn=1,volume=2.6,aresample=44100,aformat=sample_fmts=s16:channel_layouts=stereo"+f",afade=t=in:st=0:d=0.3,afade=t=out:st={D-0.3:.2f}:d=0.3"
    run(['ffmpeg','-v','error','-y','-loop','1','-framerate','30','-t',f'{D:.3f}','-i',png,'-ss',f'{amb[1]:.2f}','-t',f'{D:.3f}','-i',amb[0],'-filter_complex',v,'-map','[vv]','-map','1:a','-af',af,'-t',f'{D:.3f}','-r','30','-c:v','libx264','-crf','15','-preset',('veryfast' if LICHT else 'medium'),'-pix_fmt','yuv420p','-c:a','pcm_s16le',out]); return out,D
def stille_plek(p):
    d=duur(p); return (p,min(2.0,max(0,d-3)))
def maak_video(videos,foto_kies,uitdir,tmp,doel=55.0,cb=lambda *a:None,clips=None,fotos_in_video=False):
    os.makedirs(tmp,exist_ok=True)
    cand=[]
    if clips:
        sel=[(0,c['video'],float(c['t']),duur(c['video'])) for c in clips]
    else:
      for v in videos:
        d=duur(v)
        for t,r in pieken(v):
            if 1.0<t<d-0.8: cand.append((r,v,t,d))
      if not cand: raise RuntimeError("geen aanvallen/rally's in de video's gevonden")
      cand.sort(key=lambda c:-c[0]); pervideo={}; sel=[]
      for r,v,t,d in cand:
        if pervideo.get(v,0)>=3: continue
        if any(v==s[1] and abs(t-s[2])<6 for s in sel): continue
        sel.append((r,v,t,d)); pervideo[v]=pervideo.get(v,0)+1
      nclip=max(2,min(len(sel),int(round((doel-8)/8.0)))); ordv={v:i for i,v in enumerate(videos)}; sel=sorted(sel[:nclip],key=lambda s:(ordv.get(s[1],0),s[2]))
    S=[];FADE=[]
    def add(sg,f=0.25): S.append(sg);FADE.append(f)
    # planning: elk beeld uit de bron wordt maar een keer gebruikt (geen overlap); langere uitloop na de klap
    per={}
    for x in sel: per.setdefault(x[1],[]).append(x)
    vensters={}
    for v,lst in per.items():
        lst=sorted(lst,key=lambda x:x[2]); prev=0.0
        for i,(r,_,t,d) in enumerate(lst):
            if t-0.5<prev+0.2: continue
            nxt=lst[i+1][2] if i+1<len(lst) else None
            e=min(d,t+0.7+4.5)
            if nxt is not None: e=min(e,max(t+1.9,nxt-0.5-0.8))
            a=max(prev,t-3.4); vensters[(v,t)]=(a,e); prev=e
    sel=[x for x in sel if (x[1],x[2]) in vensters]
    if not sel: raise RuntimeError('geen bruikbare video-momenten (ze vielen allemaal over elkaar)')
    stuks=[]
    for ci,(r,v,t,d) in enumerate(sel):
        a,e=vensters[(v,t)]
        if t-0.5-a>0.8: stuks.append((ci,'aanloop',v,a,t-0.5-a,1.0,0,0.05,0.2))
        stuks.append((ci,'slow-motion',v,t-0.5,1.2,0.5,0.04,0.12,0.15))
        if e-(t+0.7)>0.8: stuks.append((ci,'uitloop',v,t+0.7,e-(t+0.7),1.0,0,0.05,0.3))
    for k,(ci,naam,v,st,du,sp,z0,z1,fd) in enumerate(stuks):
        cb(f'Aanval {ci+1} van {len(sel)}: {naam} (stuk {k+1} van {len(stuks)})',20+int(50*k/len(stuks)))
        add(seg_video(tmp,f'c{ci}{naam[0]}{k}',v,st,du,sp,z0,z1),fd)
    if fotos_in_video:
        amb=stille_plek(videos[0])
        for fi,a in enumerate(foto_kies[:4]): add(seg_foto(tmp,f'p{fi}',a,1.0,amb),0.2)
    jt=[0]
    def join(items,fades,out,crf='20'):
        # items: [(pad,duur)], fades: fade tussen item k en k+1; geeft (pad,duur)
        n=len(items); ins=[]
        for p,_ in items: ins+=['-i',p]
        vf=[];af=[]; cum=items[0][1]; vp='[0:v]'; ap='[0:a]'
        for k in range(1,n):
            fd=fades[k-1]; off=cum-fd
            vf.append(f"{vp}[{k}:v]xfade=transition=fade:duration={fd}:offset={off:.3f}[v{k}]"); af.append(f"{ap}[{k}:a]acrossfade=d={fd}:c1=tri:c2=tri[a{k}]")
            vp=f'[v{k}]'; ap=f'[a{k}]'; cum+=items[k][1]-fd
        jt[0]+=1; cb(f'Fragmenten samenvoegen (deel {jt[0]})',70+min(jt[0]*3,12))
        run(['ffmpeg','-v','error','-y','-filter_complex_threads','1']+ins+['-filter_complex',';'.join(vf+af),'-map',vp,'-map',ap,'-c:v','libx264','-crf',crf,'-preset',('veryfast' if LICHT else 'medium'),'-pix_fmt','yuv420p','-c:a','aac','-b:a','192k',out])
        return (out,cum)
    def join_alles(items,fades,out,niveau=0):
        if len(items)<=5: return join(items,fades,out)
        groepen=[];gf=[];i=0
        while i<len(items):
            j=min(i+4,len(items)); g=items[i:j]
            groepen.append(join(g,fades[i:j-1],f'{tmp}/g{niveau}_{len(groepen)}.mp4') if len(g)>1 else g[0])
            gf.append(fades[j-1] if j-1<len(fades) else 0.25); i=j
        return join_alles(groepen,gf[:-1],out,niveau+1)
    ruw=tmp+'/ruw.mp4'
    cum=join_alles(S,FADE[:len(S)-1],ruw)[1]
    cb('Geluid egaliseren',84)
    # compressor op het geluid
    run(['ffmpeg','-v','error','-y','-i',ruw,'-c:v','copy','-af','acompressor=threshold=-22dB:ratio=2.5:attack=15:release=200:makeup=3,alimiter=limit=0.89','-c:a','aac','-b:a','192k',tmp+'/ruw2.mp4']); ruw=tmp+'/ruw2.mp4'
    cb('Volume gelijktrekken en watermerk plaatsen',90)
    # loudness in twee stappen (-14 LUFS)
    m=subprocess.run(['ffmpeg','-v','info','-i',ruw,'-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr
    j=json.loads(m[m.rindex('{'):m.rindex('}')+1])
    ln=f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true"
    # korte fade van/naar donkerblauw aan begin en eind, zodat de video mooi in een loop doorloopt op Instagram
    tot=duur(ruw); st=max(0.0,tot-FADE_RAND)
    fv=f"[1]format=rgba[w];[0:v][w]overlay=44:H-h-44[o0];[o0]fade=t=in:st=0:d={FADE_RAND}:color={FADE_KLEUR},fade=t=out:st={st:.3f}:d={FADE_RAND}:color={FADE_KLEUR}[o]"
    ln+=f",afade=t=in:st=0:d={FADE_RAND},afade=t=out:st={st:.3f}:d={FADE_RAND}"
    run(['ffmpeg','-v','error','-y','-i',ruw,'-i',HERE+'/wm.png','-filter_complex',fv,'-map','[o]','-map','0:a','-af',ln,'-c:v','libx264','-crf','20','-preset','medium','-maxrate','3.4M','-bufsize','7M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','44100','-movflags','+faststart',uitdir+'/02_video.mp4'])
    return cum,len(sel)
# ---------- hoofd ----------
def klein_van(p):
    a=np.asarray(ImageOps.exif_transpose(Image.open(p).convert('L')).resize((48,64)),dtype=np.float32)
    return cv2.GaussianBlur(a,(5,5),0)
def zelfde(a,b):
    # zelfde opname (serie vlak na elkaar): achtergrond en opstelling vrijwel gelijk, alleen spelers bewegen een beetje
    d=np.abs(a-b); return float(np.median(d))<=9.0 and float((d<14).mean())>=0.63
def ontdubbel(cover,actie,eind):
    gezien=[klein_van(cover['pad'])]; weg=0
    def uniek(a):
        k=klein_van(a['pad'])
        if not any(zelfde(k,g) for g in gezien): gezien.append(k); return True
        return False
    a2=[]
    for a in actie:
        if uniek(a): a2.append(a)
        else: weg+=1
    e2=[]
    for e in eind:
        if uniek(e): e2.append(e)
        else: weg+=1
    return a2,(e2 or eind[:1]),weg
def veilig(s): return re.sub(r'[^A-Za-z0-9._ -]','_',s)[:120].strip('. ') or 'bestand'
def hoofd(invoer,meta):
    naam=meta.get('naam') or os.path.basename(invoer.rstrip('/')); uitdir=f'{UIT}/{naam}'; os.makedirs(uitdir,exist_ok=True)
    tmp=f'{BASIS}/_tmp/{naam}'; shutil.rmtree(tmp,ignore_errors=True); os.makedirs(tmp)
    for oud in glob.glob(uitdir+'/*.jpg')+glob.glob(uitdir+'/*.mp4'): os.remove(oud)
    thuis=meta.get('thuis','WINKHEM HS 1'); uit=meta.get('uit','TEGENSTANDER'); score=meta.get('score','4 – 0').replace('-','–')
    cij=[int(x) for x in re.findall(r'\d+',score)][:2]; ga,gb=(cij+[0,0])[:2]
    sub=meta.get('sub') or ('Heren 1 winnen overtuigend van ' if ga-gb>=3 else 'Heren 1 winnen van ' if ga>gb else 'Heren 1 speelt gelijk tegen ' if ga==gb else 'Heren 1 verliezen van ')+uit.title().replace('Hs','HS').replace('Des','DES')
    excl=set(meta.get('uitsluiten',[]))
    paden=sorted(p for p in glob.glob(invoer+'/**/*',recursive=True) if p.lower().endswith(('.jpg','.jpeg','.png','.heic')) and p not in excl)
    videos=sorted(p for p in glob.glob(invoer+'/**/*',recursive=True) if p.lower().endswith(('.mp4','.mov','.m4v')))
    status(uitdir,f'{len(paden)} foto\'s en {len(videos)} video\'s gevonden, foto\'s beoordelen',3)
    K=meta.get('keuze')
    H=meta.get('handmatig')
    if H and H.get('fotos'):  # eigen keuze van de gebruiker: fotos in volgorde, video's in volgorde
        fl=[veilig(x) for x in H['fotos']]; eb=fl.pop() if H.get('eind_achtergrond') and len(fl)>1 else fl[0]
        def met(x):
            try: a=analyseer(os.path.join(invoer,x)); return {'pad':x,'fx':a['fx'],'fy':a['fy']}
            except Exception: return {'pad':x}
        cl=[{'video':veilig(c['video']),'t':float(c['t'])} for c in (H.get('clips') or [])]  # zelf gekozen momenten (klap in seconden)
        K={'cover':met(fl[0]),'actie':[met(x) for x in fl[1:18]],'eind':[eb],'clips':cl or None,'handmatig':True}
        videos=[os.path.join(invoer,veilig(v)) for v in H.get('videos',[])]
    if K:  # keuze gemaakt door Claude: {"cover":{"pad":..,"fx":..,"fy":..},"actie":[...],"eind":[pad,pad],"clips":[{"video":..,"t":..}]}
        def mk(x):
            if isinstance(x,str): x={'pad':x}
            p=x['pad'] if os.path.isabs(x['pad']) else os.path.join(invoer,x['pad'])
            return {'pad':p,'fx':x.get('fx',.5),'fy':x.get('fy',.4),'n':0}
        cover=mk(K['cover']); actie=[mk(a) for a in K['actie']]; eind=[mk(e) for e in K['eind']]; gekozen=[cover]+actie
        for c in (K.get('clips') or []): c['video']=c['video'] if os.path.isabs(c['video']) else os.path.join(invoer,c['video'])
        videos=sorted(set([c['video'] for c in (K.get('clips') or [])])) or videos
    else:
        gekozen,eind=kies_fotos(paden); cover=gekozen[0]; actie=gekozen[1:8]
    if K and K.get('handmatig'): weg=0; actie=actie[:17]
    else: actie,eind,weg=ontdubbel(cover,actie,eind); actie=actie[:17]
    if weg: status(uitdir,f'{weg} bijna-gelijke foto\'s overgeslagen (geen herhaling)',10)
    F.HOME,F.AWAY,F.SUBTXT=thuis,uit,sub
    F.FILES=[]; F.photo=lambda a: ImageOps.exif_transpose(Image.open(a['pad']).convert('RGB'))
    F.OUTP=uitdir
    status(uitdir,f'Afbeeldingen maken ({len(actie)+2} foto\'s)',12)
    nr=['01_voorkant']+[f'{k+3:02d}_actie{k+1}' for k in range(len(actie))]
    F.style7_voor(cover,min(max(cover['fx'],.35),.65),.3,score).convert('RGB').save(f'{uitdir}/01_voorkant.jpg',quality=93)
    for k,a in enumerate(actie): F.style7_foto(a,'',min(max(a['fx'],.35),.65),min(max(a['fy']-.1,.15),.5)).convert('RGB').save(f'{uitdir}/{k+3:02d}_actie{k+1}.jpg',quality=93)
    bg=F.cover(F.photo(eind[-1]),F.W,F.H,.5,.4).filter(F.ImageFilter.GaussianBlur(8)); bg=F.ImageEnhance.Brightness(bg).enhance(.7); c=F.over(F.vignette(F.grade(bg),.6),(4,12,60,140))
    def pill(c,b): d=F.ImageDraw.Draw(c); d.rounded_rectangle(b,radius=34,outline=F.YEL+(255,),width=4); return F.url_text(c,b,F.WHITE,F.YEL)
    F.end_content(c,F.WHITE,F.YEL,None,pill).convert('RGB').save(f'{uitdir}/{3+len(actie):02d}_eind.jpg',quality=93)
    if videos:
        dur,nc=maak_video(videos,actie,uitdir,tmp,cb=lambda t,p:status(uitdir,t,p),clips=(K or {}).get('clips') or None)
    else: dur=0
    nm=lambda x:x.title().replace('Hs','HS').replace('Des','DES')
    tekst=(K or {}).get('bijschrift') or (
        f"{nm(thuis)} – {nm(uit)}: {score} 🔥\n\n"
        f"Wat een wedstrijd van Heren 1! Vanaf de eerste opslag zat de energie erin: scherpe aanvallen, stevige blokken en een team dat elkaar de hele wedstrijd bleef aanmoedigen. Kijk de mooiste momenten terug in de video en blader door de foto's. 🏐\n\n"
        f"Ook zin om mee te spelen? Bij Winkhem in Winsum ben je welkom, of je nu net begint of al jaren speelt. Kom gratis meetrainen en meld je aan via winkhem.nl 💙\n\n"
        f"Dank aan onze shirtsponsor Caraad Belastingadviseurs en aan {nm(uit)} voor de sportieve wedstrijd. 🙌\n\n"
        f"Volg ons voor meer wedstrijden, foto's en nieuws: @winkhem_volleybal\n\n"
        f"#winkhem #volleybal #volleybalnederland #nevobo #winsum #groningen #heren1 #meetrainen #volleybalclub #sport #teamspirit #aanval")
    open(uitdir+'/bijschrift.txt','w').write(tekst.replace('\\n','\n').strip()+'\n')
    json.dump({'cover':cover['pad'],'actie':[a['pad'] for a in actie],'eind':[e['pad'] for e in eind],'videos':videos,'duur':dur,'meta':meta},open(uitdir+'/keuze.json','w'),indent=1)
    shutil.rmtree(tmp,ignore_errors=True); status(uitdir,'Klaar',100)
if __name__=='__main__':
    hoofd(sys.argv[1],json.loads(sys.argv[2]) if len(sys.argv)>2 else {})
