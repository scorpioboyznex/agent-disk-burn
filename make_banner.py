#!/usr/bin/env python3
"""Neon-blue MetaClean-style banner + demo GIF for agent-disk-burn."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1280,640
B='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; R='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
CYAN=(0,229,255); BLUE=(0,150,255); WHITE=(240,250,255); RED=(255,45,85); GREEN=(0,255,170); YELLOW=(255,210,80); MUTED=(150,205,255); ORANGE=(255,140,0)
def f(p,s): return ImageFont.truetype(p,s)
def base(w,h):
    im=Image.new('RGB',(w,h),(2,8,24)); glow=Image.new('RGB',(w,h),(0,0,0)); gd=ImageDraw.Draw(glow)
    gd.ellipse([-300,-250,w//2,h-90],fill=(0,60,140)); gd.ellipse([w-580,250,w+220,h+260],fill=(0,40,120)); gd.ellipse([350,100,950,600],fill=(0,80,160))
    im=Image.blend(im,Image.blend(im,glow.filter(ImageFilter.GaussianBlur(120)),.9),.85)
    d=ImageDraw.Draw(im,'RGBA')
    for x in range(0,w,72): d.line([(x,0),(x-220,h)],fill=(0,200,255,16),width=2)
    for y in range(0,h,72): d.line([(0,y),(w,y)],fill=(0,200,255,9),width=1)
    d.rounded_rectangle([8,8,w-8,h-8],radius=28,outline=CYAN+(255,),width=3)
    return im
def center(im,text,y,font,fill,glowc=None):
    d=ImageDraw.Draw(im,'RGBA'); w=d.textlength(text,font=font); x=(im.width-w)/2
    if glowc:
        g=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(g).text((x,y),text,font=font,fill=glowc+(255,))
        im.paste(Image.alpha_composite(im.convert('RGBA'),g.filter(ImageFilter.GaussianBlur(16))).convert('RGB'),(0,0))
    ImageDraw.Draw(im,'RGBA').text((x,y),text,font=font,fill=fill+(255,))
im=base(W,H); d=ImageDraw.Draw(im,'RGBA')
font=f(B,30); t='AI AGENT SSD AUDIT · FREE · OPEN SOURCE'; w=d.textlength(t,font=font); x0=(W-w)/2-28
d.rounded_rectangle([x0,52,x0+w+56,116],radius=32,outline=CYAN+(255,),width=3,fill=(0,40,80,170)); d.text(((W-w)/2,66),t,font=font,fill=CYAN+(255,))
center(im,'agent-disk-burn',140,f(B,104),WHITE,BLUE)
center(im,'287 GB written. For a 25 MB log.',282,f(B,56),RED,(160,0,50))
center(im,'Is your AI agent burning your SSD?',360,f(R,44),MUTED)
pills=[('COOL',GREEN),('WARM',YELLOW),('BURNING',RED)]; font=f(B,38)
widths=[d.textlength(p,font=font)+64 for p,_ in pills]; x=(W-sum(widths)-40)/2
for (p,c),pw in zip(pills,widths):
    d.rounded_rectangle([x,448,x+pw,522],radius=37,outline=c+(255,),width=3,fill=(2,16,40,220))
    d.text((x+(pw-d.textlength(p,font=font))/2,464),p,font=font,fill=c+(255,)); x+=pw+20
center(im,'SCORPIO BOYZ NEX',556,f(B,28),MUTED)
os.makedirs(os.path.expanduser('~/workspace/agent-disk-burn/docs'),exist_ok=True)
im.save(os.path.expanduser('~/workspace/agent-disk-burn/docs/banner.png')); im.save(os.path.expanduser('~/workspace/agent-disk-burn/docs/social-preview.png'))
# demo GIF 640x800 portrait-ish frames
frames=[]
scenes=[('287 GB written.',RED,'for a 25 MB log'),('Your agent rewrites','WHITE','the whole log. Every second.'),('agent-disk-burn',CYAN,'audits every agent log'),('VERDICT: BURNING',RED,'94 GB/hour rewrite risk'),('Cap it. Cool it.',GREEN,'one command, zero deps')]
for title,col,sub in scenes:
    fr=base(640,800)
    center(fr,title if isinstance(title,str) else title,300,f(B,52),WHITE if col=='WHITE' else col,BLUE)
    center(fr,sub,390,f(R,34),MUTED); center(fr,'SCORPIO BOYZ NEX',700,f(B,24),MUTED)
    frames.append(fr)
frames[0].save(os.path.expanduser('~/workspace/agent-disk-burn/docs/demo.gif'),save_all=True,append_images=frames[1:],duration=900,loop=0)
print('banner+gif done')
