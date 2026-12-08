"""Art-directed v2 compositions. Reference grammar, not a universal four-card template.

Images remain independent assets. Typography is exact, and these compositions are
style probes until the user approves the actual image. No claim of style fidelity
is inferred from a passing technical check.
"""
from __future__ import annotations
import copy as copy_module
import math
import random
from PIL import Image, ImageDraw, ImageFilter, ImageOps
from .core import StudioError, hex_contrast
from .render import Scene, FORMATS, cover, finish_scene


def curve(scene, points, color, width=28):
    """One continuous multi-cubic brand gesture, not a random clipped arc."""
    segments=[];start=points[0];path=f'M {start[0]} {start[1]}'
    for i in range(1,len(points),3):
        p0=start;p1,p2,p3=points[i:i+3]
        path+=f' C {p1[0]} {p1[1]} {p2[0]} {p2[1]} {p3[0]} {p3[1]}'
        for n in range(81):
            t=n/80;q=1-t
            segments.append((q**3*p0[0]+3*q*q*t*p1[0]+3*q*t*t*p2[0]+t**3*p3[0],q**3*p0[1]+3*q*q*t*p1[1]+3*q*t*t*p2[1]+t**3*p3[1]))
        start=p3
    scale=3;layer=Image.new('RGBA',(scene.w*scale,scene.h*scale),(0,0,0,0));draw=ImageDraw.Draw(layer)
    scaled=[(round(x*scale),round(y*scale)) for x,y in segments]
    draw.line(scaled,fill=color,width=width*scale,joint='curve')
    radius=width*scale/2
    for x,y in scaled:draw.ellipse((x-radius,y-radius,x+radius,y+radius),fill=color)
    small=layer.resize((scene.w,scene.h),Image.Resampling.LANCZOS)
    scene.canvas.paste(small,(0,0),small)
    scene.svg_ops.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>')
    scene.operations.append({'op':'gesture','path':path,'color':color,'width':width})


def paper(scene,color):
    rgb=tuple(int(color[i:i+2],16) for i in (1,3,5));rng=random.Random(47)
    tile=Image.new('RGB',(128,128));pixels=[]
    for i in range(128*128):
        d=rng.choice((-2,-1,0,0,0,1,2));pixels.append(tuple(max(0,min(255,v+d)) for v in rgb))
    tile.putdata(pixels);sheet=Image.new('RGB',(scene.w,scene.h),color)
    for y in range(0,scene.h,128):
        for x in range(0,scene.w,128):sheet.paste(tile,(x,y))
    scene.image(sheet)


def header(scene,profile,color,body,edition):
    scene.block(profile['name'],60,58,320,42,body,color,'brand_name',maximum=28,minimum=24)
    scene.block(profile['industry'],430,62,390,64,body,color,'brand_category',maximum=24,minimum=22)
    scene.block(edition,938,62,82,36,body,color,'edition',maximum=24,minimum=24)


def stacked(scene,text,x,top,max_width,max_height,token,foreground,highlight,emphasis=(),maximum=188,minimum=80,labels=False):
    lines=text.split('\n')
    if any(not line.strip() for line in lines):raise StudioError('Headline editorial tidak memakai baris kosong.')
    chosen=None
    for size in range(maximum,minimum-1,-1):
        f=scene.font(token,size);bbs=[f.getbbox(line,anchor='ls') for line in lines]
        cap=max(b[3]-b[1] for b in bbs);step=round(cap*1.075)+(14 if labels else 0)
        if max(f.getlength(line) for line in lines)<=max_width-(40 if labels else 0) and (len(lines)-1)*step+cap<=max_height:
            chosen=size,f,bbs,step;break
    if chosen is None:raise StudioError('Headline editorial terlalu panjang. Ringkas dan setujui ulang, jangan paksa kecil.')
    size,font,bbs,step=chosen
    first=-min(b[1] for b in bbs)
    for i,line in enumerate(lines):
        baseline=round(top+first+i*step)
        if labels:
            ink=highlight
            b=font.getbbox(line,anchor='ls');yy=baseline+b[1]-14
            scene.rect((x-14,yy,math.ceil(font.getlength(line))+36,b[3]-b[1]+30),ink,0)
            color=foreground
        else:color=highlight if i in emphasis else foreground
        scene.text(line,x,baseline,token,size,color,'headline')
    return round(top+first+(len(lines)-1)*step)


