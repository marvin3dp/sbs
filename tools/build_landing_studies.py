#!/usr/bin/env python3
"""Compose eight explicitly requested, UNAPPROVED landing-only REKA studies.

This is an original, deterministic Pillow + editable SVG compositor, NOT a
runtime batch/approval bypass. It never opens a brand vault or imports sbs.
Input: eight native-tool photographs in examples/landing-studies/photos/.
The portable skill and the two original runtime calibration pilots are untouched.
Run with the project's Pillow environment, then run tools/build_guide.py.
"""
from pathlib import Path
from functools import lru_cache
from html import escape
import base64
import hashlib
import json
import math
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'examples/landing-studies'
FONTS = ROOT / 'skills/social-brand-studio/assets/fonts'
W, H, S = 1080, 1440, 2
INK, LIME, PAPER = '#10110F', '#D8FF3E', '#F3F2E7'
WINK, RED, WPAPER = '#11110F', '#B92A1E', '#EFEADB'
FONT_FILES = {'display': 'Anton-Regular.ttf', 'condensed': 'BarlowCondensed-Bold.ttf',
              'body': 'Barlow-Regular.ttf', 'serif': 'InstrumentSerif-Italic.ttf'}
FONT_NAMES = {'display': 'StudyDisplay', 'condensed': 'StudyCondensed',
              'body': 'StudyBody', 'serif': 'StudySerif'}
PILOT = ROOT / 'examples/calibration/bold-neon/p01.jpg'
ICC = Image.open(PILOT).info.get('icc_profile')


def uri(raw, mime):
    return 'data:' + mime + ';base64,' + base64.b64encode(raw).decode('ascii')


@lru_cache(maxsize=32768)
def luminance(rgb):
    v = [x / 255 for x in rgb]
    v = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v]
    return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]


def contrast(a, b):
    x, y = sorted([luminance(tuple(a)), luminance(tuple(b))])
    return (y + .05) / (x + .05)


