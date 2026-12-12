"""Deterministic raster + editable SVG compositor; never asks an image model to spell copy."""
from __future__ import annotations

import base64
import copy as copy_module
import html
import io
import math
import shutil
import uuid
from pathlib import Path

from PIL import Image, ImageCms, ImageDraw, ImageFont, ImageOps
from fontTools.ttLib import TTFont

from .core import ASSETS, StudioError, atomic_json, digest, file_hash, hex_contrast, now

FORMATS = {'portrait-4x5': (1080, 1350), 'portrait-3x4': (1080, 1440),
           'square': (1080, 1080), 'story-9x16': (1080, 1920)}
BUNDLED = {'bundled:condensed': 'BarlowCondensed-Bold.ttf', 'bundled:sans': 'Barlow-Regular.ttf',
           'bundled:serif': 'InstrumentSerif-Italic.ttf', 'bundled:impact': 'Anton-Regular.ttf', 'bundled:ui': 'Geist[wght].ttf',
           'bundled:slab': 'Arvo-Bold.ttf', 'bundled:script': 'KaushanScript-Regular.ttf',
           'bundled:brush': 'Knewave-Regular.ttf', 'bundled:marker': 'CaveatBrush-Regular.ttf',
           'bundled:tight': 'InterTight-Bold.ttf', 'bundled:swiss': 'SpaceGrotesk-Bold.ttf',
           'bundled:mono': 'SpaceMono-Bold.ttf', 'bundled:didone': 'BodoniModa-Bold.ttf',
           'bundled:syne': 'Syne-ExtraBold.ttf', 'bundled:cormorant': 'CormorantGaramond-SemiBold.ttf',
           'bundled:fraunces': 'Fraunces-Bold.ttf', 'bundled:chakra': 'ChakraPetch-Bold.ttf',
           'bundled:bricolage': 'BricolageGrotesque-ExtraBold.ttf'}
SRGB = ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()


def normalize(s):
    return ' '.join(s.split())


def to_srgb(image):
    image = ImageOps.exif_transpose(image)
    if image.info.get('icc_profile'):
        try:
            profile = ImageCms.ImageCmsProfile(io.BytesIO(image.info['icc_profile']))
            image = ImageCms.profileToProfile(image.convert('RGB'), profile, ImageCms.createProfile('sRGB'), outputMode='RGB')
        except Exception as e:
            raise StudioError('Profil warna aset tidak terbaca. Konversi aset ke sRGB lalu import ulang.') from e
    return image.convert('RGB')


def cover(image, size, focal=(.5, .5)):
    image = to_srgb(image)
    iw, ih = image.size; w, h = size
    scale = max(w / iw, h / ih)
    image = image.resize((math.ceil(iw * scale), math.ceil(ih * scale)), Image.Resampling.LANCZOS)
    left = round((image.width - w) * focal[0]); top = round((image.height - h) * focal[1])
    return image.crop((left, top, left + w, top + h))