def foot(scene,copy,body,color,job):
    scene.block(copy['cta'],60,scene.h-155,680,100,body,color,'cta',maximum=28,minimum=24)
    label='STYLE STUDY\nNOT A CLIENT CAMPAIGN' if job['brief'].get('is_demo',False) else copy['id'].upper()
    scene.block(label,scene.w-355,scene.h-118,295,64,body,color,'study_label' if job['brief'].get('is_demo',False) else 'post_id',maximum=22,minimum=22)


def render_editorial(studio,job,direction,copy,out,fonts):
    w,h=FORMATS[job['brief']['format']]
    if job['brief']['format'] not in ('portrait-3x4','portrait-4x5'):
        raise StudioError('Editorial v2 compositions currently support portrait 3:4/4:5. Use a standard layout for square/story.')
    profile=copy_module.deepcopy(job['brand_snapshot']['profile'])
    if job['brief'].get('palette_override'):profile['visual']['palette'].update(job['brief']['palette_override'])
    p=profile['visual']['palette'];typ=profile['visual']['typography'];body=typ['body'];display=typ['display'];serif=typ['serif']
    layout=direction['layout'];meta=None
    if layout=='editorial-bold-photo':
        aid=job['asset_bindings'].get(copy['id'])
        if not aid:raise StudioError('Bold editorial probe membutuhkan satu foto berizin.')
        meta,path=studio.asset_file(job['brand_id'],aid,kind='photo')
        if profile['constraints']['people_policy']=='no-identifiable-people' and meta['identifiable_people']:raise StudioError('Brand melarang orang yang dikenali.')
        scene=Scene(w,h,p['text'],fonts)
        with Image.open(path) as im:scene.image(cover(im,(w,h),direction['focal_point']))
        overlay=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(overlay)
        for x in range(w):
            # Protect left-side copy without muddying the photograph on the right.
            opacity=round(58*max(0,1-x/(w*.6)))
            d.line((x,0,x,h),fill=(0,0,0,opacity))
        for y in range(180):d.line((0,y,w,y),fill=(0,0,0,round(130*(1-y/180))))
        for y in range(h-300,h):d.line((0,y,w,y),fill=(0,0,0,round(150*(y-(h-300))/300)))
        scene.image(overlay)
        if direction['signature'] and profile['visual']['signature']=='loop':
            yy=h*.68
            curve(scene,[(-75,yy+180),(150,yy-100),(670,yy-80),(480,yy+190),(365,yy+400),(680,yy+235),(860,yy+85),(1000,yy-45),(1120,yy-50),(1190,yy-85)],p['primary'],34)
        if direction['signature'] and profile['visual']['signature'] in ('underline','asterisk'):
            scene.signature(profile['visual']['signature'],p['primary'],h-390)
        header(scene,profile,p['background'],body,job['created_at'][:4])
        stacked(scene,copy['headline'],60,176,590,min(720,h*.53),display,p['background'],p['primary'],copy['emphasis_lines'],maximum=192)
        if copy['subhead']:scene.block(copy['subhead'],60,h-355,600,110,body,p['background'],'subhead',maximum=36,minimum=30)
        foot(scene,copy,body,p['background'],job)
    elif layout=='editorial-warm-collage':
        aid=job['asset_bindings'].get(copy['id'])
        if not aid:raise StudioError('Warm editorial probe membutuhkan satu foto berizin.')
        meta,path=studio.asset_file(job['brand_id'],aid,kind='photo')
        if profile['constraints']['people_policy']=='no-identifiable-people' and meta['identifiable_people']:raise StudioError('Brand melarang orang yang dikenali.')
        scene=Scene(w,h,p['background'],fonts);paper(scene,p['background'])
        photo_h=round(h*.58)
        with Image.open(path) as im:
            photograph=cover(im,(730,photo_h),direction['focal_point'])
            frame=ImageOps.expand(photograph,border=14,fill=p['background']).convert('RGBA').rotate(-4.5,resample=Image.Resampling.BICUBIC,expand=True)
            shadow=Image.new('RGBA',(frame.width+44,frame.height+44),(0,0,0,0))
            shadow.paste((0,0,0,40),(22,22,frame.width+22,frame.height+22),frame.getchannel('A'))
            shadow=shadow.filter(ImageFilter.GaussianBlur(12))
            scene.image(shadow,(274,205));scene.image(frame,(284,195))
            if direction.get('detail_crop'):
                dc=direction['detail_crop'];box=(round(im.width*dc[0]),round(im.height*dc[1]),round(im.width*dc[2]),round(im.height*dc[3]))
                if box[0]>=box[2] or box[1]>=box[3]:raise StudioError('Detail crop terlalu kecil pada foto ini; pilih area yang bermakna.')
                detail=ImageOps.grayscale(cover(im.crop(box),(195,215),(.5,.5))).convert('RGB')
                strip=ImageOps.expand(detail,border=10,fill=p['background']).convert('RGBA').rotate(8,resample=Image.Resampling.BICUBIC,expand=True)
                scene.image(strip,(788,h-440))
        header(scene,profile,p['text'],body,job['created_at'][:4])
        scene.block(copy.get('annotation',''),730,138,290,80,serif,p['accent'],'annotation',maximum=58,minimum=44)
        end=stacked(scene,copy['headline'],74,270,655,h*.43,display,p['background'],p['text'],maximum=178,labels=True)
        # Red gesture sits below the lettering, not through the subject's face.
        if direction['signature'] and profile['visual']['signature']=='underline':
            curve(scene,[(56,end+47),(220,end+20),(505,end+36),(708,end+12)],p['accent'],10)
            curve(scene,[(152,h-420),(206,h-458),(260,h-450),(303,h-432)],p['accent'],5)
            ImageDraw.Draw(scene.canvas).line((277,h-454,303,h-432,271,h-426),fill=p['accent'],width=5)
            scene.svg_ops.append(f'<polyline points="277,{h-454} 303,{h-432} 271,{h-426}" fill="none" stroke="{p["accent"]}" stroke-width="5"/>')
        elif direction['signature'] and profile['visual']['signature']!='none':
            scene.signature(profile['visual']['signature'],p['accent'],h-430)
        scene.rect((0,h-155,w,155),p['background'])
        if copy['subhead']:scene.block(copy['subhead'],60,h-285,620,100,body,p['text'],'subhead',maximum=37,minimum=30)
        foot(scene,copy,body,p['text'],job)
    elif layout=='editorial-type':
        bg={'dark':p['text'],'light':p['background'],'primary':p['primary'],'accent':p['accent']}[direction['variant']]
        fg=max((p['text'],p['background']),key=lambda c:hex_contrast(c,bg))
        scene=Scene(w,h,bg,fonts)
        header(scene,profile,fg,body,job['created_at'][:4])
        scene.block(copy['headline'],60,170,w-120,h*.33,display,fg,'headline',maximum=430,minimum=140)
        scene.block(copy['subhead'],60,h*.40,w-120,h*.38,serif,fg,'subhead',maximum=218,minimum=94)
        if direction['signature'] and profile['visual']['signature']=='loop':
            curve(scene,[(-85,h-205),(145,h-550),(765,h-605),(540,h-260),(420,h-70),(690,h-135),(815,h-300),(1005,h-475),(1120,h-475),(1190,h-500)],p['primary'],36)
        if direction['signature'] and profile['visual']['signature'] in ('underline','asterisk'):
            scene.signature(profile['visual']['signature'],p['primary'],h-315)
        foot(scene,copy,body,fg,job)
    else:raise StudioError('Unknown editorial composition.')
    return finish_scene(scene,job,direction,copy,out,fonts,meta)
