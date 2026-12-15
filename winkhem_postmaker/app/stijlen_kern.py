# 10 stijlen voor Winkhem-posts: voorkant (uitslag) en eindfoto (uitnodiging via winkhem.nl).
from glas import *
from PIL import ImageOps, ImageEnhance
HOME='WINKHEM HS 1'; AWAY='DES HS 2'; SCORE='4 – 0'; SUB='Heren 1 winnen overtuigend'
NAVY=(7,22,88); BLUE=(18,56,196); YEL=(255,206,84)
def tint(logo,rgb):
    im=Image.new('RGBA',logo.size,rgb+(0,)); im.putalpha(logo.getchannel('A')); return im
def lg(w,rgb=None):
    l=LOGO if rgb is None else tint(LOGO,rgb); return l.resize((w,int(l.height*w/l.width)),Image.LANCZOS)
def cl(w,rgb=None):
    l=CARAAD if rgb is None else tint(CARAAD,rgb); return l.resize((w,int(l.height*w/l.width)),Image.LANCZOS)
def shear(txtimg,k=-0.18):
    w,h=txtimg.size; return txtimg.transform((w+int(abs(k)*h),h),Image.AFFINE,(1,k,0 if k<0 else 0,0,1,0),Image.BICUBIC)
def blank(): return Image.new('RGBA',(W,H),(0,0,0,0))
def over(base,color_alpha): return Image.alpha_composite(base,Image.new('RGBA',base.size,color_alpha))
def vgrad(base,y0,y1,color,a0,a1):
    g=blank(); d=ImageDraw.Draw(g)
    for y in range(max(0,y0),min(H,y1)): d.line([(0,y),(W,y)],fill=color+(int(a0+(a1-a0)*(y-y0)/(y1-y0)),))
    return Image.alpha_composite(base,g)
def ctext(c,xy,s,font,fill,anchor='mm'): ImageDraw.Draw(c).text(xy,s,font=font,fill=fill,anchor=anchor); return c

# ================= VOORKANTEN =================
def v1_glas_blauw(): return cover_slide(P6,sub=SUB)
def v2_glas_donker():
    c=grade(cover(P6,W,H,.5,.2)); c=ImageEnhance.Brightness(c).enhance(.62).convert('RGBA'); c=over(c,(0,10,60,70)); c=vignette(c,.6)
    c=glass(c,(36,36,262,150),40,22,(0,10,50),90,120); c=Image.alpha_composite(c,blank()); c.alpha_composite(lg(150),(74,52))
    c=glass(c,(W-306,44,W-36,118),37,20,(0,10,50),110,120); ctext(c,(W-171,81),'UITSLAG',f(FB,30),(150,230,255))
    c=glass(c,(48,H-560,W-48,H-60),64,34,(0,8,40),120,110)
    c=text_glow(c,(W/2,H-390),SCORE,f(FB,270),WHITE,glow=(90,210,255),gr=20,ga=170)
    ImageDraw.Draw(c).line([(120,H-250),(W-120,H-250)],fill=(150,230,255,90),width=2)
    ctext(c,(W/2,H-190),f'{HOME}   ·   {AWAY}',f(FB,48),WHITE); ctext(c,(W/2,H-125),SUB,f(FM,36),(150,230,255)); return c
def v3_glas_licht():
    c=grade(cover(P6,W,H,.5,.2)); c=ImageEnhance.Brightness(c).enhance(1.1).convert('RGBA'); c=vignette(c,.25)
    c=glass(c,(36,36,262,150),40,22,(255,255,255),120,200); c.alpha_composite(lg(150,NAVY),(74,52))
    c=glass(c,(W-306,44,W-36,118),37,20,(255,255,255),130,200); ctext(c,(W-171,81),'UITSLAG',f(FB,30),NAVY)
    c=glass(c,(48,H-560,W-48,H-60),64,34,(255,255,255),140,220)
    c=text_glow(c,(W/2,H-390),SCORE,f(FB,270),BLUE,glow=(255,255,255),gr=14,ga=200)
    ImageDraw.Draw(c).line([(120,H-250),(W-120,H-250)],fill=NAVY+(80,),width=2)
    ctext(c,(W/2,H-190),f'{HOME}   ·   {AWAY}',f(FB,48),NAVY); ctext(c,(W/2,H-125),SUB,f(FM,36),(40,70,150)); return c
