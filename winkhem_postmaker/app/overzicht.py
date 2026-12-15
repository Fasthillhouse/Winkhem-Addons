#!/usr/bin/env python3
# Maakt overzichten zodat Claude de foto's en video's kan bekijken. Gebruik: overzicht.py <map>
# Schrijft <map>/_overzicht/fotos_1.jpg ... (nummers = bestandsnaam), video_<naam>.jpg en lijst.json
import sys, os, glob, json, subprocess
import numpy as np
from PIL import Image, ImageOps, ImageDraw, ImageFont
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import maakpost as M
inv=sys.argv[1].rstrip('/'); out=inv+'/_overzicht'; os.makedirs(out,exist_ok=True)
paden=sorted(p for p in glob.glob(inv+'/*') if p.lower().endswith(('.jpg','.jpeg','.png')))
videos=sorted(p for p in glob.glob(inv+'/*') if p.lower().endswith(('.mp4','.mov','.m4v')))
try: fnt=ImageFont.truetype('/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf',20)
except Exception: fnt=ImageFont.load_default()
lijst={'fotos':[],'videos':[]}
T=(240,320); per=24
AN=[M.analyseer(p) for p in paden]; KL=[M.klein_van(p) for p in paden]
ouder=list(range(len(paden)))
def zoek(i):
    while ouder[i]!=i: ouder[i]=ouder[ouder[i]]; i=ouder[i]
    return i
for i in range(len(paden)):
    for j in range(i+1,len(paden)):
        if np.abs(KL[i]-KL[j]).mean()<=16: ouder[zoek(j)]=zoek(i)
gnr={}; GR=[]
for i in range(len(paden)):
    r=zoek(i); gnr.setdefault(r,len(gnr)+1); GR.append(gnr[r])
from collections import Counter
gt=Counter(GR)
for s0 in range(0,len(paden),per):
    sheet=Image.new('RGB',(6*T[0],4*T[1]),(20,20,30))
    for k,p in enumerate(paden[s0:s0+per]):
        i=s0+k; a=AN[i]; im=ImageOps.fit(ImageOps.exif_transpose(Image.open(p).convert('RGB')),T)
        d=ImageDraw.Draw(im); d.rectangle((0,0,236,34),fill=(0,0,0)); d.text((4,3),f'#{i} s{int(a["scherp"])} p{a["n"]} g{GR[i]}'+('*' if gt[GR[i]]>1 else ''),font=fnt,fill=(255,255,0))
        sheet.paste(im,((k%6)*T[0],(k//6)*T[1])); lijst['fotos'].append({'nr':i,'bestand':os.path.basename(p),'scherpte':int(a['scherp']),'personen':a['n'],'groep':GR[i],'fx':round(a['fx'],2),'fy':round(a['fy'],2)})
    sheet.save(f'{out}/fotos_{s0//per+1}.jpg',quality=85)
for v in videos:
    d=M.duur(v); pk=sorted(M.pieken(v)); n=os.path.splitext(os.path.basename(v))[0]; tijden=sorted(set([round(t+o,1) for t,_ in pk for o in (-1.5,0,1.5) if 0<=t+o<d]))
    if not tijden: tijden=[round(x,1) for x in np.linspace(0,max(d-0.5,0),12)]
    tijden=tijden[:24]; sheet=Image.new('RGB',(6*160,((len(tijden)+5)//6)*284),(20,20,30)); d2=ImageDraw.Draw(sheet)
    for k,t in enumerate(tijden):
        raw=subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',v,'-frames:v','1','-vf','scale=160:284:force_original_aspect_ratio=increase,crop=160:284','-f','image2pipe','-vcodec','png','-'],capture_output=True).stdout
        import io; fr=Image.open(io.BytesIO(raw)).convert('RGB'); sheet.paste(fr,((k%6)*160,(k//6)*284)); d2.rectangle(((k%6)*160,(k//6)*284,(k%6)*160+80,(k//6)*284+24),fill=(0,0,0)); d2.text(((k%6)*160+3,(k//6)*284+2),f'{t}s',fill=(255,255,0))
    sheet.save(f'{out}/video_{n}.jpg',quality=85); lijst['videos'].append({'bestand':os.path.basename(v),'duur':round(d,1),'klappen':[{'t':round(t,1),'sterkte':round(r,1)} for t,r in pk]})
json.dump(lijst,open(out+'/lijst.json','w'),indent=1); print(out,len(paden),'foto\'s',len(videos),'video\'s')
