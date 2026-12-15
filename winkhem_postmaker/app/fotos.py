# Stijl 7 (natuurlijke kleuren) voor de wedstrijdpost: voorkant, actiefoto's en eindfoto.
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stijlen_kern import *
D='/userdata/wedstrijd/Wedstrijd 1'; OUTP='/userdata/wedstrijd/_post/foto'
import glob, os
SUBTXT='Heren 1 winnen overtuigend van DES 2'
FILES=sorted(glob.glob(D+'/*.jpeg'))
def photo(i):
    return ImageOps.exif_transpose(Image.open(FILES[i]).convert('RGB'))
def style7_voor(i,fx=.5,fy=.3,score=SCORE):
    SUB=SUBTXT
    c=grade(cover(photo(i),W,H,fx,fy)); c=ImageEnhance.Contrast(c).enhance(1.05).convert('RGBA'); c=vignette(c,.45)
    c=vgrad(c,H-560,H,(4,12,60),0,240); c.alpha_composite(lg(170),(50,44)); d=ImageDraw.Draw(c)
    d.text((W/2,H-330),score,font=f(FB,130),fill=WHITE,anchor='mm'); d.text((W/2,H-240),f'{HOME}   \u00b7   {AWAY}',font=f(FB,40),fill=WHITE,anchor='mm'); d.text((W/2,H-190),SUB,font=f(FM,30),fill=YEL,anchor='mm')
    pw,ph=440,84; x0=(W-pw)//2; y0=H-150
    d.rounded_rectangle((x0,y0,x0+pw,y0+ph),radius=ph//2,fill=WHITE)
    d.text((x0+pw/2-24,y0+ph/2),'Veeg voor de beelden',font=f(FB,30),fill=(4,12,60),anchor='mm')
    ax=x0+pw-62; ay=y0+ph/2; d.polygon([(ax,ay-13),(ax+22,ay),(ax,ay+13)],fill=(4,12,60))
    return c
def wm(c):
    l=lg(130); a=l.split()[3].point(lambda v:int(v*.8)); l.putalpha(a); c.alpha_composite(l,(44,H-44-l.height)); return c
def style7_foto(i,woord,fx=.5,fy=.4):
    c=grade(cover(photo(i),W,H,fx,fy)); c=ImageEnhance.Contrast(c).enhance(1.05).convert('RGBA'); c=vignette(c,.35); return wm(c)
SLIDES=[('01_voorkant',lambda: style7_voor(65,.5,.25)),
        ('03_aanval1',lambda: style7_foto(1,'AANVAL',.55,.25)),
        ('04_boven_het_net',lambda: style7_foto(14,'BOVEN HET NET',.6,.3)),
        ('05_smash',lambda: style7_foto(67,'SMASH',.6,.2)),
        ('06_blok',lambda: style7_foto(37,'BLOK',.55,.25)),
        ('07_aanval2',lambda: style7_foto(58,'AANVAL',.5,.3)),
        ('08_samen',lambda: style7_foto(38,'SAMEN',.55,.3)),
        ('09_fair_play',lambda: style7_foto(43,'FAIR PLAY',.5,.4))]
if __name__=='__main__':
    for n,fn in SLIDES: fn().convert('RGB').save(f'{OUTP}/{n}.jpg',quality=93); print('ok',n,flush=True)
    # eindfoto
    bg=cover(photo(49),W,H,.5,.4).filter(ImageFilter.GaussianBlur(8)); bg=ImageEnhance.Brightness(bg).enhance(.7); c=over(vignette(grade(bg),.6),(4,12,60,140))
    def pill(c,b): d=ImageDraw.Draw(c); d.rounded_rectangle(b,radius=34,outline=YEL+(255,),width=4); return url_text(c,b,WHITE,YEL)
    end_content(c,WHITE,YEL,None,pill).convert('RGB').save(f'{OUTP}/10_eind.jpg',quality=93); print('ok eind')