class Scene:
    def __init__(self, width, height, background, fonts):
        self.w, self.h = width, height
        self.canvas = Image.new('RGB', (width, height), background)
        self.svg_ops = [f'<rect width="{width}" height="{height}" fill="{background}"/>']
        self.texts, self.fonts, self.used_fonts = [], fonts, set()
        self.operations = []

    def rect(self, box, fill, radius=0):
        x, y, w, h = map(int, box)
        draw = ImageDraw.Draw(self.canvas)
        draw.rounded_rectangle((x, y, x + w, y + h), radius, fill=fill)
        self.svg_ops.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}"/>')
        self.operations.append({'op': 'rect', 'box': [x, y, w, h], 'fill': fill, 'radius': radius})

    def image(self, image, xy=(0, 0)):
        x, y = map(int, xy)
        buffer = io.BytesIO()
        if image.mode == 'RGBA':
            image.save(buffer, 'PNG'); mime = 'image/png'
            self.canvas.paste(image, (x, y), image)
        else:
            image = image.convert('RGB')
            image.save(buffer, 'JPEG', quality=94); mime = 'image/jpeg'
            self.canvas.paste(image, (x, y))
        data = base64.b64encode(buffer.getvalue()).decode()
        self.svg_ops.append(f'<image x="{x}" y="{y}" width="{image.width}" height="{image.height}" href="data:{mime};base64,{data}"/>')
        self.operations.append({'op': 'image', 'box': [x, y, image.width, image.height], 'note': 'Embedded in SVG; source asset ID is in manifest.'})

    def signature(self, kind, color, y):
        draw = ImageDraw.Draw(self.canvas)
        if kind == 'none':
            return
        if kind == 'loop':
            pts = []
            p = [(self.w * .86, y - 120), (self.w * .56, y - 340), (self.w * 1.28, y + 160), (self.w * .94, y + 190)]
            for i in range(161):
                t = i / 160; q = 1 - t
                pts.append((q**3*p[0][0]+3*q*q*t*p[1][0]+3*q*t*t*p[2][0]+t**3*p[3][0], q**3*p[0][1]+3*q*q*t*p[1][1]+3*q*t*t*p[2][1]+t**3*p[3][1]))
            draw.line(pts, fill=color, width=18, joint='curve')
            d = f'M {p[0][0]} {p[0][1]} C {p[1][0]} {p[1][1]}, {p[2][0]} {p[2][1]}, {p[3][0]} {p[3][1]}'
            self.svg_ops.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="18" stroke-linecap="round"/>')
        elif kind == 'underline':
            pts = [(self.w * .76, y), (self.w * .88, y - 20), (self.w * .94, y - 8)]
            draw.line(pts, fill=color, width=10)
            self.svg_ops.append(f'<polyline points="{" ".join(f"{x},{yy}" for x, yy in pts)}" fill="none" stroke="{color}" stroke-width="10"/>')
        elif kind == 'asterisk':
            cx, cy, r = self.w * .88, y, 44
            for a in (0, math.pi/3, 2*math.pi/3):
                x1,y1 = cx-math.cos(a)*r,cy-math.sin(a)*r
                x2,y2 = cx+math.cos(a)*r,cy+math.sin(a)*r
                draw.line((x1,y1,x2,y2), fill=color, width=9)
                self.svg_ops.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="9"/>')
        elif kind == 'pill':
            x1, x2 = round(self.w * .68), round(self.w * .94)
            draw.rounded_rectangle((x1, y - 16, x2, y + 16), 16, fill=color)
            self.svg_ops.append(f'<rect x="{x1}" y="{y - 16}" width="{x2 - x1}" height="32" rx="16" fill="{color}"/>')
        elif kind == 'grid':
            cx, cy, r = round(self.w * .90), round(y), 24
            draw.line((cx - r, cy, cx + r, cy), fill=color, width=4)
            draw.line((cx, cy - r, cx, cy + r), fill=color, width=4)
            self.svg_ops.append(f'<line x1="{cx-r}" y1="{cy}" x2="{cx+r}" y2="{cy}" stroke="{color}" stroke-width="4"/><line x1="{cx}" y1="{cy-r}" x2="{cx}" y2="{cy+r}" stroke="{color}" stroke-width="4"/>')
        elif kind == 'hairline':
            x1, x2 = round(self.w * .06), round(self.w * .94)
            draw.line((x1, round(y), x2, round(y)), fill=color, width=2)
            self.svg_ops.append(f'<line x1="{x1}" y1="{round(y)}" x2="{x2}" y2="{round(y)}" stroke="{color}" stroke-width="2"/>')
        elif kind == 'halftone':
            cx, cy = round(self.w * .88), round(y)
            for row in range(-1, 2):
                for col in range(-1, 2):
                    px, py = cx + col * 20, cy + row * 20
                    draw.ellipse((px - 5, py - 5, px + 5, py + 5), fill=color)
                    self.svg_ops.append(f'<circle cx="{px}" cy="{py}" r="5" fill="{color}"/>')
        elif kind == 'bracket':
            x1, y1, x2, y2, arm = round(self.w * .85), round(y - 22), round(self.w * .94), round(y + 22), 20
            for pts in (((x1, y1 + arm), (x1, y1), (x1 + arm, y1)), ((x2 - arm, y2), (x2, y2), (x2, y2 - arm))):
                draw.line(pts, fill=color, width=3)
                self.svg_ops.append(f'<polyline points="{" ".join(f"{px},{py}" for px, py in pts)}" fill="none" stroke="{color}" stroke-width="3"/>')
        elif kind == 'organic':
            p = [(self.w * .78, y + 12), (self.w * .84, y - 24), (self.w * .90, y + 20), (self.w * .94, y - 8)]
            pts = []
            for i in range(61):
                t = i / 60; q = 1 - t
                pts.append((q**3*p[0][0]+3*q*q*t*p[1][0]+3*q*t*t*p[2][0]+t**3*p[3][0], q**3*p[0][1]+3*q*q*t*p[1][1]+3*q*t*t*p[2][1]+t**3*p[3][1]))
            draw.line(pts, fill=color, width=7, joint='curve')
            d = f'M {p[0][0]:.1f} {p[0][1]:.1f} C {p[1][0]:.1f} {p[1][1]:.1f}, {p[2][0]:.1f} {p[2][1]:.1f}, {p[3][0]:.1f} {p[3][1]:.1f}'
            self.svg_ops.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="7" stroke-linecap="round"/>')
        elif kind == 'chrome':
            cx, cy, r, ri = round(self.w * .89), round(y), 26, 7
            poly = [(cx, cy - r), (cx + ri, cy - ri), (cx + r, cy), (cx + ri, cy + ri), (cx, cy + r), (cx - ri, cy + ri), (cx - r, cy), (cx - ri, cy - ri)]
            draw.polygon(poly, fill=color)
            self.svg_ops.append(f'<polygon points="{" ".join(f"{px},{py}" for px, py in poly)}" fill="{color}"/>')
        elif kind == 'bauhaus':
            cx, cy, r = round(self.w * .88), round(y), 22
            draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=color)
            self.svg_ops.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}"/>')
        self.operations.append({'op': 'signature', 'kind': kind, 'color': color, 'y': y})

    def font(self, token, size):
        if token not in self.fonts:
            raise StudioError('Font token tidak ditemukan.')
        return ImageFont.truetype(str(self.fonts[token]['path']), int(size))

    def _contrast(self, text, font, x, baseline, bbox, color):
        l,t,r,b = bbox; width,height = max(1,r-l),max(1,b-t)
        mask = Image.new('L',(width,height),0)
        ImageDraw.Draw(mask).text((x-l,baseline-t),text,font=font,anchor='ls',fill=255)
        crop = self.canvas.crop(bbox).convert('RGB')
        samples=[]
        for yy in range(0,height,4):
            for xx in range(0,width,4):
                if mask.getpixel((xx,yy)) > 200:
                    rgb=crop.getpixel((xx,yy))
                    samples.append(hex_contrast(color, '#%02x%02x%02x' % rgb))
        return round(sorted(samples)[int((len(samples)-1)*.1)],3) if samples else 0

    def text(self, text, x, baseline, token, size, color, source, essential=True):
        if not text:
            return
        meta = self.fonts[token]
        missing = {c for c in text if not c.isspace() and ord(c) not in meta['cmap']}
        if missing:
            raise StudioError('Font tidak mendukung karakter: ' + ''.join(sorted(missing)) + '. Import font berlisensi yang sesuai.')
        font = self.font(token,size)
        b=font.getbbox(text,anchor='ls')
        bbox=tuple(round(v) for v in (x+b[0],baseline+b[1],x+b[2],baseline+b[3]))
        ratio=self._contrast(text,font,x,baseline,bbox,color)
        ImageDraw.Draw(self.canvas).text((x,baseline),text,font=font,anchor='ls',fill=color)
        family=meta['family']; self.used_fonts.add(token)
        self.svg_ops.append(f'<text x="{x}" y="{baseline}" font-family="{family}" font-size="{size}" fill="{color}" xml:space="preserve">{html.escape(text)}</text>')
        self.texts.append({'text':text,'source':source,'font_token':token,'size':size,'color':color,
                           'baseline':[x,baseline],'bbox':list(bbox),'essential':essential,
                           'contrast_p10':ratio,'contrast_target':3.0 if source=='headline' else 4.5})

    def fit(self, text, token, width, height, maximum, minimum):
        for size in range(int(maximum),int(minimum)-1,-1):
            font=self.font(token,size)
            lines=[]
            if '\n' in text:
                # Explicitly approved line breaks are hard constraints: shrink to fit,
                # never silently reflow one approved line into multiple emphasis lines.
                lines=text.split('\n')
            else:
                for paragraph in text.split('\n'):
                    if not paragraph.strip():
                        lines.append('');continue
                    line=''
                    for word in paragraph.split():
                        candidate=(line+' '+word).strip()
                        if font.getlength(candidate)<=width:
                            line=candidate
                        else:
                            if line:lines.append(line)
                            line=word
                    if line:lines.append(line)
            if not lines:lines=['']
            bbs=[font.getbbox(line or 'H',anchor='ls') for line in lines]
            step=math.ceil(size*1.04)
            total=(len(lines)-1)*step+max(b[3] for b in bbs)-min(b[1] for b in bbs)
            if all(font.getlength(line)<=width for line in lines) and total<=height:
                return size,lines,step,-min(b[1] for b in bbs),total
        raise StudioError(f'Teks tidak muat pada ukuran minimal {minimum}px: {text[:75]!r}. Singkatkan copy dan minta persetujuan ulang; tidak ada pemotongan diam-diam.')

    def block(self,text,x,top,width,height,token,color,source,maximum=150,minimum=64,emphasis=(),emphasis_color=None):
        if not text:return 0
        size,lines,step,offset,total=self.fit(text,token,width,height,maximum,minimum)
        # Emphasis indexes refer to final explicit lines. Use explicit line breaks for predictable emphasis.
        for i,line in enumerate(lines):
            self.text(line,x,round(top+offset+i*step),token,size,emphasis_color if i in emphasis and emphasis_color else color,source)
        return total

    def svg(self):
        css=[]
        for token in sorted(self.used_fonts):
            f=self.fonts[token]
            b64=base64.b64encode(f['path'].read_bytes()).decode()
            css.append(f'@font-face{{font-family:"{f["family"]}";src:url(data:font/ttf;base64,{b64}) format("truetype");font-weight:normal;font-style:normal;}}')
        return f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}"><defs><style>{"".join(css)}</style></defs>{"".join(self.svg_ops)}</svg>'


