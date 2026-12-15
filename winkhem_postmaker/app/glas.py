# Glasstijl (glassmorphism) voor Winkhem-posts: matglazen panelen over de foto.
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import numpy as np
import os; AS=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets')
FB=AS+'/Poppins-Bold.ttf'; FM=AS+'/Poppins-Medium.ttf'
W,H=1080,1350; ACC=(255,206,84); WHITE=(255,255,255)
LOGO=Image.open(AS+'/winkhem_logo_wit.png').convert('RGBA'); CARAAD=Image.open(AS+'/caraad_logo_wit.png').convert('RGBA')
def f(p,s): return ImageFont.truetype(p,s)
def cover(im,w,h,fx=.5,fy=.5):
    s=max(w/im.width,h/im.height); im=im.resize((int(im.width*s+.5),int(im.height*s+.5)),Image.LANCZOS)
    x=int((im.width-w)*fx); y=int((im.height-h)*fy); return im.crop((x,y,x+w,y+h))
def clean(n,l=48,r=48,t=0,b=34):
    im=Image.open(f'{SRC}/{n}.png').convert('RGB'); return im.crop((l,t,im.width-r,im.height-b))
def grade(im):
    from PIL import ImageEnhance
    im=ImageEnhance.Contrast(im).enhance(1.08); im=ImageEnhance.Color(im).enhance(1.12); return im
def glass(base, box, radius=56, blur=28, tint=(255,255,255), alpha=34, edge=110):
    x0,y0,x1,y1=box; base=base.convert('RGBA')
    reg=base.crop(box).filter(ImageFilter.GaussianBlur(blur)).convert('RGBA')
    from PIL import ImageEnhance
    reg=ImageEnhance.Brightness(reg).enhance(1.12)
    tintl=Image.new('RGBA',reg.size,tint+(alpha,)); reg=Image.alpha_composite(reg,tintl)
    # verloop: iets lichter bovenaan (glans)
    g=Image.new('L',reg.size); gd=ImageDraw.Draw(g)
    for y in range(reg.height): gd.line([(0,y),(reg.width,y)],fill=int(70*max(0,1-y/(reg.height*0.6))))
    reg=Image.alpha_composite(reg,Image.merge('RGBA',(Image.new('L',reg.size,255),)*3+(g,)))
    mask=Image.new('L',reg.size,0); ImageDraw.Draw(mask).rounded_rectangle((0,0,reg.width-1,reg.height-1),radius=radius,fill=255)
    # schaduw
    sh=Image.new('RGBA',base.size,(0,0,0,0)); sd=ImageDraw.Draw(sh); sd.rounded_rectangle((x0,y0+16,x1,y1+16),radius=radius,fill=(0,0,20,120)); sh=sh.filter(ImageFilter.GaussianBlur(26)); base=Image.alpha_composite(base,sh)
    base.paste(reg,(x0,y0),mask)
    # rand: dunne lichte lijn met sterkere hoek links boven
    e=Image.new('RGBA',base.size,(0,0,0,0)); ed=ImageDraw.Draw(e); ed.rounded_rectangle(box,radius=radius,outline=(255,255,255,edge),width=3)
    ed.rounded_rectangle((x0+4,y0+4,x1-4,y1-4),radius=radius-4,outline=(255,255,255,40),width=1); base=Image.alpha_composite(base,e); return base
def text_glow(base,xy,s,font,fill=WHITE,anchor='mm',glow=(120,170,255),gr=14,ga=150):
    layer=Image.new('RGBA',base.size,(0,0,0,0)); d=ImageDraw.Draw(layer); d.text(xy,s,font=font,fill=glow+(ga,),anchor=anchor); layer=layer.filter(ImageFilter.GaussianBlur(gr))
    base=Image.alpha_composite(base,layer); d=ImageDraw.Draw(base); d.text((xy[0]+2,xy[1]+4),s,font=font,fill=(0,10,40,110),anchor=anchor); d.text(xy,s,font=font,fill=fill,anchor=anchor); return base
def paste_logo(base,w,xy,op=1.0):
    lg=LOGO.resize((w,int(LOGO.height*w/LOGO.width)),Image.LANCZOS)
    if op<1: lg.putalpha(lg.getchannel('A').point(lambda v:int(v*op)))
    base.alpha_composite(lg,xy); return base