def v4_neon():
    c=grade(cover(P6,W,H,.5,.2)); c=ImageEnhance.Brightness(c).enhance(.5).convert('RGBA'); c=over(c,(40,0,90,90)); c=vignette(c,.7)
    c=vgrad(c,H//2,H,(10,0,40),0,200)
    def neon_box(c,box,col,r=40,w=5):
        l=blank(); ImageDraw.Draw(l).rounded_rectangle(box,radius=r,outline=col+(255,),width=w); g=l.filter(ImageFilter.GaussianBlur(14)); c=Image.alpha_composite(c,g); c=Image.alpha_composite(c,g); return Image.alpha_composite(c,l)
    c=glass(c,(48,H-560,W-48,H-60),64,30,(10,0,40),110,0); c=neon_box(c,(48,H-560,W-48,H-60),(0,230,255),64)
    c=glass(c,(36,36,262,150),40,20,(10,0,40),110,0); c=neon_box(c,(36,36,262,150),(255,60,200),40,4); c.alpha_composite(lg(150),(74,52))
    c=text_glow(c,(W/2-4,H-390),SCORE,f(FB,270),(255,255,255),glow=(255,60,200),gr=22,ga=200); c=text_glow(c,(W/2+4,H-390),SCORE,f(FB,270),(255,255,255),glow=(0,230,255),gr=22,ga=200)
    ctext(c,(W/2,H-190),f'{HOME}   ·   {AWAY}',f(FB,48),(210,250,255)); ctext(c,(W/2,H-125),SUB,f(FM,36),(0,230,255)); return c
def v5_poster():
    c=grade(cover(P6,W,H-250,.5,.15)); b=Image.new('RGBA',(W,H),NAVY+(255,)); b.alpha_composite(c.convert('RGBA'),(0,0)); c=b
    d=ImageDraw.Draw(c); d.polygon([(0,H-640),(W,H-760),(W,H),(0,H)],fill=NAVY+(255,)); d.polygon([(0,H-668),(W,H-788),(W,H-760),(0,H-640)],fill=YEL+(255,)); d.polygon([(0,H-690),(W,H-812),(W,H-790),(0,H-668)],fill=BLUE+(255,))
    t=Image.new('RGBA',(900,320),(0,0,0,0)); ImageDraw.Draw(t).text((450,160),SCORE,font=f(FB,300),fill=WHITE,anchor='mm'); t=shear(t,-0.16); c.alpha_composite(t,(W//2-t.width//2,H-610))
    d=ImageDraw.Draw(c); d.text((W/2,H-200),HOME+'  –  '+AWAY,font=f(FB,52),fill=YEL,anchor='mm'); d.text((W/2,H-130),SUB.upper(),font=f(FM,30),fill=(205,218,255),anchor='mm'); c.alpha_composite(lg(180),(50,40)); return c
def v6_minimaal():
    c=grade(cover(P6,W,H,.5,.2)); c=ImageEnhance.Color(c).enhance(.8).convert('RGBA'); c=vignette(c,.3)
    c.alpha_composite(lg(160),(50,50))
    box=(50,H-450,640,H-50); sh=blank(); ImageDraw.Draw(sh).rounded_rectangle((box[0],box[1]+12,box[2],box[3]+12),radius=28,fill=(0,0,30,100)); sh=sh.filter(ImageFilter.GaussianBlur(22)); c=Image.alpha_composite(c,sh)
    ImageDraw.Draw(c).rounded_rectangle(box,radius=28,fill=(255,255,255,246)); d=ImageDraw.Draw(c)
    d.text((90,H-410),'UITSLAG',font=f(FB,26),fill=BLUE,anchor='lt'); d.text((88,H-370),SCORE,font=f(FB,190),fill=NAVY,anchor='lt'); d.line([(90,H-150),(600,H-150)],fill=(200,205,225,255),width=2)
    d.text((90,H-125),HOME,font=f(FB,34),fill=NAVY,anchor='lt'); d.text((90,H-80),AWAY,font=f(FM,34),fill=(90,100,140),anchor='lt'); return c
def v7_duotone():
    g=ImageOps.grayscale(cover(P6,W,H,.5,.2)); g=ImageOps.autocontrast(g,cutoff=2); c=ImageOps.colorize(g,black=(4,12,60),white=(255,214,120),mid=(40,70,200)).convert('RGBA'); c=vignette(c,.5)
    l=blank(); ImageDraw.Draw(l).text((W/2,H/2-40),SCORE,font=f(FB,330),fill=(255,255,255,70),anchor='mm'); l=l.filter(ImageFilter.GaussianBlur(1)); c=Image.alpha_composite(c,l)
    c=vgrad(c,H-460,H,(4,12,60),0,230); c.alpha_composite(lg(170),(50,44)); d=ImageDraw.Draw(c)
    d.text((W/2,H-210),SCORE,font=f(FB,130),fill=WHITE,anchor='mm'); d.text((W/2,H-120),f'{HOME}   ·   {AWAY}',font=f(FB,40),fill=WHITE,anchor='mm'); d.text((W/2,H-70),SUB,font=f(FM,30),fill=(255,214,120),anchor='mm'); return c
def v8_tv():
    c=grade(cover(P6,W,H,.5,.2)).convert('RGBA'); c=vignette(c,.45); d=ImageDraw.Draw(c)
    d.rectangle((0,60,300,128),fill=(220,30,50,255)); d.text((150,94),'UITSLAG',font=f(FB,38),fill=WHITE,anchor='mm')
    y=H-300; d.rectangle((40,y,500,y+120),fill=NAVY+(255,)); d.rectangle((500,y,580,y+120),fill=YEL+(255,)); d.rectangle((580,y,1040,y+120),fill=(14,18,40,255))
    c.alpha_composite(lg(160),(W-210,50)); d=ImageDraw.Draw(c); d.text((270,y+60),'WINKHEM HS 1',font=f(FB,48),fill=WHITE,anchor='mm')
    d.text((540,y+60),'4',font=f(FB,84),fill=NAVY,anchor='mm'); d.rectangle((580,y,670,y+120),fill=YEL+(255,)); d.text((625,y+60),'0',font=f(FB,84),fill=NAVY,anchor='mm'); d.text((860,y+60),'DES HS 2',font=f(FB,52),fill=WHITE,anchor='mm')
    d.rectangle((40,y+120,1040,y+178),fill=(255,255,255,235)); d.text((540,y+149),'HEREN 1  ·  OVERTUIGENDE ZEGE',font=f(FB,30),fill=NAVY,anchor='mm'); return c
def v9_polaroid():
    bg=grade(cover(P6,W,H,.5,.3)).filter(ImageFilter.GaussianBlur(26)); bg=ImageEnhance.Brightness(bg).enhance(.55).convert('RGBA'); bg=over(bg,(10,30,120,90))
    pw,ph=780,950; pol=Image.new('RGBA',(pw+80,ph+80),(0,0,0,0)); d=ImageDraw.Draw(pol); d.rectangle((40,40,pw+40,ph+40),fill=(250,250,248,255))
    ph_img=grade(cover(P6,pw-70,pw-70,.5,.12)).convert('RGBA'); pol.alpha_composite(ph_img,(75,75)); d=ImageDraw.Draw(pol)
    d.text((pw/2+40,pw+95),SCORE,font=f(FB,120),fill=NAVY,anchor='mm'); d.text((pw/2+40,pw+185),'Winkhem HS 1  –  DES HS 2',font=f(FM,36),fill=(70,80,120),anchor='mm')
    tape=Image.new('RGBA',(220,64),(255,220,120,200)); pol.alpha_composite(tape.rotate(4,expand=True),(pw//2-80,10))
    pol=pol.rotate(4,expand=True,resample=Image.BICUBIC); sh=pol.copy(); sh=Image.merge('RGBA',(Image.new('L',sh.size,0),)*3+(sh.getchannel('A').point(lambda v:int(v*.5)),)).filter(ImageFilter.GaussianBlur(24))
    bg.alpha_composite(sh,((W-sh.width)//2+10,(H-sh.height)//2+30)); bg.alpha_composite(pol,((W-pol.width)//2,(H-pol.height)//2-10)); bg.alpha_composite(lg(150),(50,44)); return bg
def v10_retro():
    cream=(243,234,212); c=Image.new('RGBA',(W,H),cream+(255,)); n=np.random.RandomState(3).randint(-9,9,(H,W,1)); c=Image.fromarray(np.clip(np.asarray(c.convert('RGB')).astype(int)+n,0,255).astype('uint8')).convert('RGBA')
    d=ImageDraw.Draw(c); d.rectangle((24,24,W-24,H-24),outline=NAVY+(255,),width=6); d.rectangle((40,40,W-40,H-40),outline=NAVY+(255,),width=2)
    d.text((W/2,100),'SINDS 1972  ·  VOLLEYBAL WINSUM',font=f(FM,30),fill=NAVY,anchor='mm')
    aw,ah=720,640; g=ImageOps.grayscale(cover(P6,aw,ah,.5,.12)); g=ImageOps.autocontrast(g); ph=ImageOps.colorize(g,black=(10,20,70),white=(246,232,200),mid=(70,100,170)).convert('RGBA')
    m=Image.new('L',(aw,ah),0); md=ImageDraw.Draw(m); md.rounded_rectangle((0,0,aw,ah),radius=20,fill=255); md.ellipse((0,-aw//2+60,aw,aw//2+60),fill=255); md.rectangle((0,aw//4+60,aw,ah),fill=255)
    c.paste(ph,((W-aw)//2,150),m); d=ImageDraw.Draw(c)
    d.text((W/2,880),SCORE,font=f(FR,250),fill=NAVY,anchor='mm'); d.line([(160,1040),(W-160,1040)],fill=(180,40,40,255),width=5)
    d.text((W/2,1110),f'{HOME}  –  {AWAY}',font=f(FB,44),fill=NAVY,anchor='mm'); d.text((W/2,1175),SUB,font=f(FR,40),fill=(120,60,50),anchor='mm'); c.alpha_composite(lg(130,NAVY),((W-130)//2,1215)); return c

# ================= EINDFOTO'S =================
def end_content(c,fg,acc,logo_rgb,pill,font=FB,sub=None,top=190,sponsor_rgb=None,fontm=FM):
    c.alpha_composite(lg(500,logo_rgb),((W-500)//2,top)); d=ImageDraw.Draw(c)
    d.text((W/2,top+420),'Zin om mee te spelen?',font=f(font,64),fill=fg,anchor='mm'); d.text((W/2,top+515),'Kom gratis meetrainen',font=f(font,60),fill=acc,anchor='mm')
    c=pill(c,(170,top+590,W-170,top+725)); d=ImageDraw.Draw(c)
    d.text((W/2,top+790),'Heren en dames, elk niveau',font=f(fontm,36),fill=fg,anchor='mm'); d.text((W/2,top+850),'@winkhem_volleybal',font=f(FB,38),fill=fg,anchor='mm')
    d.text((W/2,top+920),'met dank aan onze shirtsponsor',font=f(fontm,26),fill=acc,anchor='mm'); c.alpha_composite(cl(280,sponsor_rgb),((W-280)//2,top+945)); return c
def url_text(c,box,fg,acc,font=FB):
    d=ImageDraw.Draw(c); x0,y0,x1,y1=box; d.text((W/2,(y0+y1)/2-26),'AANMELDEN VIA',font=f(FM,26),fill=fg,anchor='mm'); d.text((W/2,(y0+y1)/2+24),'winkhem.nl',font=f(font,66),fill=acc,anchor='mm'); return c