def resolve_fonts(studio,brand_id,profile):
    result={}
    for token in set(profile['visual']['typography'][k] for k in ('display','body','serif')):
        if token in BUNDLED:path=ASSETS/'fonts'/BUNDLED[token]
        else:_,path=studio.asset_file(brand_id,token[6:],kind='font')
        font=TTFont(path)
        cmap=set(font.getBestCmap() or {})
        font.close()
        result[token]={'path':path,'family':'sbs-'+file_hash(path)[:10],'sha256':file_hash(path),'cmap':cmap}
    return result


def choose_colors(profile,variant):
    p=profile['visual']['palette']
    background={'dark':p['text'],'light':p['background'],'primary':p['primary'],'accent':p['accent']}[variant]
    foreground=max((p['text'],p['background']),key=lambda c:hex_contrast(c,background))
    candidates=(p['primary'],p['accent'],p['secondary'],foreground)
    accent=next((c for c in candidates if hex_contrast(c,background)>=3 and c!=foreground),foreground)
    return background,foreground,accent


def render_post(studio,job,direction,copy,out,fonts):
    if direction['layout'].startswith('editorial-'):
        from .editorial import render_editorial
        return render_editorial(studio,job,direction,copy,out,fonts)
    profile=copy_module.deepcopy(job['brand_snapshot']['profile']); w,h=FORMATS[job['brief']['format']]
    if job['brief'].get('palette_override'):
        profile['visual']['palette'].update(job['brief']['palette_override'])
    bg,fg,accent=choose_colors(profile,direction['variant'])
    typ=profile['visual']['typography']; display=typ['serif'] if direction['heading_style']=='serif' else typ['display']; body=typ['body']
    scene=Scene(w,h,bg,fonts)
    story=job['brief']['format']=='story-9x16'
    top=260 if story else 64; bottom=310 if story else 64
    content_top=top+115; content_bottom=h-bottom-110; ch=content_bottom-content_top
    width=w-128; asset_meta=None
    layout=direction['layout']
    if layout in ('photo-headline','split-editorial'):
        aid=job['asset_bindings'].get(copy['id'])
        if not aid:raise StudioError(f"{copy['id']} memerlukan foto. Gunakan job attach terlebih dahulu.")
        asset_meta,path=studio.asset_file(job['brand_id'],aid,kind='photo')
        if profile['constraints']['people_policy']=='no-identifiable-people' and asset_meta['identifiable_people']:
            raise StudioError('Aturan brand melarang orang yang dapat dikenali; pilih aset lain atau revisi brand dengan approval.')
        with Image.open(path) as original:
            if layout=='photo-headline':scene.image(cover(original,(w,h),direction['focal_point']))
            else:
                photo_y=round(content_top+ch*.43); photo_h=round(ch*.43)
                scene.image(cover(original,(width,photo_h),direction['focal_point']),(64,photo_y))
        if layout=='photo-headline':
            overlay=Image.new('RGBA',(w,h),(0,0,0,0)); draw=ImageDraw.Draw(overlay)
            for x in range(w):
                alpha=round(225-150*x/w)
                draw.line((x,0,x,h),fill=(0,0,0,alpha))
            scene.image(overlay)
            fg=profile['visual']['palette']['background']
            accent=next((c for c in (profile['visual']['palette']['primary'],profile['visual']['palette']['accent'],fg) if hex_contrast(c,'#171717')>=3),fg)
    if direction['signature']:
        scene.signature(profile['visual']['signature'],accent,round(content_top+ch*.76))
    # A supplied logo is never re-drawn or hallucinated by an image model.
    logo=profile['visual']['logo_asset']
    if logo:
        _,lp=studio.asset_file(job['brand_id'],logo,kind='logo')
        with Image.open(lp) as im:
            im=ImageOps.exif_transpose(im).convert('RGBA'); im.thumbnail((220,55),Image.Resampling.LANCZOS)
            scene.image(im,(64,top))
    else:
        scene.block(profile['name'],64,top,650,45,body,fg,'brand_name',maximum=28,minimum=24)
    scene.block(f"{copy['id'][1:]} / {job['brief']['count']:02d}",w-190,top,126,40,body,fg,'sequence',maximum=26,minimum=24)
    if layout=='list-card':
        scene.block(copy['headline'],64,content_top,width,ch*.25,display,fg,'headline',maximum=126,minimum=60,emphasis=copy['emphasis_lines'],emphasis_color=accent)
        items=copy['list_items']; start=content_top+ch*.31
        row_h=min(118,(ch*.55-18*(len(items)-1))/len(items))
        for i,item in enumerate(items):
            y=round(start+i*(row_h+18)); paper=profile['visual']['palette']['background']; ink=profile['visual']['palette']['text']
            scene.rect((64,y,width,row_h),paper,12)
            scene.block(item,90,y+24,width-130,row_h-40,body,ink,f'list_items.{i}',maximum=36,minimum=30)
            scene.block(f'{i+1:02d}',w-138,y+28,48,35,body,ink,'list_number',maximum=28,minimum=24)
        if copy['subhead']:
            scene.block(copy['subhead'],64,content_top+ch*.9,width,70,body,fg,'subhead',maximum=34,minimum=30)
    elif layout=='split-editorial':
        scene.block(copy['headline'],64,content_top,width,ch*.35,display,fg,'headline',maximum=136,minimum=60,emphasis=copy['emphasis_lines'],emphasis_color=accent)
        if copy['subhead']:
            scene.block(copy['subhead'],64,content_top+ch*.9,width,70,body,fg,'subhead',maximum=34,minimum=30)
    else:
        headline_h=scene.block(copy['headline'],64,content_top,width,ch*.70,display,fg,'headline',maximum=190 if layout=='type-poster' else 176,minimum=64,emphasis=copy['emphasis_lines'],emphasis_color=accent)
        if copy['subhead']:
            scene.block(copy['subhead'],64,content_top+headline_h+38,width*.88,ch-headline_h-48,body,fg,'subhead',maximum=38,minimum=30)
    if copy['cta']:
        scene.block(copy['cta'],64,h-bottom-68,width,68,body,fg,'cta',maximum=32,minimum=30)
    return finish_scene(scene,job,direction,copy,out,fonts,asset_meta)


