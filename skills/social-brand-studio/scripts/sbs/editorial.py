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
    elif layout=='editorial-urban-emerald':
        aid=job['asset_bindings'].get(copy['id'])
        if not aid:raise StudioError('Urban emerald probe membutuhkan satu foto berizin.')
        meta,path=studio.asset_file(job['brand_id'],aid,kind='photo')
        if profile['constraints']['people_policy']=='no-identifiable-people' and meta['identifiable_people']:raise StudioError('Brand melarang orang yang dikenali.')
        scene=Scene(w,h,p['text'],fonts)
        with Image.open(path) as im:scene.image(cover(im,(w,h),direction['focal_point']))
        overlay=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(overlay)
        for y in range(240):d.line((0,y,w,y),fill=(20,22,19,round(215*(1-y/240))))
        for y in range(round(h*.45),h):
            t=min(1.0,(y-h*.45)/(h*.25))
            d.line((0,y,w,y),fill=(20,22,19,round(225*t)))
        scene.image(overlay)
        header(scene,profile,p['background'],body,job['created_at'][:4])
        stacked(scene,copy['headline'],60,round(h*.54),w-120,round(h*.26),display,p['background'],p['primary'],copy['emphasis_lines'],maximum=148,minimum=68)
        if copy['subhead']:scene.block(copy['subhead'],60,round(h*.80),w-140,86,serif,p['background'],'subhead',maximum=56,minimum=34)
        scene.rect((60,h-172,w-380,2),p['primary'])
        foot(scene,copy,body,p['background'],job)
    elif layout=='editorial-kinetic-run':
        aid=job['asset_bindings'].get(copy['id'])
        if not aid:raise StudioError('Kinetic run probe membutuhkan satu foto berizin.')
        meta,path=studio.asset_file(job['brand_id'],aid,kind='photo')
        if profile['constraints']['people_policy']=='no-identifiable-people' and meta['identifiable_people']:raise StudioError('Brand melarang orang yang dikenali.')
        scene=Scene(w,h,p['text'],fonts)
        with Image.open(path) as im:scene.image(cover(im,(w,h),direction['focal_point']))
        overlay=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(overlay)
        for y in range(220):d.line((0,y,w,y),fill=(22,22,21,round(180*(1-y/220))))
        for y in range(round(h*.30),h):
            t=min(1.0,(y-h*.30)/(h*.14))
            d.line((0,y,w,y),fill=(22,22,21,round(225*t)))
        scene.image(overlay)
        header(scene,profile,p['background'],body,job['created_at'][:4])
        stacked(scene,copy['headline'],60,round(h*.46),w-120,round(h*.31),display,p['background'],p['accent'],copy['emphasis_lines'],maximum=168,minimum=72)
        if copy['subhead']:
            scene.rect((60,round(h*.79),min(w-120,560),54),p['accent'],4)
            scene.block(copy['subhead'],78,round(h*.798),520,44,body,p['text'],'subhead',maximum=32,minimum=24)
        scene.rect((60,h-172,w-120,2),p['background'])
        foot(scene,copy,body,p['background'],job)
    elif layout=='editorial-studio-ad':
        aid=job['asset_bindings'].get(copy['id'])
        if not aid:raise StudioError('Studio ad probe membutuhkan satu foto berizin.')
        meta,path=studio.asset_file(job['brand_id'],aid,kind='photo')
        if profile['constraints']['people_policy']=='no-identifiable-people' and meta['identifiable_people']:raise StudioError('Brand melarang orang yang dikenali.')
        scene=Scene(w,h,p['text'],fonts)
        with Image.open(path) as im:scene.image(cover(im,(w,h),direction['focal_point']))
        overlay=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(overlay)
        for y in range(220):d.line((0,y,w,y),fill=(36,29,26,round(125*(1-y/220))))
        for y in range(round(h*.45),h):
            t=(y-h*.45)/(h*.55)
            d.line((0,y,w,y),fill=(36,29,26,round(195*t)))
        scene.image(overlay)
        scene.block(profile['name'],round(w/2-180),54,360,44,body,p['background'],'brand_name',maximum=26,minimum=22)
        scene.block(profile['industry'],round(w/2-220),92,440,36,body,p['background'],'brand_category',maximum=20,minimum=18)
        stacked(scene,copy['headline'],64,round(h*.50),w-128,round(h*.26),display,p['background'],p['background'],copy['emphasis_lines'],maximum=160,minimum=68)
        if copy['subhead']:scene.block(copy['subhead'],64,round(h*.77),w-128,90,serif,p['background'],'subhead',maximum=78,minimum=42)
        if direction['signature'] and profile['visual']['signature']=='pill':
            scene.rect((60,h-164,min(w-120,660),68),p['background'],34)
            scene.block(copy['cta'],86,h-148,min(w-172,608),46,body,p['text'],'cta',maximum=24,minimum=20)
            scene.block('STYLE STUDY\nNOT A CLIENT CAMPAIGN' if job['brief'].get('is_demo',False) else copy['id'].upper(),w-340,h-148,280,56,body,p['background'],'study_label' if job['brief'].get('is_demo',False) else 'post_id',maximum=20,minimum=18)
        else:
            foot(scene,copy,body,p['background'],job)
    elif layout=='editorial-swiss-grid':
        aid=job['asset_bindings'].get(copy['id'])
        if not aid:raise StudioError('Swiss grid probe membutuhkan satu foto berizin.')
        meta,path=studio.asset_file(job['brand_id'],aid,kind='photo')
        if profile['constraints']['people_policy']=='no-identifiable-people' and meta['identifiable_people']:raise StudioError('Brand melarang orang yang dikenali.')
        scene=Scene(w,h,p['background'],fonts)
        header(scene,profile,p['text'],body,job['created_at'][:4])
        scene.rect((60,116,w-120,2),p['text'])
        scene.rect((360,116,2,h-288),p['text'])
        scene.rect((60,round(h*.35),w-120,2),p['text'])
        stacked(scene,copy['headline'],60,140,w-120,round(h*.25),display,p['primary'],p['text'],copy['emphasis_lines'],maximum=132,minimum=58)
        pw,ph=w-440,round(h*.50)
        with Image.open(path) as im:scene.image(cover(im,(pw,ph),direction['focal_point']),(380,round(h*.365)))
        if copy['subhead']:scene.block(copy['subhead'],60,round(h*.38),275,260,body,p['text'],'subhead',maximum=24,minimum=18)
        scene.rect((60,h-172,w-120,2),p['text'])
        foot(scene,copy,body,p['text'],job)
    elif layout=='editorial-atelier-plum':
        aid=job['asset_bindings'].get(copy['id'])
        if not aid:raise StudioError('Atelier plum probe membutuhkan satu foto berizin.')
        meta,path=studio.asset_file(job['brand_id'],aid,kind='photo')
        if profile['constraints']['people_policy']=='no-identifiable-people' and meta['identifiable_people']:raise StudioError('Brand melarang orang yang dikenali.')
        scene=Scene(w,h,p['text'],fonts)
        with Image.open(path) as im:scene.image(cover(im,(w,h),direction['focal_point']))
        overlay=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(overlay)
        for y in range(round(h*.52)):d.line((0,y,w,y),fill=(58,16,38,round(235*(1-y/(h*.52)))))
        for y in range(round(h*.58),h):
            t=min(1.0,(y-h*.58)/(h*.18))
            d.line((0,y,w,y),fill=(58,16,38,round(242*t)))
        scene.image(overlay)
        scene.rect((42,42,w-84,2),p['primary'])
        scene.rect((42,h-44,w-84,2),p['primary'])
        header(scene,profile,p['background'],body,job['created_at'][:4])
        stacked(scene,copy['headline'],64,174,w-128,round(h*.30),display,p['background'],p['primary'],copy['emphasis_lines'],maximum=148,minimum=68)
        if copy['subhead']:scene.block(copy['subhead'],64,h-320,w-128,110,serif,p['background'],'subhead',maximum=68,minimum=34)
        if direction['signature'] and profile['visual']['signature']=='hairline':scene.signature('hairline',p['primary'],h-172)
        foot(scene,copy,body,p['background'],job)
    elif layout=='editorial-riso-lilac':
        aid=job['asset_bindings'].get(copy['id'])
        if not aid:raise StudioError('Riso lilac probe membutuhkan satu foto berizin.')
        meta,path=studio.asset_file(job['brand_id'],aid,kind='photo')
        if profile['constraints']['people_policy']=='no-identifiable-people' and meta['identifiable_people']:raise StudioError('Brand melarang orang yang dikenali.')
        scene=Scene(w,h,p['background'],fonts);paper(scene,p['background'])
        ov=Image.new('RGBA',(w,h),(0,0,0,0));od=ImageDraw.Draw(ov);r=240;cx,cy=w-180,220
        ac=tuple(int(p['accent'].lstrip('#')[i:i+2],16) for i in (0,2,4))
        od.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(*ac,185));scene.image(ov)
        header(scene,profile,p['text'],body,job['created_at'][:4])
        stacked(scene,copy['headline'],60,152,w-120,round(h*.25),display,p['text'],p['text'],copy['emphasis_lines'],maximum=140,minimum=60)
        scene.rect((72,round(h*.435),w-128,round(h*.415)),p['accent'],0)
        scene.rect((60,round(h*.425),w-128,round(h*.415)),p['text'],0)
        pw,ph=w-136,round(h*.415)-8
        with Image.open(path) as im:scene.image(cover(im,(pw,ph),direction['focal_point']),(64,round(h*.425)+4))
        if copy['subhead']:scene.block(copy['subhead'],60,round(h*.865),640,70,body,p['text'],'subhead',maximum=26,minimum=20)
        if direction['signature'] and profile['visual']['signature']=='halftone':scene.signature('halftone',p['accent'],round(h*.89))
        foot(scene,copy,body,p['text'],job)
    elif layout=='editorial-quiet-luxe':
        aid=job['asset_bindings'].get(copy['id'])
        if not aid:raise StudioError('Quiet luxe probe membutuhkan satu foto berizin.')
        meta,path=studio.asset_file(job['brand_id'],aid,kind='photo')
        if profile['constraints']['people_policy']=='no-identifiable-people' and meta['identifiable_people']:raise StudioError('Brand melarang orang yang dikenali.')
        scene=Scene(w,h,p['background'],fonts);paper(scene,p['background'])
        header(scene,profile,p['text'],body,job['created_at'][:4])
        scene.rect((60,114,w-120,2),p['primary'])
        pw,ph=w-160,round(h*.46)
        with Image.open(path) as im:scene.image(cover(im,(pw,ph),direction['focal_point']),(80,144))
        stacked(scene,copy['headline'],64,round(h*.60),w-128,round(h*.195),display,p['text'],p['text'],copy['emphasis_lines'],maximum=124,minimum=54)
        if copy['subhead']:scene.block(copy['subhead'],64,round(h*.805),w-240,68,serif,p['text'],'subhead',maximum=50,minimum=28)
        if direction['signature'] and profile['visual']['signature']=='bracket':scene.signature('bracket',p['primary'],round(h*.83))
        foot(scene,copy,body,p['text'],job)
    elif layout=='editorial-organic-form':
        aid=job['asset_bindings'].get(copy['id'])
        if not aid:raise StudioError('Organic form probe membutuhkan satu foto berizin.')
        meta,path=studio.asset_file(job['brand_id'],aid,kind='photo')
        if profile['constraints']['people_policy']=='no-identifiable-people' and meta['identifiable_people']:raise StudioError('Brand melarang orang yang dikenali.')
        scene=Scene(w,h,p['background'],fonts);paper(scene,p['background'])
        header(scene,profile,p['text'],body,job['created_at'][:4])
        stacked(scene,copy['headline'],60,142,w-120,round(h*.23),display,p['text'],p['primary'],copy['emphasis_lines'],maximum=132,minimum=54)
        pw,ph=w-120,round(h*.415)
        with Image.open(path) as im:
            crop=cover(im,(pw,ph),direction['focal_point']).convert('RGBA')
            mask=Image.new('L',(pw,ph),0);ImageDraw.Draw(mask).rounded_rectangle((0,0,pw,ph),round(pw*.08),fill=255)
            crop.putalpha(mask);scene.image(crop,(60,round(h*.385)))
        if copy['subhead']:scene.block(copy['subhead'],60,round(h*.82),660,68,serif,p['text'],'subhead',maximum=48,minimum=28)
        if direction['signature'] and profile['visual']['signature']=='organic':scene.signature('organic',p['primary'],round(h*.845))
        foot(scene,copy,body,p['text'],job)
    elif layout=='editorial-y2k-pop':
        aid=job['asset_bindings'].get(copy['id'])
        if not aid:raise StudioError('Y2K pop probe membutuhkan satu foto berizin.')
        meta,path=studio.asset_file(job['brand_id'],aid,kind='photo')
        if profile['constraints']['people_policy']=='no-identifiable-people' and meta['identifiable_people']:raise StudioError('Brand melarang orang yang dikenali.')
        scene=Scene(w,h,p['text'],fonts)
        with Image.open(path) as im:scene.image(cover(im,(w,h),direction['focal_point']))
        overlay=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(overlay)
        for y in range(round(h*.46)):d.line((0,y,w,y),fill=(11,15,46,round(220*(1-y/(h*.46)))))
        for y in range(round(h*.55),h):
            t=min(1.0,(y-h*.55)/(h*.20))
            d.line((0,y,w,y),fill=(11,15,46,round(235*t)))
        scene.image(overlay)
        scene.rect((44,44,w-88,3),p['primary'])
        header(scene,profile,p['background'],body,job['created_at'][:4])
        stacked(scene,copy['headline'],60,164,w-120,round(h*.28),display,p['background'],p['primary'],copy['emphasis_lines'],maximum=144,minimum=62)
        if copy['subhead']:
            scene.rect((60,round(h*.78),min(w-120,640),64),p['primary'],12)
            scene.block(copy['subhead'],84,round(h*.792),592,46,body,p['text'],'subhead',maximum=30,minimum=22)
        if direction['signature'] and profile['visual']['signature']=='chrome':scene.signature('chrome',p['primary'],round(h*.81))
        foot(scene,copy,body,p['background'],job)
    elif layout=='editorial-bauhaus-mod':
        aid=job['asset_bindings'].get(copy['id'])
        if not aid:raise StudioError('Bauhaus mod probe membutuhkan satu foto berizin.')
        meta,path=studio.asset_file(job['brand_id'],aid,kind='photo')
        if profile['constraints']['people_policy']=='no-identifiable-people' and meta['identifiable_people']:raise StudioError('Brand melarang orang yang dikenali.')
        scene=Scene(w,h,p['background'],fonts);paper(scene,p['background'])
        scene.rect((0,0,w,round(h*.36)),p['primary'])
        header(scene,profile,p['text'],body,job['created_at'][:4])
        stacked(scene,copy['headline'],60,136,w-120,round(h*.23),display,p['text'],p['text'],copy['emphasis_lines'],maximum=136,minimum=58)
        pw,ph=w-120,round(h*.44)
        with Image.open(path) as im:scene.image(cover(im,(pw,ph),direction['focal_point']),(60,round(h*.375)))
        if copy['subhead']:scene.block(copy['subhead'],60,round(h*.83),w-240,64,serif,p['text'],'subhead',maximum=46,minimum=26)
        if direction['signature'] and profile['visual']['signature']=='bauhaus':scene.signature('bauhaus',p['primary'],round(h*.85))
        foot(scene,copy,body,p['text'],job)
    else:raise StudioError('Unknown editorial composition.')
    return finish_scene(scene,job,direction,copy,out,fonts,meta)