class Print:
    def __init__(self, key, background):
        self.key = key
        self.background = background
        self.im = Image.new('RGB', (W*S, H*S), background)
        self.draw = ImageDraw.Draw(self.im)
        self.source = Image.open(OUT / 'photos' / (key + '.jpg')).convert('RGB')
        self.svg = []
        self.clips = []
        self.used_fonts = set()
        self.boxes = []
        self.photos = []
        self.serial = 0

    def rect(self, x, y, w, h, color, stroke=None, width=1):
        box = tuple(round(a*S) for a in (x, y, x+w, y+h))
        self.draw.rectangle(box, fill=color, outline=stroke, width=round(width*S))
        self.svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"' +
                        (f' stroke="{stroke}" stroke-width="{width}"' if stroke else '') + '/>')

    def line(self, pts, color, width=2):
        self.draw.line([(round(x*S), round(y*S)) for x, y in pts], fill=color,
                       width=round(width*S), joint='curve')
        points = ' '.join(f'{x},{y}' for x, y in pts)
        self.svg.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>')

    def curve(self, start, segments, color, width=14):
        # Cubic Bézier, sampled at subpixel precision for the raster; native in SVG.
        points = [start]
        d = f'M{start[0]} {start[1]}'
        p0 = start
        for c1, c2, end in segments:
            d += f' C{c1[0]} {c1[1]} {c2[0]} {c2[1]} {end[0]} {end[1]}'
            for j in range(1, 101):
                t = j / 100
                points.append(tuple((1-t)**3*p0[k] + 3*(1-t)**2*t*c1[k] +
                                    3*(1-t)*t*t*c2[k] + t**3*end[k] for k in [0, 1]))
            p0 = end
        self.draw.line([(round(x*S), round(y*S)) for x, y in points], fill=color,
                       width=round(width*S), joint='curve')
        rad = width*S/2
        for x, y in [points[0], points[-1]]:
            self.draw.ellipse((x*S-rad, y*S-rad, x*S+rad, y*S+rad), fill=color)
        self.svg.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>')

    def photo(self, x, y, w, h, cx=.5, cy=.5, border=None, zoom=1):
        sw, sh = self.source.size
        scale = max(w/sw, h/sh) * zoom
        cw, ch = w/scale, h/scale
        left, top = (sw-cw)*cx, (sh-ch)*cy
        crop = self.source.crop((left, top, left+cw, top+ch))
        self.im.paste(crop.resize((round(w*S), round(h*S)), Image.Resampling.LANCZOS),
                      (round(x*S), round(y*S)))
        self.draw = ImageDraw.Draw(self.im)
        self.serial += 1
        clip = 'crop' + str(self.serial)
        self.clips.append(f'<clipPath id="{clip}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath>')
        self.svg.append(f'<g clip-path="url(#{clip})"><use href="#photograph" transform="translate({x-left*scale:.6f} {y-top*scale:.6f}) scale({scale:.9f})"/></g>')
        if border:
            self.draw.rectangle((round(x*S), round(y*S), round((x+w)*S), round((y+h)*S)),
                                outline=border, width=2*S)
            self.svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{border}" stroke-width="2"/>')
        self.photos.append({'box': [x, y, w, h], 'source_crop': [round(a, 4) for a in (left, top, cw, ch)],
                            'source_size': [sw, sh], 'aspect_preserved': True})

    def text(self, value, x, top, size, face='display', color=INK, maxw=None,
             role='headline', maxh=None):
        self.used_fonts.add(face)
        while True:
            font = ImageFont.truetype(str(FONTS / FONT_FILES[face]), round(size*S))
            l, t, r, b = font.getbbox(value, anchor='ls')
            width, height = (r-l)/S, (b-t)/S
            if (maxw is None or width <= maxw) and (maxh is None or height <= maxh):
                break
            size -= 1
            if size < 12:
                raise ValueError('Text cannot fit: ' + value)
        penx, baseline = x-l/S, top-t/S
        bounds = [round(v, 3) for v in [x, top, width, height]]
        if x < 0 or top < 0 or x+width > W+.1 or top+height > H+.1:
            raise ValueError('Text exceeds poster: ' + self.key + ' ' + value + ' ' + str(bounds))
        # Sample the actual glyph positions against the pre-text raster. This is
        # evidence about this composition, not a universal contrast guarantee.
        mask = Image.new('L', (math.ceil(width*S)+6, math.ceil(height*S)+6), 0)
        ImageDraw.Draw(mask).text((-l, -t), value, font=font, fill=255, anchor='ls')
        pix, bg = mask.load(), self.im.load()
        fg = tuple(bytes.fromhex(color.lstrip('#')))
        samples = []
        for yy in range(1, mask.height-1, 7):
            for xx in range(1, mask.width-1, 7):
                gx, gy = round(x*S)+xx, round(top*S)+yy
                if pix[xx, yy] > 225 and 0 <= gx < W*S and 0 <= gy < H*S:
                    samples.append(contrast(fg, bg[gx, gy]))
        samples.sort()
        self.draw.text((round(penx*S), round(baseline*S)), value, font=font,
                       fill=color, anchor='ls')
        style = ' font-style="italic"' if face == 'serif' else ''
        self.svg.append(f'<text x="{penx:.3f}" y="{baseline:.3f}" font-family="{FONT_NAMES[face]}" font-size="{size}"{style} fill="{color}">{escape(value)}</text>')
        self.boxes.append({'text': value, 'role': role, 'font': FONT_FILES[face], 'font_size': size,
                           'box': bounds, 'fill': color, 'contrast_samples': len(samples),
                           'sampled_contrast_p05': round(samples[int(len(samples)*.05)], 3) if samples else None})
        return width, height

    def label(self, value, x, top, size, maxw=950, pad=15):
        font = ImageFont.truetype(str(FONTS / FONT_FILES['condensed']), size*S)
        l, t, r, b = font.getbbox(value, anchor='ls')
        bw, bh = (r-l)/S+2*pad, (b-t)/S+2*pad
        self.rect(x, top, bw, bh, WINK)
        self.text(value, x+pad, top+pad, size, 'condensed', WPAPER, maxw=maxw)
        return bw, bh

    def star(self, x, y, radius=42, color=RED, width=7):
        for a in [0, math.pi/4, math.pi/2, 3*math.pi/4]:
            dx, dy = math.cos(a)*radius, math.sin(a)*radius
            self.line([(x-dx, y-dy), (x+dx, y+dy)], color, width)

    def header(self, color=INK, face='body', center='CREATIVE PRACTICE', yearcolor=None):
        self.text('REKA', 64, 52, 27, face, color, role='brand')
        self.text(center, 414, 57, 20, 'body', color, role='metadata', maxw=420)
        self.text('2026', 942, 57, 20, 'body', yearcolor or color, role='metadata', maxw=74)

    def footer(self, color=INK, left='IDEAS / PEOPLE / PURPOSE', top=1370):
        self.text(left, 64, top, 20, 'body', color, role='metadata', maxw=640)
        self.text(self.key.upper().replace('BOLD', 'BN').replace('WARM', 'WE') + ' / STUDY',
                  832, top, 18, 'body', color, role='metadata', maxw=184)

    def save(self, title):
        target = OUT / 'posters'
        target.mkdir(exist_ok=True, parents=True)
        raster = self.im.resize((W, H), Image.Resampling.LANCZOS)
        raster.save(target / (self.key + '.png'), optimize=True, icc_profile=ICC)
        raster.save(target / (self.key + '.jpg'), quality=91, subsampling=0,
                    optimize=True, icc_profile=ICC)
        css = []
        for face in sorted(self.used_fonts):
            fonturi = uri((FONTS / FONT_FILES[face]).read_bytes(), 'font/ttf')
            css.append('@font-face{font-family:' + FONT_NAMES[face] + ';src:url(' + fonturi + ');' +
                       ('font-style:italic;' if face == 'serif' else '') + '}')
        photo = uri((OUT / 'photos' / (self.key + '.jpg')).read_bytes(), 'image/jpeg')
        notices = []
        for file in ['anton-OFL.txt', 'barlow-OFL.txt', 'barlowcondensed-OFL.txt', 'instrumentserif-OFL.txt']:
            notices.append(file + '\n' + (FONTS / file).read_text())
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1440" viewBox="0 0 1080 1440" role="img" aria-labelledby="title desc">\n'
               '<title id="title">' + escape(title) + '</title><desc id="desc">REKA, fictional creative studio. AI photograph, fictional adults where present. Original landing-only study, NOT APPROVED, not an authorized client campaign.</desc>\n'
               '<metadata>' + escape('\n\n'.join(notices)) + '</metadata>\n'
               '<defs><style>' + ''.join(css) + '</style>' + ''.join(self.clips) +
               f'<image id="photograph" width="{self.source.width}" height="{self.source.height}" href="{photo}"/></defs>\n'
               f'<rect width="1080" height="1440" fill="{self.background}"/>\n' + '\n'.join(self.svg) + '\n</svg>\n')
        (target / (self.key + '.svg')).write_text(svg)
        layout = {'schema': 'sbs-landing-study-layout/1', 'id': self.key, 'title': title,
                  'canvas': [W, H], 'scale_for_raster': S, 'background': self.background,
                  'status': 'UNAPPROVED_LANDING_STUDY', 'runtime_batch': False,
                  'photo': 'examples/landing-studies/photos/' + self.key + '.jpg',
                  'photo_sha256': hashlib.sha256((OUT/'photos'/(self.key+'.jpg')).read_bytes()).hexdigest(),
                  'photos': self.photos, 'text': self.boxes,
                  'note': 'Geometry and sampled contrast are QA evidence, not aesthetic approval. SVG retains editable text and an embedded original photo.'}
        (target / (self.key + '.layout.json')).write_text(json.dumps(layout, ensure_ascii=False, indent=2) + '\n')
        low = [b['text'] for b in self.boxes if b['role'] == 'headline' and b['sampled_contrast_p05'] is not None and b['sampled_contrast_p05'] < 3]
        print(self.key, len(self.boxes), 'text layers;', 'headline p05 warning: ' + str(low) if low else 'headline samples ≥ 3:1')