def finish_scene(scene,job,direction,copy,out,fonts,asset_meta=None):
    w,h=scene.w,scene.h;layout=direction['layout']
    story=job['brief']['format']=='story-9x16'
    # Stable sources: exact approved copy, not an OCR claim.
    checks=[]
    expected={'headline':copy['headline'],'subhead':copy['subhead'],'cta':copy['cta']}
    if copy.get('annotation'):expected['annotation']=copy['annotation']
    if layout=='list-card':expected.update({f'list_items.{i}':v for i,v in enumerate(copy['list_items'])})
    for source,text in expected.items():
        actual=' '.join(t['text'] for t in scene.texts if t['source']==source)
        checks.append({'name':f"{copy['id']}:source-text:{source}",'pass':normalize(actual)==normalize(text),'detail':'Source-layer comparison, not raster OCR.'})
    for i,t in enumerate(scene.texts):
        l,tt,r,b=t['bbox']; safe=54<=l<=r<=w-54 and (220 if story else 50)<=tt<=b<=h-(280 if story else 50)
        checks.append({'name':f"{copy['id']}:bounds:{i}",'pass':safe,'detail':str(t['bbox'])})
        checks.append({'name':f"{copy['id']}:contrast:{i}",'pass':t['contrast_p10']>=t['contrast_target'],'detail':f"p10={t['contrast_p10']}, internal target={t['contrast_target']}"})
    png=out/f"{copy['id']}.png";jpg=out/f"{copy['id']}.jpg";svg=out/f"{copy['id']}.svg"
    scene.canvas.save(png,'PNG',icc_profile=SRGB)
    scene.canvas.save(jpg,'JPEG',quality=94,subsampling=0,icc_profile=SRGB)
    svg.write_text(scene.svg(),encoding='utf-8')
    atomic_json(out/f"{copy['id']}.layout.json",{'schema_version':'1.0','post_id':copy['id'],'size':[w,h],
        'layout':layout,'variant':direction['variant'],'asset':asset_meta,'text_layers':scene.texts,
        'operations':scene.operations,'fonts':{k:{'family':v['family'],'sha256':v['sha256']} for k,v in fonts.items()},
        'note':'Editable source + embedded-font SVG. Some editors need the bundled/licensed fonts installed locally.'})
    with Image.open(png) as check:
        checks.append({'name':f"{copy['id']}:dimensions",'pass':check.size==(w,h) and check.mode=='RGB','detail':f'{w}x{h}, RGB sRGB'})
    return scene.canvas,checks