def vignette(im,k=.55):
    a=np.asarray(im.convert('RGB')).astype(float); yy,xx=np.mgrid[0:im.height,0:im.width]
    v=1-k*(((xx-im.width/2)/(im.width*.7))**2+((yy-im.height/2)/(im.height*.7))**2); v=np.clip(v,.35,1)[:,:,None]; return Image.fromarray(np.clip(a*v,0,255).astype('uint8')).convert('RGBA')

def cover_slide(photo, home='WINKHEM HS 1', away='DES HS 2', score='4 – 0', sub='Heren 1 winnen overtuigend'):
    c=grade(cover(photo,W,H,.5,.2)); c=vignette(c,.5)
    # donkerblauwe wasem onderaan, zodat het glas leesbaar blijft
    g=Image.new('RGBA',c.size,(0,0,0,0)); gd=ImageDraw.Draw(g)
    for y in range(H//2,H): gd.line([(0,y),(W,y)],fill=(5,18,70,int(150*((y-H//2)/(H/2))**1.4)))
    c=Image.alpha_composite(c,g)
    c=glass(c,(36,36,262,150),radius=40,blur=22,alpha=40); c=paste_logo(c,150,(74,52)); 
    c=glass(c,(W-306,44,W-36,118),radius=37,blur=20,alpha=46); d=ImageDraw.Draw(c); d.text((W-171,81),'UITSLAG',font=f(FB,30),fill=WHITE,anchor='mm')
    c=glass(c,(48,H-560,W-48,H-60),radius=64,blur=34,alpha=36)
    c=text_glow(c,(W/2,H-390),score,f(FB,270),ACC,glow=(255,190,60),gr=18,ga=120)
    d=ImageDraw.Draw(c); d.line([(120,H-250),(W-120,H-250)],fill=(255,255,255,70),width=2)
    d.text((W/2,H-190),f'{home}   ·   {away}',font=f(FB,48),fill=WHITE,anchor='mm')
    d.text((W/2,H-125),sub,font=f(FM,36),fill=(215,228,255),anchor='mm')
    return c
def end_slide(photo):
    bg=cover(photo,W,H,.5,.4).filter(ImageFilter.GaussianBlur(10)); from PIL import ImageEnhance
    bg=ImageEnhance.Brightness(bg).enhance(.55); c=vignette(grade(bg),.5)
    g=Image.new('RGBA',c.size,(10,40,160,70)); c=Image.alpha_composite(c,g)
    c=glass(c,(64,100,W-64,H-80),radius=72,blur=36,alpha=40)
    c=paste_logo(c,500,((W-500)//2,170))
    c=text_glow(c,(W/2,590),'Zin om mee te spelen?',f(FB,66),WHITE,gr=10,ga=90); c=text_glow(c,(W/2,690),'Kom gratis meetrainen',f(FB,62),ACC,glow=(255,190,60),gr=12,ga=110)
    d=ImageDraw.Draw(c)
    for k,(a,b) in enumerate((('WANNEER','[dag en tijd]'),('WAAR','[sporthal]'))):
        y=770+k*105; c=glass(c,(150,y,W-150,y+90),radius=28,blur=18,alpha=30,edge=80); d=ImageDraw.Draw(c)
        d.text((190,y+45),a,font=f(FB,26),fill=ACC,anchor='lm'); d.text((420,y+45),b,font=f(FM,36),fill=WHITE,anchor='lm')
    d.text((W/2,1010),'Heren en dames, elk niveau',font=f(FM,36),fill=(215,228,255),anchor='mm'); d.text((W/2,1070),'@winkhem_volleybal',font=f(FB,40),fill=WHITE,anchor='mm')
    cl=CARAAD.resize((300,int(CARAAD.height*300/CARAAD.width)),Image.LANCZOS); c.alpha_composite(cl,((W-300)//2,1150)); d=ImageDraw.Draw(c); d.text((W/2,1130),'met dank aan onze sponsor',font=f(FM,26),fill=ACC,anchor='mm')
    return c
if __name__=='__main__':
    cover_slide(clean('p6',45,45,0,185)).convert('RGB').save(f'{OUT}/cover_glas.jpg',quality=93)
    end_slide(clean('p9')).convert('RGB').save(f'{OUT}/eind_glas.jpg',quality=93); print('ok')