def bold02():
    p = Print('bold-02', INK)
    p.photo(0, 0, W, H, .58, .5)
    p.header(PAPER)
    for word, top, color in [('BUKAN', 181, PAPER), ('MAIN', 397, PAPER), ('AMAN.', 613, LIME)]:
        p.text(word, 64, top, 200, color=color, maxw=640)
    p.text('SOME IDEAS NEED', 68, 925, 23, 'body', PAPER, role='support')
    p.text('A LITTLE MORE NERVE.', 68, 958, 23, 'body', PAPER, role='support')
    p.curve((-70, 1205), [((190, 972), (596, 1025), (424, 1208)),
                          ((205, 1437), (1175, 1446), (1116, 978))], LIME, 24)
    p.footer(PAPER)
    p.save('Bukan main aman.')


def bold03():
    p = Print('bold-03', LIME)
    p.header(INK, center='THOUGHT INTO FORM')
    p.text('IDEAS,', 64, 170, 251, maxw=952)
    p.text('made real.', 64, 429, 237, 'serif', INK, maxw=952, maxh=205)
    p.photo(64, 710, 952, 600, .5, .87)
    p.curve((6, 836), [((254, 676), (340, 854), (203, 1000)),
                        ((58, 1155), (146, 1262), (445, 1262))], LIME, 19)
    for word, top in [('FROM', 182), ('THOUGHT', 216), ('TO FORM.', 250)]:
        p.text(word, 807, top, 23, 'body', INK, role='support', maxw=209)
    p.footer(INK, 'LESS NOISE. MORE MAKING.')
    p.save('Ideas, made real.')