def make_previews(images,out):
    # These are previews of independent rendered files, never a generated multi-panel image.
    cols=min(3,len(images)); gap=8; thumb_w=300; thumb_h=round(images[0].height*thumb_w/images[0].width)
    rows=math.ceil(len(images)/cols)
    contact=Image.new('RGB',(cols*thumb_w+(cols-1)*gap,rows*thumb_h+(rows-1)*gap),'#e9e5dc')
    grid=Image.new('RGB',(cols*thumb_w+(cols-1)*gap,rows*400+(rows-1)*gap),'#e9e5dc')
    for i,im in enumerate(images):
        x=(i%cols)*(thumb_w+gap);y=(i//cols)*(thumb_h+gap)
        contact.paste(im.resize((thumb_w,thumb_h),Image.Resampling.LANCZOS),(x,y))
        grid.paste(cover(im,(300,400)),(x,(i//cols)*408))
    contact.save(out/'contact-sheet.jpg',quality=92,icc_profile=SRGB)
    grid.save(out/'grid-preview.jpg',quality=92,icc_profile=SRGB)
    images[0].resize((360,round(images[0].height/3)),Image.Resampling.LANCZOS).save(out/'phone-preview.jpg',quality=94,icc_profile=SRGB)


def render_job(studio,brand_id,job_id,post_id=None):
    with studio.lock(brand_id):
        job=studio.get_job(brand_id,job_id);studio.require_approval(job,'copy')
        for p in ('brief','direction','copy'):studio._validate_section_ready(job,p)
        if post_id is None and job['brief']['count'] > 1:
            studio.require_style_approval(job)
        selected=list(zip(job['direction']['posts'],job['copy']['posts']))
        if post_id is not None:
            selected=[pair for pair in selected if pair[0]['id']==post_id]
            if not selected:raise StudioError('Pilot post ID tidak ditemukan.')
        fonts=resolve_fonts(studio,brand_id,job['brand_snapshot']['profile'])
        base=studio.job_dir(brand_id,job_id)/('probes' if post_id is not None else 'renders');base.mkdir(parents=True,exist_ok=True)
        run='r-'+uuid.uuid4().hex[:10];temp=base/('.tmp-'+run);temp.mkdir()
        images=[];checks=[]
        try:
            for direction,copy in selected:
                image,c=render_post(studio,job,direction,copy,temp,fonts);images.append(image);checks.extend(c)
            make_previews(images,temp)
            manifest={'schema_version':'1.0','created_at':now(),'brand_id':brand_id,'brand_revision':job['brand_snapshot']['revision'],
                'brand_hash':job['brand_snapshot']['profile_hash'],'job_id':job_id,
                'input_hash':digest({'copy':studio.section_hash(job,'copy'),'assets':job['asset_bindings']}),
                'render_kind':'style-probe' if post_id is not None else 'batch-or-single',
                'post_id':post_id,
                'format':job['brief']['format'],'fonts':{k:v['sha256'] for k,v in fonts.items()},
                'files':[{'file':p.name,'sha256':file_hash(p),'bytes':p.stat().st_size} for p in sorted(temp.iterdir()) if p.is_file()],
                'automatic_checks':checks,
                'preview_note':'3-column grid is an approximation; real profile order/crops depend on account UI, pinned posts, and upload sequence. No automatic publishing.'}
            atomic_json(temp/'manifest.json',manifest)
            final=base/run;temp.rename(final)
            studio._invalidate_render(job, clear_style=post_id is not None)
            record={'directory':final.relative_to(studio.job_dir(brand_id,job_id)).as_posix(),
                'manifest_hash':file_hash(final/'manifest.json'),'input_hash':manifest['input_hash']}
            if post_id is not None:
                record['post_id']=post_id
                record['input_hash']=studio.style_input_hash(job,post_id)
                job['style_probe']=record
            else:
                job['render']=record
            studio._save_job(job)
            return {'directory':str(final),'kind':'style-probe' if post_id is not None else 'batch-or-single','style_approved':False if post_id is not None else None,'automatic_passed':all(c['pass'] for c in checks),
                    'checks':len(checks),'failed':[c for c in checks if not c['pass']]}
        except Exception:
            shutil.rmtree(temp,ignore_errors=True)
            raise