def bold04():
    p = Print('bold-04', INK)
    p.photo(470, 0, 610, 1440, .88, .5)
    p.rect(0, 0, 470, 1440, LIME)
    p.text('REKA', 48, 52, 27, 'body', INK, role='brand')
    p.text('STRATEGY IN MOTION', 556, 57, 20, 'body', PAPER, role='metadata', maxw=350)
    p.text('2026', 942, 57, 20, 'body', PAPER, role='metadata', maxw=74)
    for word, top in [('MAKE', 207), ('YOUR', 386), ('MOVE.', 565)]:
        p.text(word, 45, top, 158, color=INK, maxw=378)
    p.line([(56, 906), (385, 906), (385, 1044)], INK, 8)
    p.line([(349, 1005), (385, 1044), (421, 1005)], INK, 8)
    p.text('Find your', 47, 1140, 88, 'serif', INK, maxw=379)
    p.text('own way.', 47, 1236, 88, 'serif', INK, maxw=379)
    p.curve((1134, 175), [((726, 402), (756, 667), (1050, 623)),
                           ((1318, 584), (1008, 1199), (705, 1460))], LIME, 21)
    p.text('PURPOSE / BEFORE PACE', 48, 1370, 19, 'body', INK, role='metadata', maxw=380)
    p.text('BN-04 / STUDY', 832, 1370, 18, 'body', PAPER, role='metadata', maxw=184)
    p.save('Make your move.')


def bold05():
    p = Print('bold-05', LIME)
    p.photo(0, 0, 1080, 1010, .5, .15)
    p.header(PAPER, center='LOOK A LITTLE CLOSER')
    p.curve((-75, 437), [((277, 219), (518, 495), (260, 700)),
                          ((28, 885), (388, 1060), (1117, 908))], LIME, 22)
    p.rect(0, 1010, 1080, 430, LIME)
    p.text('STAY', 64, 1052, 216, color=INK, maxw=670)
    p.text('curious.', 417, 1228, 210, 'serif', INK, maxw=599, maxh=172)
    p.rect(0, 940, 1080, 70, INK)
    p.text('CURIOSITY IS A CREATIVE PRACTICE.', 64, 966, 21, 'body', PAPER, role='support', maxw=735)
    p.text('BN-05 / STUDY', 832, 966, 18, 'body', PAPER, role='metadata', maxw=184)
    p.save('Stay curious.')


def warm02():
    p = Print('warm-02', WINK)
    p.photo(0, 0, W, H, .55, .5)
    p.header(WPAPER, center='PEOPLE BEFORE PIXELS')
    for word, top in [('IDE', 177), ('PUNYA', 397), ('CERITA.', 617)]:
        p.text(word, 64, top, 241, 'condensed', WPAPER, maxw=526, maxh=192)
    p.curve((61, 840), [((216, 818), (421, 814), (588, 835)),
                        ((462, 829), (245, 844), (75, 865))], RED, 12)
    p.rect(65, 932, 391, 69, RED)
    p.text('DENGARKAN DULU.', 84, 948, 41, 'condensed', WPAPER, maxw=350, role='support')
    p.text('made by', 68, 1101, 93, 'serif', WPAPER, maxw=485)
    p.text('listening.', 68, 1201, 93, 'serif', WPAPER, maxw=485)
    p.footer(WPAPER, 'GOOD WORK STARTS WITH PEOPLE.')
    p.save('Ide punya cerita.')


def warm03():
    p = Print('warm-03', WPAPER)
    p.header(WINK, center='NOTES FROM THE STUDIO')
    p.photo(326, 302, 690, 896, .87, .5)
    p.label('RUANG', 64, 162, 194)
    p.label('UNTUK', 64, 355, 194)
    p.label('IDE.', 64, 548, 194)
    p.star(930, 194, 43, RED, 8)
    p.text('Less rush.', 65, 783, 70, 'serif', RED, maxw=247)
    p.text('More room.', 65, 865, 70, 'serif', RED, maxw=247)
    p.rect(54, 1001, 273, 213, WINK)
    p.photo(62, 1009, 257, 197, .48, .92, zoom=2.2)
    p.line([(64, 1308), (1016, 1308)], WINK, 1.5)
    p.text('LIGHT / MATERIAL / POSSIBILITY', 64, 1330, 21, 'body', WINK, role='support', maxw=760)
    p.footer(WINK, 'MAKE SPACE FOR WHAT MATTERS.')
    p.save('Ruang untuk ide.')


def warm04():
    p = Print('warm-04', WPAPER)
    p.header(WINK, center='CONVERSATION, THEN CREATION')
    p.photo(64, 158, 952, 824, .5, .22)
    p.text('[ 04 ]', 914, 1003, 25, 'body', RED, maxw=102, role='metadata')
    p.text('ORANG DULU.', 64, 1029, 198, 'condensed', WINK, maxw=952, maxh=157)
    p.text('BARU IDENYA.', 64, 1206, 198, 'condensed', WINK, maxw=952, maxh=157)
    p.curve((80, 1192), [((-2, 1120), (102, 1002), (342, 1010)),
                         ((632, 1018), (702, 1204), (342, 1200)),
                         ((182, 1200), (112, 1186), (80, 1175))], RED, 9)
    p.footer(WINK, 'BUILD WITH. NOT JUST FOR.')
    p.save('Orang dulu. Baru idenya.')


def warm05():
    p = Print('warm-05', RED)
    p.header(WPAPER, center='AN EYE FOR THE EVERYDAY')
    p.text('DETAIL', 64, 171, 259, 'condensed', WPAPER, maxw=952, maxh=222)
    p.text('punya arti.', 64, 440, 213, 'serif', WPAPER, maxw=952, maxh=183)
    p.photo(64, 680, 952, 607, .5, .87)
    p.line([(64, 1331), (1016, 1331)], WPAPER, 1.5)
    p.text('THE QUIET DETAILS MAKE THE DIFFERENCE.', 64, 1354, 23, 'body', WPAPER, role='support', maxw=785)
    p.text('WE-05 / STUDY', 832, 1392, 18, 'body', WPAPER, role='metadata', maxw=184)
    p.star(990, 571, 24, WPAPER, 4)
    p.save('Detail punya arti.')


WORKS = [
    ('bold-01', 'bold', 'BN—01', 'Ide berani. Arah baru.', 'Cinematic type / original pilot',
     'Headline dominan, foto fashion gelap, dan satu loop lime yang memegang arah.',
     'Pilot asli Bold / Neon: perempuan dewasa fiktif pada foto fashion gelap, headline IDE BERANI ARAH BARU dan loop lime.',
     'examples/calibration/bold-neon/p01.jpg', 'examples/assets/bold-neon.jpg', 'RUNTIME_STYLE_PILOT'),
    ('bold-02', 'bold', 'BN—02', 'Bukan main aman.', 'Hard-flash portrait / manifesto',
     'Potret direct-flash diberi ruang sendiri; tiga baris condensed menjadi manifesto, loop mengikat bagian bawah.',
     'Poster hitam dan lime, perempuan dewasa fiktif berjaket hitam di pagar metal, tulisan BUKAN MAIN AMAN. dan loop lime bawah.', None, None, None),
    ('bold-03', 'bold', 'BN—03', 'Ideas, made real.', 'Material study / type contrast',
     'Bidang lime, perpaduan headline padat dan serif italic, lalu still life material cetak dalam satu jendela lebar.',
     'Poster lime dengan tulisan IDEAS, made real. di atas foto kertas lime, gulungan kertas dan klip metal pada meja beton gelap.', None, None, None),
    ('bold-04', 'bold', 'BN—04', 'Make your move.', 'Split field / architectural crop',
     'Bidang lime vertikal melawan crop tangga beton. Tiga baris tegas, panah arah, dan loop mengikuti ritme ruang.',
     'Poster terbagi: panel lime bertuliskan MAKE YOUR MOVE. di kiri, pria dewasa fiktif pada tangga beton di kanan dan kurva lime.', None, None, None),
    ('bold-05', 'bold', 'BN—05', 'Stay curious.', 'Street frame / typographic coda',
     'Foto jalan mengambil panggung atas. Pita lime dan dialog condensed–italic menutup komposisi, bukan headline seragam.',
     'Foto perempuan dewasa fiktif membawa kamera di jalan malam, loop lime di kiri, dan panel lime bawah bertuliskan STAY curious.', None, None, None),
    ('warm-01', 'warm', 'WE—01', 'Desain dengan maksud.', 'Paper collage / original pilot',
     'Kertas hangat, potongan foto proses, label headline hitam dan anotasi merah yang terasa dekat.',
     'Pilot asli Warm / Editorial: label DESAIN DENGAN MAKSUD, foto studio berlapis, kertas krem dan anotasi vermilion.',
     'examples/calibration/warm-editorial/p01.jpg', 'examples/assets/warm-editorial.jpg', 'RUNTIME_STYLE_PILOT'),
    ('warm-02', 'warm', 'WE—02', 'Ide punya cerita.', 'Human portrait / listening note',
     'Potret hangat di atas latar hampir hitam. Headline cream, catatan serif, serta satu gestur vermilion yang tenang.',
     'Poster potret perempuan dewasa fiktif berkacamata di studio gelap, headline krem IDE PUNYA CERITA., label merah DENGARKAN DULU.', None, None, None),
    ('warm-03', 'warm', 'WE—03', 'Ruang untuk ide.', 'Field-note collage / still life',
     'Lampu merah dan kertas menjadi catatan studio. Label bertingkat, detail crop, dan asterisk membangun hirarki editorial.',
     'Poster kertas krem, label hitam RUANG UNTUK IDE., foto lampu merah dan buku kosong, detail crop di kiri dan asterisk merah.', None, None, None),
    ('warm-04', 'warm', 'WE—04', 'Orang dulu. Baru idenya.', 'Conversation frame / people first',
     'Satu bingkai percakapan yang lapang, headline di kaki halaman, lalu lingkaran merah memberi penekanan pada orang.',
     'Poster krem dengan foto dua rekan kreatif dewasa fiktif berdiskusi di meja kayu; tulisan ORANG DULU. BARU IDENYA. dan gestur lingkaran merah.', None, None, None),
    ('warm-05', 'warm', 'WE—05', 'Detail punya arti.', 'Vermilion cover / material detail',
     'Sampul vermilion memperbesar satu detail sehari-hari. Condensed dan serif italic berbagi ruang dengan foto kursi bertekstur.',
     'Poster vermilion bertuliskan DETAIL punya arti., foto kursi kulit hitam dengan rangka krom di bawah cahaya sore, dan asterisk krem kecil.', None, None, None),
]


def write_manifest():
    works = []
    for ident, family, code, title, layout, detail, alt, poster, photo, kind in WORKS:
        poster = poster or f'examples/landing-studies/posters/{ident}.jpg'
        photo = photo or f'examples/landing-studies/photos/{ident}.jpg'
        works.append({'id': ident, 'family': family, 'code': code, 'title': title,
                      'layout': layout, 'detail': detail, 'alt': alt, 'poster': poster, 'photo': photo,
                      'kind': kind or 'LANDING_VISUAL_STUDY', 'approved': False,
                      'photo_origin': 'AI-generated; fictional adults where present',
                      'canvas': [W, H],
                      'poster_sha256': hashlib.sha256((ROOT/poster).read_bytes()).hexdigest(),
                      'photo_sha256': hashlib.sha256((ROOT/photo).read_bytes()).hexdigest()})
    result = {'schema': 'sbs-landing-archive/1', 'version': '2.3.0',
              'scope': '10 unapproved landing studies: two preserved runtime pilots plus eight explicitly requested photo-and-poster studies. Not an approved brand feed.',
              'approval': False, 'writes_to_brand_vault': False, 'count': 10,
              'families': {'bold': 5, 'warm': 5}, 'works': works}
    (OUT/'manifest.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')


def main():
    for fn in [bold02, bold03, bold04, bold05, warm02, warm03, warm04, warm05]:
        fn()
    write_manifest()
    print('10-work manifest written. No runtime, calibration pilot, approval or brand-vault changes.')


if __name__ == '__main__':
    main()
