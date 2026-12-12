#!/usr/bin/env python3
"""Compose explicitly requested, UNAPPROVED landing-only REKA studies.

This is an original, deterministic Pillow + editable SVG compositor, NOT a
runtime batch/approval bypass. It never opens a brand vault or imports sbs.
Input: native-tool photographs in examples/landing-studies/photos/.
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
import random
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'examples/landing-studies'
FONTS = ROOT / 'skills/social-brand-studio/assets/fonts'
W, H, S = 1080, 1440, 2
INK, LIME, PAPER = '#10110F', '#D8FF3E', '#F3F2E7'
WINK, RED, WPAPER = '#11110F', '#B92A1E', '#EFEADB'
EINK, EMERALD, EPAPER = '#141613', '#1DA857', '#ECEEE8'
KINK, KTRACK, KPAPER = '#161615', '#BD391E', '#F4F2EC'
KSAND = '#E6D17A'
SINK, STERRA, SPAPER = '#241D1A', '#B65336', '#F6F2EC'
SWINK, SWBLUE, SWPAPER = '#111317', '#0B3B91', '#EAECEF'
APLUM, AIVORY, AGOLD, ADEEP = '#3A1026', '#FBF6EE', '#D9B26F', '#240817'
RLILAC, RVIOLET, RCORAL, RLAV = '#E5DBF7', '#24163D', '#FF407D', '#9B7CE3'
QPAPER, QINK, QBRONZE, QTAUPE = '#F4F1EA', '#1D1B18', '#B59461', '#5C544B'
OPAPER, OINK, OOLIVE, OCLAY, OSAGE = '#F4EFE4', '#232B1E', '#5B7048', '#C67D53', '#B7C99E'
YPAPER, YINK, YCYAN, YPINK = '#EEF4FF', '#0B0F2E', '#00D4FF', '#FF2E93'
BPAPER, BINK, BOCHRE, BVERM = '#FBF6EA', '#161412', '#F2B705', '#D63B27'

FONT_FILES = {
    'display': 'Anton-Regular.ttf',
    'condensed': 'BarlowCondensed-Bold.ttf',
    'body': 'Barlow-Regular.ttf',
    'serif': 'InstrumentSerif-Italic.ttf',
    'slab': 'Arvo-Bold.ttf',
    'script': 'KaushanScript-Regular.ttf',
    'brush': 'Knewave-Regular.ttf',
    'marker': 'CaveatBrush-Regular.ttf',
    'tight': 'InterTight-Bold.ttf',
    'swiss': 'SpaceGrotesk-Bold.ttf',
    'mono': 'SpaceMono-Bold.ttf',
    'didone': 'BodoniModa-Bold.ttf',
    'syne': 'Syne-ExtraBold.ttf',
    'cormorant': 'CormorantGaramond-SemiBold.ttf',
    'fraunces': 'Fraunces-Bold.ttf',
    'chakra': 'ChakraPetch-Bold.ttf',
    'bricolage': 'BricolageGrotesque-ExtraBold.ttf',
}
FONT_NAMES = {
    'display': 'StudyDisplay',
    'condensed': 'StudyCondensed',
    'body': 'StudyBody',
    'serif': 'StudySerif',
    'slab': 'StudySlab',
    'script': 'StudyScript',
    'brush': 'StudyBrush',
    'marker': 'StudyMarker',
    'tight': 'StudyTight',
    'swiss': 'StudySwiss',
    'mono': 'StudyMono',
    'didone': 'StudyDidone',
    'syne': 'StudySyne',
    'cormorant': 'StudyCormorant',
    'fraunces': 'StudyFraunces',
    'chakra': 'StudyChakra',
    'bricolage': 'StudyBricolage',
}
FONT_OFL = {
    'display': 'anton-OFL.txt',
    'condensed': 'barlowcondensed-OFL.txt',
    'body': 'barlow-OFL.txt',
    'serif': 'instrumentserif-OFL.txt',
    'slab': 'arvo-OFL.txt',
    'script': 'kaushanscript-OFL.txt',
    'brush': 'knewave-OFL.txt',
    'marker': 'caveatbrush-OFL.txt',
    'tight': 'intertight-OFL.txt',
    'swiss': 'spacegrotesk-OFL.txt',
    'mono': 'spacemono-OFL.txt',
    'didone': 'bodonimoda-OFL.txt',
    'syne': 'syne-OFL.txt',
    'cormorant': 'cormorantgaramond-OFL.txt',
    'fraunces': 'fraunces-OFL.txt',
    'chakra': 'chakrapetch-OFL.txt',
    'bricolage': 'bricolagegrotesque-OFL.txt',
}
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
        self.im = Image.new('RGB', (W * S, H * S), background)
        self.draw = ImageDraw.Draw(self.im)
        self.source = Image.open(OUT / 'photos' / (key + '.jpg')).convert('RGB')
        self.svg = []
        self.clips = []
        self.used_fonts = set()
        self.boxes = []
        self.photos = []
        self.serial = 0

    def rect(self, x, y, w, h, color, stroke=None, width=1, radius=0):
        box = tuple(round(a * S) for a in (x, y, x + w, y + h))
        if radius:
            self.draw.rounded_rectangle(box, round(radius * S), fill=color, outline=stroke, width=round(width * S))
            self.svg.append(
                f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{color or "none"}"'
                + (f' stroke="{stroke}" stroke-width="{width}"' if stroke else '') + '/>'
            )
        else:
            self.draw.rectangle(box, fill=color, outline=stroke, width=round(width * S))
            self.svg.append(
                f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color or "none"}"'
                + (f' stroke="{stroke}" stroke-width="{width}"' if stroke else '') + '/>'
            )

    def circle(self, cx, cy, r, fill=None, stroke=None, width=2):
        box = (round((cx - r) * S), round((cy - r) * S), round((cx + r) * S), round((cy + r) * S))
        self.draw.ellipse(box, fill=fill, outline=stroke, width=round(width * S))
        self.svg.append(
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill or "none"}"'
            + (f' stroke="{stroke}" stroke-width="{width}"' if stroke else '') + '/>'
        )

    def line(self, pts, color, width=2):
        self.draw.line([(round(x * S), round(y * S)) for x, y in pts], fill=color,
                       width=round(width * S), joint='curve')
        points = ' '.join(f'{x},{y}' for x, y in pts)
        self.svg.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>')

    def scrim(self, x, y, w, h, color_hex, max_alpha=150, direction='bottom'):
        rgb = tuple(bytes.fromhex(color_hex.lstrip('#')))
        rw, rh = round(w * S), round(h * S)
        if direction == 'flat':
            overlay = Image.new('RGBA', (rw, rh), (*rgb, max_alpha))
        elif direction in ('bottom', 'top', 'radial'):
            strip = Image.new('RGBA', (1, rh), (0, 0, 0, 0))
            px = []
            for yy in range(rh):
                t = yy / max(1, rh - 1)
                if direction == 'bottom':
                    a = round(max_alpha * (t ** 1.25))
                elif direction == 'top':
                    a = round(max_alpha * ((1 - t) ** 1.25))
                else:
                    a = round(max_alpha * (math.sin(math.pi * t) ** 0.9))
                px.append((*rgb, a))
            strip.putdata(px)
            overlay = strip.resize((rw, rh), Image.Resampling.NEAREST)
        else:  # left
            strip = Image.new('RGBA', (rw, 1), (0, 0, 0, 0))
            px = [(*rgb, round(max_alpha * ((1 - xx / max(1, rw - 1)) ** 1.2))) for xx in range(rw)]
            strip.putdata(px)
            overlay = strip.resize((rw, rh), Image.Resampling.NEAREST)
        base = self.im.convert('RGBA')
        base.paste(overlay, (round(x * S), round(y * S)), overlay)
        self.im = base.convert('RGB')
        self.draw = ImageDraw.Draw(self.im)
        op = round(max_alpha / 255, 3)
        if direction == 'flat':
            self.svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color_hex}" fill-opacity="{op}"/>')
        else:
            gid = f'scrim{self.serial}'
            self.serial += 1
            if direction == 'bottom':
                coords, stops = 'x1="0" y1="0" x2="0" y2="1"', f'<stop offset="0%" stop-color="{color_hex}" stop-opacity="0"/><stop offset="100%" stop-color="{color_hex}" stop-opacity="{op}"/>'
            elif direction == 'top':
                coords, stops = 'x1="0" y1="0" x2="0" y2="1"', f'<stop offset="0%" stop-color="{color_hex}" stop-opacity="{op}"/><stop offset="100%" stop-color="{color_hex}" stop-opacity="0"/>'
            elif direction == 'left':
                coords, stops = 'x1="0" y1="0" x2="1" y2="0"', f'<stop offset="0%" stop-color="{color_hex}" stop-opacity="{op}"/><stop offset="100%" stop-color="{color_hex}" stop-opacity="0"/>'
            else:
                coords, stops = 'x1="0" y1="0" x2="0" y2="1"', f'<stop offset="0%" stop-color="{color_hex}" stop-opacity="0"/><stop offset="50%" stop-color="{color_hex}" stop-opacity="{op}"/><stop offset="100%" stop-color="{color_hex}" stop-opacity="0"/>'
            self.clips.append(f'<linearGradient id="{gid}" {coords}>{stops}</linearGradient>')
            self.svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#{gid})"/>')

    def grain(self, amount=8):
        rng = random.Random(hash(self.key) & 0xFFFF)
        tile = Image.new('RGBA', (256, 256), (0, 0, 0, 0))
        tile.putdata([(v, v, v, rng.randint(0, amount)) for v in (rng.randint(0, 255) for _ in range(256 * 256))])
        overlay = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0))
        for yy in range(0, H * S, 256):
            for xx in range(0, W * S, 256):
                overlay.paste(tile, (xx, yy))
        base = self.im.convert('RGBA')
        self.im = Image.alpha_composite(base, overlay).convert('RGB')
        self.draw = ImageDraw.Draw(self.im)

    def curve(self, start, segments, color, width=14):
        points = [start]
        d = f'M{start[0]} {start[1]}'
        p0 = start
        for c1, c2, end in segments:
            d += f' C{c1[0]} {c1[1]} {c2[0]} {c2[1]} {end[0]} {end[1]}'
            for j in range(1, 101):
                t = j / 100
                points.append(tuple((1 - t) ** 3 * p0[k] + 3 * (1 - t) ** 2 * t * c1[k] +
                                    3 * (1 - t) * t * t * c2[k] + t ** 3 * end[k] for k in [0, 1]))
            p0 = end
        self.draw.line([(round(x * S), round(y * S)) for x, y in points], fill=color,
                       width=round(width * S), joint='curve')
        rad = width * S / 2
        for x, y in [points[0], points[-1]]:
            self.draw.ellipse((x * S - rad, y * S - rad, x * S + rad, y * S + rad), fill=color)
        self.svg.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>')

    def photo(self, x, y, w, h, cx=.5, cy=.5, border=None, zoom=1, bw=False, contrast_boost=1.0, radius=0):
        sw, sh = self.source.size
        scale = max(w / sw, h / sh) * zoom
        cw, ch = w / scale, h / scale
        left, top = (sw - cw) * cx, (sh - ch) * cy
        crop = self.source.crop((left, top, left + cw, top + ch))
        if bw:
            crop = ImageOps.grayscale(crop).convert('RGB')
        if contrast_boost != 1.0:
            from PIL import ImageEnhance
            crop = ImageEnhance.Contrast(crop).enhance(contrast_boost)
        resized = crop.resize((round(w * S), round(h * S)), Image.Resampling.LANCZOS)
        if radius:
            mask = Image.new('L', resized.size, 0)
            ImageDraw.Draw(mask).rounded_rectangle((0, 0, resized.width, resized.height), round(radius * S), fill=255)
            rgba = resized.convert('RGBA')
            rgba.putalpha(mask)
            self.im.paste(rgba, (round(x * S), round(y * S)), rgba)
        else:
            self.im.paste(resized, (round(x * S), round(y * S)))
        self.draw = ImageDraw.Draw(self.im)
        self.serial += 1
        clip = 'crop' + str(self.serial)
        rx_attr = f' rx="{radius}"' if radius else ''
        self.clips.append(f'<clipPath id="{clip}"><rect x="{x}" y="{y}" width="{w}" height="{h}"{rx_attr}/></clipPath>')
        self.svg.append(f'<g clip-path="url(#{clip})"><use href="#photograph" transform="translate({x - left * scale:.6f} {y - top * scale:.6f}) scale({scale:.9f})"/></g>')
        if border:
            if radius:
                self.draw.rounded_rectangle((round(x * S), round(y * S), round((x + w) * S), round((y + h) * S)),
                                            round(radius * S), outline=border, width=2 * S)
                self.svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="none" stroke="{border}" stroke-width="2"/>')
            else:
                self.draw.rectangle((round(x * S), round(y * S), round((x + w) * S), round((y + h) * S)),
                                    outline=border, width=2 * S)
                self.svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{border}" stroke-width="2"/>')
        self.photos.append({'box': [x, y, w, h], 'source_crop': [round(a, 4) for a in (left, top, cw, ch)],
                            'source_size': [sw, sh], 'aspect_preserved': True})

    def _measure_tracked(self, value, font, tracking_px):
        if not tracking_px or len(value) <= 1:
            l, t, r, b = font.getbbox(value, anchor='ls')
            return l, t, r, b, None
        x = 0
        positions = []
        min_l, min_t, max_r, max_b = 1e9, 1e9, -1e9, -1e9
        for i, ch in enumerate(value):
            cl, ct, cr, cb = font.getbbox(ch, anchor='ls')
            positions.append((ch, x))
            min_l = min(min_l, x + cl)
            min_t = min(min_t, ct)
            max_r = max(max_r, x + cr)
            max_b = max(max_b, cb)
            x += font.getlength(ch) + (tracking_px if i < len(value) - 1 else 0)
        return min_l, min_t, max_r, max_b, positions

    def text(self, value, x, top, size, face='display', color=INK, maxw=None,
             role='headline', maxh=None, stroke_color=None, stroke_width=0,
             angle=0, tracking=0, align='left'):
        self.used_fonts.add(face)
        while True:
            font = ImageFont.truetype(str(FONTS / FONT_FILES[face]), round(size * S))
            tr_s = tracking * size * S
            l, t, r, b, positions = self._measure_tracked(value, font, tr_s)
            width, height = (r - l) / S, (b - t) / S
            if (maxw is None or width <= maxw) and (maxh is None or height <= maxh):
                break
            size -= 1
            if size < 12:
                raise ValueError('Text cannot fit: ' + value)
        if align == 'center' and maxw is not None:
            x = x + (maxw - width) / 2
        elif align == 'right' and maxw is not None:
            x = x + (maxw - width)
        penx, baseline = x - l / S, top - t / S
        bounds = [round(v, 3) for v in [x, top, width, height]]
        if x < -0.5 or top < -0.5 or x + width > W + 0.5 or top + height > H + 0.5:
            raise ValueError('Text exceeds poster: ' + self.key + ' ' + value + ' ' + str(bounds))

        pad = max(12, round(stroke_width * S) + 8)
        mw, mh = math.ceil(width * S) + 2 * pad, math.ceil(height * S) + 2 * pad
        layer = Image.new('RGBA', (mw, mh), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        mask = Image.new('L', (mw, mh), 0)
        md = ImageDraw.Draw(mask)
        lx0 = pad - l
        ly0 = pad - t
        sw_s = round(stroke_width * S)
        fill_rgba = (0, 0, 0, 0) if stroke_color and color is None else color
        chunks = [(value, 0)] if positions is None else positions
        for ch, dx in chunks:
            if stroke_color and sw_s > 0:
                ld.text((lx0 + dx, ly0), ch, font=font, fill=fill_rgba, anchor='ls',
                        stroke_width=sw_s, stroke_fill=stroke_color)
                md.text((lx0 + dx, ly0), ch, font=font, fill=255 if color is None else 0, anchor='ls',
                        stroke_width=sw_s, stroke_fill=255)
            else:
                ld.text((lx0 + dx, ly0), ch, font=font, fill=fill_rgba, anchor='ls')
                md.text((lx0 + dx, ly0), ch, font=font, fill=255, anchor='ls')

        if angle:
            layer = layer.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
            mask = mask.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
            cx_px = round((x + width / 2) * S)
            cy_px = round((top + height / 2) * S)
            paste_x = cx_px - layer.width // 2
            paste_y = cy_px - layer.height // 2
        else:
            paste_x = round(x * S) - pad
            paste_y = round(top * S) - pad

        sample_hex = stroke_color if (stroke_color and color is None) else color
        fg = tuple(bytes.fromhex(sample_hex.lstrip('#')))
        pix, bg = mask.load(), self.im.load()
        samples = []
        for yy in range(1, mask.height - 1, 7):
            for xx in range(1, mask.width - 1, 7):
                gx, gy = paste_x + xx, paste_y + yy
                if pix[xx, yy] > 180 and 0 <= gx < W * S and 0 <= gy < H * S:
                    samples.append(contrast(fg, bg[gx, gy]))
        samples.sort()

        base = self.im.convert('RGBA')
        base.paste(layer, (paste_x, paste_y), layer)
        self.im = base.convert('RGB')
        self.draw = ImageDraw.Draw(self.im)

        style = ' font-style="italic"' if face == 'serif' else ''
        ls_attr = f' letter-spacing="{tracking * size:.2f}"' if tracking else ''
        if stroke_color and color is None:
            paint = f'fill="none" stroke="{stroke_color}" stroke-width="{stroke_width}" stroke-linejoin="round"'
        elif stroke_color:
            paint = f'fill="{color}" stroke="{stroke_color}" stroke-width="{stroke_width}" stroke-linejoin="round"'
        else:
            paint = f'fill="{color}"'
        rot_attr = f' transform="rotate({-angle} {x + width / 2:.2f} {top + height / 2:.2f})"' if angle else ''
        self.svg.append(
            f'<text x="{penx:.3f}" y="{baseline:.3f}" font-family="{FONT_NAMES[face]}" font-size="{size}"{style}{ls_attr} {paint}{rot_attr}>{escape(value)}</text>'
        )
        self.boxes.append({
            'text': value,
            'role': role,
            'font': FONT_FILES[face],
            'font_size': size,
            'box': bounds,
            'fill': sample_hex,
            'contrast_samples': len(samples),
            'sampled_contrast_p05': round(samples[int(len(samples) * .05)], 3) if samples else None
        })
        return width, height

    def pill(self, value, cx, top, size, face, bg_color, fg_color, px=34, py=15, angle=0, tracking=0, role='support'):
        self.used_fonts.add(face)
        font = ImageFont.truetype(str(FONTS / FONT_FILES[face]), round(size * S))
        l, t, r, b, _ = self._measure_tracked(value, font, tracking * size * S)
        tw, th = (r - l) / S, (b - t) / S
        bw, bh = tw + 2 * px, th + 2 * py
        x = cx - bw / 2
        if angle == 0:
            self.rect(x, top, bw, bh, bg_color, radius=bh / 2)
            self.text(value, x + px, top + py, size, face, fg_color, role=role, tracking=tracking)
        else:
            self.rect(x, top, bw, bh, bg_color, radius=6)
            self.text(value, x + px, top + py, size, face, fg_color, role=role, tracking=tracking)
        return bw, bh

    def label(self, value, x, top, size, maxw=950, pad=15):
        font = ImageFont.truetype(str(FONTS / FONT_FILES['condensed']), size * S)
        l, t, r, b = font.getbbox(value, anchor='ls')
        bw, bh = (r - l) / S + 2 * pad, (b - t) / S + 2 * pad
        self.rect(x, top, bw, bh, WINK)
        self.text(value, x + pad, top + pad, size, 'condensed', WPAPER, maxw=maxw)
        return bw, bh

    def star(self, x, y, radius=42, color=RED, width=7):
        for a in [0, math.pi / 4, math.pi / 2, 3 * math.pi / 4]:
            dx, dy = math.cos(a) * radius, math.sin(a) * radius
            self.line([(x - dx, y - dy), (x + dx, y + dy)], color, width)

    def header(self, color=INK, face='body', center='CREATIVE PRACTICE', yearcolor=None):
        self.text('REKA', 64, 52, 27, face, color, role='brand')
        self.text(center, 414, 57, 20, 'body', color, role='metadata', maxw=420)
        self.text('2026', 942, 57, 20, 'body', yearcolor or color, role='metadata', maxw=74)

    def footer(self, color=INK, left='IDEAS / PEOPLE / PURPOSE', top=1370):
        self.text(left, 64, top, 20, 'body', color, role='metadata', maxw=640)
        code = self.key.upper()
        for a, b in [('BOLD', 'BN'), ('WARM', 'WE'), ('EMERALD', 'UE'), ('KINETIC', 'KR'), ('STUDIO', 'SA'), ('SWISS', 'SS'), ('ATELIER', 'AP'), ('RISO', 'RL')]:
            code = code.replace(a, b)
        self.text(code + ' / STUDY', 832, top, 18, 'body', color, role='metadata', maxw=184)

    def save(self, title):
        target = OUT / 'posters'
        target.mkdir(exist_ok=True, parents=True)
        raster = self.im.resize((W, H), Image.Resampling.LANCZOS)
        raster.save(target / (self.key + '.png'), optimize=True, icc_profile=ICC)
        raster.save(target / (self.key + '.jpg'), quality=88, subsampling=0,
                    optimize=True, icc_profile=ICC)
        css = []
        for face in sorted(self.used_fonts):
            fonturi = uri((FONTS / FONT_FILES[face]).read_bytes(), 'font/ttf')
            css.append('@font-face{font-family:' + FONT_NAMES[face] + ';src:url(' + fonturi + ');' +
                       ('font-style:italic;' if face == 'serif' else '') + '}')
        photo = uri((OUT / 'photos' / (self.key + '.jpg')).read_bytes(), 'image/jpeg')
        notices = []
        for file in sorted({FONT_OFL[f] for f in self.used_fonts} | {'anton-OFL.txt'}):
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
                  'photo_sha256': hashlib.sha256((OUT / 'photos' / (self.key + '.jpg')).read_bytes()).hexdigest(),
                  'photos': self.photos, 'text': self.boxes,
                  'note': 'Geometry and sampled contrast are QA evidence, not aesthetic approval. SVG retains editable text and an embedded original photo.'}
        (target / (self.key + '.layout.json')).write_text(json.dumps(layout, ensure_ascii=False, indent=2) + '\n')
        low = [b['text'] for b in self.boxes if b['role'] == 'headline' and b['sampled_contrast_p05'] is not None and b['sampled_contrast_p05'] < 3]
        print(self.key, len(self.boxes), 'text layers;', 'headline p05 warning: ' + str(low) if low else 'headline samples ≥ 3:1')


# --- Existing BOLD / NEON (bold-02..05) ---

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


# --- Existing WARM / EDITORIAL (warm-02..05) ---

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


# --- New Family C: URBAN / EMERALD (emerald-01..05, Reference 1.jpg) ---

def _emerald_chrome(p, right_label='URBAN EDITORIAL'):
    p.scrim(0, 0, W, 190, EINK, max_alpha=155, direction='top')
    p.scrim(0, 1080, W, 360, EINK, max_alpha=185, direction='bottom')
    p.text('@reka.studio', 64, 52, 22, 'body', '#D9DDD4', role='brand', maxw=320)
    p.text(right_label, 680, 52, 22, 'body', '#D9DDD4', role='metadata', maxw=336, align='right')
    p.line([(64, 1364), (800, 1364)], '#9AA397', 1.6)
    p.text('EXPLORE MORE', 824, 1354, 21, 'body', EPAPER, role='metadata', maxw=192, align='right')


def emerald01():
    p = Print('emerald-01', EINK)
    p.photo(0, 0, W, H, .5, .45)
    _emerald_chrome(p, 'STREET JOURNAL')
    p.text('Gaya punya suara...', 240, 1020, 68, 'script', EMERALD, maxw=680, role='support', angle=3)
    p.text('KARAKTER', 64, 1110, 148, 'slab', None, maxw=952, stroke_color=EPAPER, stroke_width=3.2, align='center')
    p.save('Karakter.')


def emerald02():
    p = Print('emerald-02', EINK)
    p.photo(0, 0, W, H, .55, .45)
    p.scrim(0, 760, W, 680, EINK, max_alpha=175, direction='bottom')
    _emerald_chrome(p, 'URBAN SILHOUETTE')
    p.text('BERANI', 64, 835, 136, 'slab', None, maxw=640, stroke_color=EPAPER, stroke_width=3.0)
    p.text('TAMPIL', 64, 975, 136, 'slab', None, maxw=640, stroke_color=EPAPER, stroke_width=3.0)
    p.text('Ekspresi tanpa kompromi...', 66, 1138, 66, 'script', EMERALD, maxw=760, role='support', angle=2)
    p.save('Berani tampil.')


def emerald03():
    p = Print('emerald-03', EINK)
    p.photo(0, 0, W, H, .55, .42)
    p.scrim(0, 0, 820, H, EINK, max_alpha=215, direction='left')
    _emerald_chrome(p, 'VISUAL ARCHIVE')
    p.text('ARAH BARU', 64, 510, 24, 'body', EMERALD, role='support', tracking=0.22)
    p.text('GAYA', 64, 560, 148, 'slab', None, maxw=580, stroke_color=EPAPER, stroke_width=3.2)
    p.text('TANPA', 64, 718, 148, 'slab', None, maxw=580, stroke_color=EPAPER, stroke_width=3.2)
    p.text('BATAS.', 64, 876, 148, 'slab', None, maxw=580, stroke_color=EPAPER, stroke_width=3.2)
    p.text('Hadir', 392, 975, 86, 'script', EMERALD, maxw=320, role='support', angle=8)
    p.text('TETAP RINGKAS. TETAP TEGAS.', 66, 1110, 26, 'body', EPAPER, role='support', maxw=600)
    p.save('Gaya tanpa batas.')


def emerald04():
    p = Print('emerald-04', EINK)
    p.photo(0, 0, W, H, .5, .5)
    p.scrim(0, 0, W, 380, EINK, max_alpha=165, direction='top')
    _emerald_chrome(p, 'MATERIAL STUDY')
    p.text('DETAIL TEGAS', 64, 165, 118, 'slab', None, maxw=952, stroke_color=EPAPER, stroke_width=3.0, align='center')
    p.text('BUKAN SEKADAR AKSESORI', 64, 1165, 28, 'body', EMERALD, role='support', maxw=860, tracking=0.05)
    p.text('KARAKTER ADA DI DETAILNYA.', 64, 1210, 32, 'body', EPAPER, role='support', maxw=880)
    p.save('Detail tegas.')


def emerald05():
    p = Print('emerald-05', EINK)
    p.photo(0, 0, W, H, .6, .5)
    p.scrim(0, 0, 760, H, EINK, max_alpha=155, direction='left')
    _emerald_chrome(p, 'CITY MOTION')
    p.text('ARAH', 64, 660, 144, 'slab', None, maxw=620, stroke_color=EPAPER, stroke_width=3.1)
    p.text('BARU', 64, 814, 144, 'slab', None, maxw=620, stroke_color=EPAPER, stroke_width=3.1)
    p.text('KOTA.', 64, 968, 144, 'slab', None, maxw=620, stroke_color=EPAPER, stroke_width=3.1)
    p.text('Kendali', 298, 930, 82, 'script', EMERALD, maxw=420, role='support', angle=6)
    p.text('LANGKAH NYATA SETIAP HARI', 64, 1185, 26, 'body', EPAPER, role='support', maxw=660)
    p.save('Arah baru kota.')


# --- New Family D: KINETIC / RUN (kinetic-01..05, Reference 2.jpg) ---

def kinetic01():
    p = Print('kinetic-01', KINK)
    p.photo(0, 0, W, H, .5, .5)
    p.scrim(0, 0, W, 380, KINK, max_alpha=110, direction='top')
    p.scrim(0, 920, W, 520, KINK, max_alpha=200, direction='bottom')
    p.grain(8)
    for bullet, y in [('• SLOW PACE', 120), ('• STAY HEALTHY', 165), ('• BUILD ENDURANCE', 210)]:
        p.text(bullet, 180, y, 22, 'body', KPAPER, role='support', tracking=0.06)
    p.text('SATURDAY', 64, 1020, 26, 'body', KPAPER, role='support', tracking=0.14)
    p.text('Easy Run', 64, 1068, 206, 'marker', KPAPER, maxw=940)
    p.line([(64, 1335), (1016, 1335)], KPAPER, 2)
    p.text('MEETING POINT:', 64, 1362, 20, 'body', KPAPER, role='metadata')
    p.text('CENTRAL PARK LOOP · 06:30 AM', 480, 1362, 20, 'body', KPAPER, role='metadata', maxw=536, align='right')
    p.save('Easy Run')


def kinetic02():
    p = Print('kinetic-02', KINK)
    # Full-bleed dark concrete cap photo, shifted right-bottom with charcoal vignette so caps integrate smoothly
    p.photo(360, 420, 720, 860, .5, .5, contrast_boost=1.2)
    p.scrim(360, 420, 280, 860, KINK, max_alpha=255, direction='left')
    p.scrim(360, 420, 720, 260, KINK, max_alpha=255, direction='top')
    p.scrim(360, 1060, 720, 220, KINK, max_alpha=255, direction='bottom')
    p.grain(12)
    p.text('COMMUNITY EVENT', 64, 52, 20, 'body', KPAPER, role='metadata')
    p.text('FREE ENTRY', 450, 52, 20, 'body', KPAPER, role='metadata')
    p.text('@REKA.RUNCLUB', 810, 52, 20, 'body', KPAPER, role='metadata', maxw=206, align='right')
    p.rect(620, 145, 200, 52, '#2B2B29')
    p.text('Run for', 645, 155, 30, 'marker', KPAPER, role='support')
    p.text('WEEKEND', 64, 195, 165, 'brush', KPAPER, maxw=940, angle=2)
    p.text('RUNNING', 64, 385, 165, 'brush', KPAPER, maxw=940, angle=2)
    p.rect(250, 540, 310, 54, KSAND)
    p.text('Your Pace', 274, 548, 34, 'marker', KINK, role='support')
    p.text('CLUB', 64, 595, 175, 'brush', KPAPER, maxw=560, angle=2)
    p.rect(64, 1085, 290, 52, KPAPER)
    p.text('SATURDAY 14', 84, 1098, 28, 'condensed', KINK, role='support')
    p.rect(64, 1145, 340, 52, KPAPER)
    p.text('6 AM — 8 AM', 84, 1158, 28, 'condensed', KINK, role='support')
    p.rect(120, 1205, 420, 52, KPAPER)
    p.text('CENTRAL TRACK LOOP', 140, 1218, 28, 'condensed', KINK, role='support')
    p.line([(64, 1340), (1016, 1340)], KPAPER, 1.5)
    p.footer(KPAPER, 'FIND YOUR PACE. FIND YOUR PEOPLE.')
    p.save('Weekend Running Club')


def kinetic03():
    p = Print('kinetic-03', KINK)
    p.photo(0, 0, W, H, .5, .48)
    p.scrim(0, 0, W, 240, KINK, max_alpha=155, direction='top')
    p.scrim(0, 280, W, 640, KINK, max_alpha=185, direction='radial')
    p.scrim(0, 1020, W, 420, KINK, max_alpha=185, direction='bottom')
    p.grain(8)
    p.text('COMMUNITY EVENT', 64, 52, 20, 'body', KPAPER, role='metadata')
    p.text('FREE ENTRY', 465, 52, 20, 'body', KPAPER, role='metadata')
    p.text('@REKA.RUNCLUB', 800, 52, 20, 'body', KPAPER, role='metadata', maxw=216, align='right')
    p.text('SOCIAL RUN', 64, 370, 148, 'brush', KPAPER, maxw=952, align='center')
    p.text('COFFEE &', 64, 530, 138, 'brush', None, maxw=952, stroke_color=KPAPER, stroke_width=2.8, align='center')
    p.text('PARTY', 64, 670, 148, 'brush', None, maxw=952, stroke_color=KPAPER, stroke_width=2.8, align='center')
    p.text('Morning Garden Café', 64, 965, 34, 'condensed', KPAPER, maxw=952, role='support', align='center')
    p.text('Saturday, 21 November · 06:30 — 09:00 AM', 64, 1018, 24, 'body', KPAPER, maxw=952, role='support', align='center')
    p.line([(64, 1335), (1016, 1335)], KPAPER, 1.5)
    p.footer(KPAPER, '5K SOCIAL PACE / ALL LEVELS')
    p.save('Social Run Coffee & Party')


def kinetic04():
    p = Print('kinetic-04', KINK)
    p.photo(0, 0, W, H, .5, .48)
    p.scrim(0, 0, W, 620, KINK, max_alpha=195, direction='top')
    p.scrim(0, 960, W, 480, KINK, max_alpha=185, direction='bottom')
    p.grain(8)
    p.text('Trail Run', 64, 145, 194, 'marker', KPAPER, maxw=952)
    p.text('5KM', 340, 325, 118, 'brush', None, maxw=440, stroke_color=KPAPER, stroke_width=2.5, angle=4)
    p.text('SATURDAY,', 64, 1020, 38, 'condensed', KPAPER, role='support')
    p.text('19 DECEMBER', 64, 1068, 38, 'condensed', KPAPER, role='support')
    p.text('2026', 64, 1116, 38, 'condensed', KPAPER, role='support')
    p.text('at Pine Ridge City Park', 64, 1175, 24, 'body', KPAPER, role='support')
    p.line([(64, 1335), (1016, 1335)], KPAPER, 1.5)
    p.footer(KPAPER, 'MEET AT NORTH TRAILHEAD · 06:00')
    p.save('Trail Run 5KM')


def kinetic05():
    p = Print('kinetic-05', KTRACK)
    p.photo(0, 0, W, H, .5, .5)
    p.scrim(0, 0, W, 320, '#6B1C0E', max_alpha=175, direction='top')
    p.scrim(0, 620, W, 620, '#6B1C0E', max_alpha=165, direction='radial')
    p.grain(8)
    p.line([(64, 120), (1016, 120)], KPAPER, 2)
    p.text('SUNDAY', 64, 138, 22, 'body', KPAPER, role='metadata')
    p.text('10K TRACK SESSION', 390, 138, 22, 'body', KPAPER, role='metadata')
    p.text('06:00 — 08:00 AM', 790, 138, 22, 'body', KPAPER, role='metadata', maxw=226, align='right')
    p.line([(64, 178), (1016, 178)], KPAPER, 2)
    p.text('Run the', 64, 775, 168, 'brush', KPAPER, maxw=740, angle=6)
    p.text('Distance', 64, 940, 168, 'brush', KPAPER, maxw=740, angle=6)
    p.rect(64, 1245, 195, 48, KPAPER)
    p.text('FREE ENTRY', 84, 1256, 26, 'condensed', KTRACK, role='support')
    p.text('KR-05 / STUDY', 832, 1370, 18, 'body', KPAPER, role='metadata', maxw=184)
    p.save('Run the Distance')


# --- New Family E: STUDIO / AD (studio-01..05, Reference 3.jpg) ---

def _studio_header(p):
    p.text('REKA', 64, 46, 20, 'tight', '#FFFFFF', maxw=952, role='brand', align='center', tracking=0.04)
    p.text('CREATIVE', 64, 70, 19, 'tight', '#FFFFFF', maxw=952, role='metadata', align='center', tracking=0.04)
    p.text('STUDIO', 64, 94, 19, 'tight', '#FFFFFF', maxw=952, role='metadata', align='center', tracking=0.04)


def studio01():
    p = Print('studio-01', SINK)
    p.photo(0, 0, W, H, .5, .45)
    p.scrim(0, 0, W, 200, SINK, max_alpha=95, direction='top')
    p.scrim(0, 420, W, 620, SINK, max_alpha=145, direction='radial')
    p.scrim(0, 1180, W, 260, SINK, max_alpha=110, direction='bottom')
    _studio_header(p)
    p.text('Generate', 64, 520, 148, 'tight', '#FFFFFF', maxw=952, align='center', tracking=-0.045)
    p.text('AI', 150, 668, 160, 'serif', '#FFFFFF', maxw=190, role='headline')
    p.text('Product', 345, 672, 148, 'tight', '#FFFFFF', maxw=610, tracking=-0.045)
    p.text('Shoots', 64, 822, 148, 'tight', '#FFFFFF', maxw=952, align='center', tracking=-0.045)
    p.pill('GENERATE SHOOTS WITH AI', W / 2, 1280, 20, 'tight', SPAPER, SINK, px=36, py=16, tracking=0.03)
    p.save('Generate AI Product Shoots')


def studio02():
    p = Print('studio-02', SINK)
    p.photo(0, 0, W, H, .5, .42)
    p.scrim(0, 420, W, 1020, SINK, max_alpha=225, direction='bottom')
    p.scrim(0, 580, W, 420, SINK, max_alpha=110, direction='radial')
    _studio_header(p)
    p.text('Create', 64, 770, 218, 'tight', '#FFFFFF', maxw=952, align='center', tracking=-0.05)
    p.text('Ads', 64, 975, 224, 'tight', '#FFFFFF', maxw=952, align='center', tracking=-0.05)
    p.text('for Brands', 64, 1190, 146, 'serif', '#FFFFFF', maxw=952, align='center')
    p.save('Create Ads for Brands')


def studio03():
    p = Print('studio-03', '#154794')
    p.photo(0, 0, W, H, .5, .45)
    p.scrim(0, 0, W, 200, '#0C2D66', max_alpha=90, direction='top')
    p.scrim(0, 660, W, 520, '#0C2D66', max_alpha=155, direction='radial')
    p.scrim(0, 1160, W, 280, '#0C2D66', max_alpha=125, direction='bottom')
    _studio_header(p)
    p.text('How we craft', 280, 725, 42, 'tight', '#FFFFFF', maxw=600, role='support', tracking=-0.03)
    p.text('Identity', 165, 765, 220, 'tight', '#FFFFFF', maxw=850, tracking=-0.05)
    p.text('for Agencies', 240, 985, 112, 'serif', '#FFFFFF', maxw=740)
    p.pill('HIGHEST ROI WORKFLOWS ->', W / 2, 1280, 20, 'tight', SPAPER, SINK, px=36, py=16, tracking=0.03)
    p.save('Craft Identity for Agencies')


def studio04():
    p = Print('studio-04', STERRA)
    p.photo(0, 0, W, H, .5, .45)
    p.scrim(0, 0, W, 200, SINK, max_alpha=90, direction='top')
    p.scrim(0, 520, 820, 920, SINK, max_alpha=195, direction='left')
    p.scrim(0, 980, W, 460, SINK, max_alpha=175, direction='bottom')
    _studio_header(p)
    p.text('Brand', 64, 640, 150, 'tight', '#FFFFFF', maxw=460, tracking=-0.05)
    p.text('System', 64, 780, 150, 'tight', '#FFFFFF', maxw=480, tracking=-0.05)
    p.text('Hacks', 64, 920, 150, 'tight', '#FFFFFF', maxw=440, tracking=-0.05)
    p.text('for Creators', 64, 1085, 106, 'serif', '#FFFFFF', maxw=580)
    p.text('How smart brands scale with intent ->', 64, 1340, 26, 'tight', '#FFFFFF', maxw=952, role='support', align='center')
    p.save('Brand System Hacks for Creators')


def studio05():
    p = Print('studio-05', '#134696')
    p.photo(0, 0, W, H, .5, .48)
    p.scrim(0, 0, W, 460, '#0D2E66', max_alpha=165, direction='top')
    p.scrim(0, 980, W, 460, '#0D2E66', max_alpha=160, direction='bottom')
    _studio_header(p)
    p.text('How we design', 64, 135, 38, 'tight', '#FFFFFF', maxw=952, role='support', align='center', tracking=-0.03)
    p.text('Visual', 64, 172, 232, 'tight', '#FFFFFF', maxw=952, align='center', tracking=-0.055)
    p.text('to launch a', 110, 1110, 42, 'tight', '#FFFFFF', maxw=460, role='support', tracking=-0.03)
    p.text('product', 64, 1142, 236, 'tight', '#FFFFFF', maxw=952, align='center', tracking=-0.055)
    p.save('Visual to launch a product')


# --- New Family F: SWISS / SYSTEM (swiss-01..05, Modernist Architectural Grid) ---

def swiss01():
    p = Print('swiss-01', SWPAPER)
    p.line([(64, 115), (1016, 115)], SWINK, 2)
    p.line([(356, 115), (356, 1330)], SWINK, 1.5)
    p.line([(64, 495), (1016, 495)], SWINK, 1.5)
    p.line([(64, 1330), (1016, 1330)], SWINK, 2)
    p.text('REKA / SYS-06', 64, 52, 20, 'mono', SWINK, role='brand')
    p.text('MODULAR ARCHITECTURE', 410, 52, 20, 'mono', SWBLUE, role='metadata', maxw=400)
    p.text('2026', 940, 52, 20, 'mono', SWINK, role='metadata')
    p.text('FORM', 64, 145, 132, 'swiss', SWBLUE, maxw=860, tracking=-0.035)
    p.text('FOLLOWS', 64, 260, 132, 'swiss', SWBLUE, maxw=860, tracking=-0.035)
    p.text('ORDER.', 64, 375, 132, 'swiss', SWINK, maxw=860, tracking=-0.035)
    p.photo(376, 515, 640, 795, .5, .5, border=SWINK)
    for idx, line in enumerate(['REF // SS-01', 'GRID // 03x04', 'AXIS // ORTHO', 'SCALE // 1:1', 'MODE // SYSTEM']):
        p.text(line, 64, 535 + idx * 44, 19, 'mono', SWINK, role='support', maxw=270)
    p.circle(135, 1215, 58, fill=SWBLUE)
    p.text('01', 102, 1192, 42, 'mono', SWPAPER, role='metadata')
    p.footer(SWINK, 'INTERNATIONAL TYPOGRAPHIC SYSTEM')
    p.save('Form follows order.')


def swiss02():
    p = Print('swiss-02', SWBLUE)
    p.text('REKA / OPTICS', 64, 52, 20, 'mono', SWPAPER, role='brand')
    p.text('CATALOG NO. 02', 780, 52, 20, 'mono', SWPAPER, role='metadata', maxw=236, align='right')
    p.line([(64, 112), (1016, 112)], SWPAPER, 2)
    p.text('PRECISION', 64, 142, 182, 'swiss', SWPAPER, maxw=952, tracking=-0.04)
    p.photo(64, 385, 952, 600, .5, .5, border=SWPAPER)
    p.text('CRAFT.', 64, 1025, 182, 'swiss', SWPAPER, maxw=640, tracking=-0.04)
    p.line([(64, 1245), (1016, 1245)], SWPAPER, 1.5)
    p.text('ANODIZED ALUMINUM / OPTICAL GLASS', 64, 1272, 21, 'mono', SWPAPER, role='support', maxw=640)
    p.text('SS-02 / STUDY', 820, 1365, 18, 'mono', SWPAPER, role='metadata', maxw=196, align='right')
    p.save('Precision craft.')


def swiss03():
    p = Print('swiss-03', SWINK)
    p.photo(540, 0, 540, H, .5, .5)
    p.rect(0, 0, 540, H, SWINK)
    p.line([(540, 0), (540, H)], SWPAPER, 2)
    p.text('REKA', 48, 52, 22, 'mono', SWPAPER, role='brand')
    p.text('[ 03 / SYSTEM ]', 48, 130, 20, 'mono', '#8AB4FF', role='metadata')
    for i, word in enumerate(['STRUC', 'TURE', 'AS', 'VOICE.']):
        c = '#8AB4FF' if i == 3 else SWPAPER
        p.text(word, 48, 250 + i * 145, 132, 'swiss', c, maxw=450, tracking=-0.035)
    p.line([(48, 920), (492, 920)], '#494E58', 1.5)
    p.text('MODULAR FACADE', 48, 950, 21, 'mono', SWPAPER, role='support', maxw=440)
    p.text('47.3769° N / 8.5417° E', 48, 988, 19, 'mono', '#A7B0BF', role='metadata', maxw=440)
    p.text('SS-03 / STUDY', 48, 1365, 18, 'mono', SWPAPER, role='metadata')
    p.save('Structure as voice.')


def swiss04():
    p = Print('swiss-04', SWPAPER)
    p.text('REKA / OBJECTS', 64, 52, 20, 'mono', SWINK, role='brand')
    p.text('FORM / AUDIO / GRID', 660, 52, 20, 'mono', SWINK, role='metadata', maxw=356, align='right')
    p.photo(64, 128, 952, 740, .5, .5, border=SWINK)
    p.circle(930, 214, 58, fill=SWBLUE)
    p.text('04', 900, 191, 38, 'mono', SWPAPER, role='metadata')
    p.line([(64, 910), (1016, 910)], SWINK, 2)
    p.text('DESIGNED', 64, 945, 168, 'swiss', SWINK, maxw=952, tracking=-0.04)
    p.text('TO LAST.', 64, 1115, 168, 'swiss', SWBLUE, maxw=740, tracking=-0.04)
    p.line([(64, 1325), (1016, 1325)], SWINK, 1.5)
    p.footer(SWINK, 'INDUSTRIAL SPECIFICATION / 2026')
    p.save('Designed to last.')


def swiss05():
    p = Print('swiss-05', SWINK)
    p.photo(0, 0, W, H, .5, .5)
    p.rect(0, 0, W, 330, SWINK)
    p.rect(0, 1110, W, 330, SWBLUE)
    p.text('REKA / ATRIUM', 64, 42, 20, 'mono', SWPAPER, role='brand')
    p.text('OCULUS STUDY', 760, 42, 20, 'mono', '#8AB4FF', role='metadata', maxw=256, align='right')
    p.text('CLARITY', 64, 102, 208, 'swiss', SWPAPER, maxw=952, tracking=-0.045)
    p.text('IN MOTION.', 64, 1152, 132, 'swiss', SWPAPER, maxw=660, tracking=-0.035)
    p.text('INDEX / F-05', 790, 1170, 20, 'mono', SWPAPER, role='metadata', maxw=226, align='right')
    p.text('SCALE / 1:1', 790, 1205, 20, 'mono', SWPAPER, role='metadata', maxw=226, align='right')
    p.line([(64, 1335), (1016, 1335)], SWPAPER, 1.5)
    p.text('GEOMETRIC LIGHT & CONCRETE', 64, 1365, 20, 'mono', SWPAPER, role='metadata', maxw=520)
    p.text('SS-05 / STUDY', 820, 1365, 18, 'mono', SWPAPER, role='metadata', maxw=196, align='right')
    p.save('Clarity in motion.')


# --- New ATELIER / PLUM (atelier-01..05) ---

def atelier01():
    p = Print('atelier-01', APLUM)
    p.photo(0, 0, W, H, .5, .58)
    p.scrim(0, 0, W, 620, APLUM, 220, 'top')
    p.scrim(0, 1080, W, 360, APLUM, 225, 'bottom')
    p.rect(36, 36, W - 72, H - 72, None, stroke=AGOLD, width=2)
    p.text('REKA / ATELIER', 68, 62, 19, 'mono', AIVORY, role='brand', maxw=340)
    p.text('EDITION NO. 01', 700, 62, 19, 'mono', AGOLD, role='metadata', maxw=312, align='right')
    p.line([(68, 106), (1012, 106)], AGOLD, 1.5)
    p.text('PURE', 68, 148, 134, 'didone', AIVORY, maxw=430, tracking=-0.02)
    p.text('FORM.', 68, 282, 134, 'didone', AIVORY, maxw=430, tracking=-0.02)
    p.text('RITUAL.', 68, 416, 134, 'didone', AGOLD, maxw=390, tracking=-0.02)
    p.line([(68, 1265), (1012, 1265)], AGOLD, 1.5)
    p.text('BOTANICAL EXTRACTION / TRAVERTINE', 68, 1296, 18, 'mono', AIVORY, role='support', maxw=580)
    p.text('AP-01 / STUDY', 816, 1296, 18, 'mono', AGOLD, role='metadata', maxw=196, align='right')
    p.save('Pure form ritual.')


def atelier02():
    p = Print('atelier-02', APLUM)
    p.rect(40, 40, W - 80, H - 80, None, stroke=AGOLD, width=1.5)
    p.text('REKA / PARFUMERIE', 74, 68, 19, 'mono', AIVORY, role='brand', maxw=360)
    p.text('SERIES II', 760, 68, 19, 'mono', AGOLD, role='metadata', maxw=246, align='right')
    p.text('QUIET', 74, 152, 174, 'didone', AIVORY, maxw=932, align='center', tracking=-0.02)
    p.photo(170, 355, 740, 740, .5, .52, border=AGOLD)
    p.text('radiance.', 74, 1126, 128, 'serif', AGOLD, maxw=932, align='center')
    p.line([(74, 1290), (1006, 1290)], AGOLD, 1.5)
    p.text('CRYSTAL FLACON / BURGUNDY SILK', 74, 1322, 18, 'mono', AIVORY, role='metadata', maxw=560)
    p.text('AP-02 / STUDY', 810, 1322, 18, 'mono', AGOLD, role='metadata', maxw=196, align='right')
    p.save('Quiet radiance.')


def atelier03():
    p = Print('atelier-03', AIVORY)
    p.photo(0, 600, W, 840, .5, .55)
    p.scrim(0, 1240, W, 200, APLUM, 220, 'bottom')
    p.rect(0, 0, W, 600, AIVORY)
    p.text('REKA / TABLE', 64, 52, 19, 'mono', APLUM, role='brand', maxw=320)
    p.text('CULINARY STUDY', 680, 52, 19, 'mono', APLUM, role='metadata', maxw=336, align='right')
    p.line([(64, 96), (1016, 96)], APLUM, 1.5)
    p.text('TASTE', 64, 132, 136, 'didone', APLUM, maxw=952, tracking=-0.025)
    p.text('WITHOUT', 64, 266, 136, 'didone', APLUM, maxw=952, tracking=-0.025)
    p.text('HASTE.', 64, 400, 136, 'didone', APLUM, maxw=952, tracking=-0.025)
    p.line([(64, 560), (1016, 560)], AGOLD, 3)
    p.text('MATTE CERAMIC & BRUSHED BRASS', 64, 1360, 18, 'mono', AIVORY, role='metadata', maxw=560)
    p.text('AP-03 / STUDY', 820, 1360, 18, 'mono', AGOLD, role='metadata', maxw=196, align='right')
    p.save('Taste without haste.')


def atelier04():
    p = Print('atelier-04', APLUM)
    p.photo(420, 0, 660, H, .65, .55)
    p.rect(0, 0, 420, H, APLUM)
    p.line([(420, 0), (420, H)], AGOLD, 2)
    p.text('REKA', 48, 52, 22, 'mono', AIVORY, role='brand')
    p.text('NO. 04 / STILLNESS', 48, 118, 18, 'mono', AGOLD, role='metadata', maxw=324)
    p.text('QUIET', 48, 290, 116, 'didone', AIVORY, maxw=332, tracking=-0.02)
    p.text('GOLD.', 48, 412, 116, 'didone', AIVORY, maxw=332, tracking=-0.02)
    p.text('crafted in', 48, 558, 76, 'serif', AGOLD, maxw=332)
    p.text('stillness.', 48, 642, 76, 'serif', AGOLD, maxw=332)
    p.line([(48, 1210), (372, 1210)], AGOLD, 1.5)
    p.text('CALLA / SILK / BRASS', 48, 1244, 18, 'mono', AIVORY, role='support', maxw=324)
    p.text('AP-04 / STUDY', 48, 1360, 18, 'mono', AGOLD, role='metadata', maxw=324)
    p.save('Quiet gold.')


def atelier05():
    p = Print('atelier-05', APLUM)
    p.photo(0, 0, W, H, .5, .45)
    p.scrim(0, 0, W, 240, APLUM, 185, 'top')
    p.text('REKA / ARCHITECTURE', 64, 52, 19, 'mono', AIVORY, role='brand', maxw=420)
    p.text('TRAVERTINE ARCH', 700, 52, 19, 'mono', AGOLD, role='metadata', maxw=316, align='right')
    p.rect(64, 920, W - 128, 456, AIVORY)
    p.rect(78, 934, W - 156, 428, None, stroke=AGOLD, width=1.5)
    p.text('SPACE', 106, 964, 126, 'didone', APLUM, maxw=868, tracking=-0.025)
    p.text('TO BREATHE.', 106, 1094, 118, 'didone', APLUM, maxw=868, tracking=-0.025)
    p.line([(106, 1254), (974, 1254)], APLUM, 1.5)
    p.text('LIMESTONE VAULT / AFTERNOON SUN', 106, 1288, 18, 'mono', APLUM, role='metadata', maxw=560)
    p.text('AP-05 / STUDY', 778, 1288, 18, 'mono', APLUM, role='metadata', maxw=196, align='right')
    p.save('Space to breathe.')


# --- New RISO / LILAC (riso-01..05) ---

def riso01():
    p = Print('riso-01', RLILAC)
    p.grain(7)
    p.circle(860, 220, 148, fill=RCORAL)
    for r_i in range(4):
        for c_i in range(4):
            p.circle(810 + c_i * 34, 170 + r_i * 34, 4, fill=RVIOLET)
    p.text('REKA // ZINE', 64, 52, 20, 'mono', RVIOLET, role='brand', maxw=360)
    p.text('ISSUE 01', 790, 52, 20, 'mono', RVIOLET, role='metadata', maxw=226, align='right')
    p.text('LOUD', 64, 134, 166, 'syne', RVIOLET, maxw=760, tracking=-0.04)
    p.text('SIGNAL.', 64, 304, 166, 'syne', RVIOLET, maxw=940, tracking=-0.04)
    p.rect(80, 540, 936, 700, RCORAL)
    p.rect(64, 524, 936, 700, RVIOLET)
    p.photo(72, 532, 920, 684, .5, .62)
    p.rect(64, 1282, 952, 96, RVIOLET)
    p.text('ANALOG SYNTHESIS / 240 DPI OVERPRINT', 90, 1316, 19, 'mono', RLILAC, role='support', maxw=640)
    p.text('RL-01 / STUDY', 794, 1316, 18, 'mono', RCORAL, role='metadata', maxw=196, align='right')
    p.save('Loud signal.')


def riso02():
    p = Print('riso-02', RVIOLET)
    p.grain(8)
    p.text('REKA // PRESS', 64, 52, 20, 'mono', RLILAC, role='brand', maxw=360)
    p.text('MORNING EDITION', 680, 52, 20, 'mono', RCORAL, role='metadata', maxw=336, align='right')
    p.rect(80, 148, 936, 710, RCORAL)
    p.photo(64, 132, 936, 710, .5, .5, border=RLILAC)
    p.text('FRESH', 64, 898, 166, 'syne', RLILAC, maxw=952, tracking=-0.04)
    p.text('EDITION.', 64, 1068, 166, 'syne', RCORAL, maxw=952, tracking=-0.04)
    p.line([(64, 1296), (1016, 1296)], RLILAC, 2)
    p.text('ARTISAN PASTRY / LILAC TABLE', 64, 1334, 19, 'mono', RLILAC, role='metadata', maxw=560)
    p.text('RL-02 / STUDY', 820, 1334, 18, 'mono', RCORAL, role='metadata', maxw=196, align='right')
    p.save('Fresh edition.')


def riso03():
    p = Print('riso-03', RLILAC)
    p.grain(6)
    p.circle(235, 310, 168, fill=RCORAL)
    p.text('REKA // AUDIO', 64, 52, 20, 'mono', RVIOLET, role='brand', maxw=360)
    p.text('FREQ. 03', 790, 52, 20, 'mono', RVIOLET, role='metadata', maxw=226, align='right')
    p.text('TACTILE', 64, 166, 144, 'syne', RVIOLET, maxw=952, tracking=-0.04)
    p.text('FREQ.', 64, 318, 144, 'syne', RVIOLET, maxw=952, tracking=-0.04)
    p.rect(82, 540, 934, 680, RVIOLET)
    p.photo(64, 522, 934, 680, .5, .55, border=RVIOLET)
    p.line([(64, 1292), (1016, 1292)], RVIOLET, 3)
    p.text('ACRYLIC PRISM & CHROME MONITORING', 64, 1330, 19, 'mono', RVIOLET, role='metadata', maxw=620)
    p.text('RL-03 / STUDY', 820, 1330, 18, 'mono', RVIOLET, role='metadata', maxw=196, align='right')
    p.save('Tactile freq.')


def riso04():
    p = Print('riso-04', RCORAL)
    p.grain(8)
    p.text('REKA // PAPER', 64, 52, 20, 'mono', RVIOLET, role='brand', maxw=360)
    p.text('300 GSM UNCOATED', 660, 52, 20, 'mono', RVIOLET, role='metadata', maxw=356, align='right')
    p.text('INK', 64, 118, 178, 'syne', RVIOLET, maxw=952, tracking=-0.04)
    p.rect(64, 298, 952, 154, RVIOLET)
    p.text('ON PAPER.', 88, 324, 118, 'syne', RLILAC, maxw=904, maxh=102, tracking=-0.04)
    p.rect(80, 514, 936, 720, RVIOLET)
    p.photo(64, 498, 936, 720, .5, .5, border=RLILAC)
    p.rect(64, 1278, 952, 98, RVIOLET)
    p.text('TACTILE STOCK / HANDMADE CERAMIC', 90, 1314, 19, 'mono', RLILAC, role='support', maxw=620)
    p.text('RL-04 / STUDY', 794, 1314, 18, 'mono', RCORAL, role='metadata', maxw=196, align='right')
    p.save('Ink on paper.')


def riso05():
    p = Print('riso-05', RLILAC)
    p.grain(7)
    p.line([(44, 72), (84, 72)], RVIOLET, 3)
    p.line([(64, 52), (64, 92)], RVIOLET, 3)
    p.text('REKA // SESSION', 110, 58, 20, 'mono', RVIOLET, role='brand', maxw=380)
    p.text('44.1 KHZ / MONO', 680, 58, 20, 'mono', RVIOLET, role='metadata', maxw=336, align='right')
    p.text('OPEN', 64, 146, 178, 'syne', RVIOLET, maxw=952, tracking=-0.04)
    p.text('STUDIO.', 64, 326, 152, 'syne', RVIOLET, maxw=952, tracking=-0.04)
    p.rect(64, 504, 952, 58, RCORAL)
    p.text('LATE NIGHT RECORDING / ZINE ARCHIVE NO. 05', 86, 520, 19, 'mono', RVIOLET, role='support', maxw=908)
    p.photo(64, 596, 952, 684, .5, .55, border=RVIOLET)
    p.line([(64, 1320), (1016, 1320)], RVIOLET, 3)
    p.text('CONDENSER & COBALT LAMP', 64, 1354, 19, 'mono', RVIOLET, role='metadata', maxw=520)
    p.text('RL-05 / STUDY', 820, 1354, 18, 'mono', RVIOLET, role='metadata', maxw=196, align='right')
    p.save('Open studio.')


# --- New Family I: QUIET / LUXE (quiet-01..05) ---

def _quiet_brackets(p, x, y, w, h, color, tick=18):
    for pts in (
        [(x, y + tick), (x, y), (x + tick, y)],
        [(x + w - tick, y), (x + w, y), (x + w, y + tick)],
        [(x, y + h - tick), (x, y + h), (x + tick, y + h)],
        [(x + w - tick, y + h), (x + w, y + h), (x + w, y + h - tick)],
    ):
        p.line(pts, color, 2)


def quiet01():
    p = Print('quiet-01', QPAPER)
    p.grain(4)
    p.text('REKA // GALLERY', 64, 56, 19, 'body', QINK, role='brand', maxw=320, tracking=0.14)
    p.text('EDITION 09', 720, 56, 19, 'body', QTAUPE, role='metadata', maxw=296, align='right', tracking=0.14)
    p.line([(64, 102), (1016, 102)], QBRONZE, 1.5)
    p.photo(88, 146, 904, 760, .5, .52)
    _quiet_brackets(p, 74, 132, 932, 788, QBRONZE, 20)
    p.text('QUIET', 64, 962, 136, 'cormorant', QINK, maxw=952)
    p.text('FORM.', 64, 1094, 136, 'cormorant', QINK, maxw=952)
    p.text('Stillness speaks.', 64, 1236, 54, 'serif', QTAUPE, role='support', maxw=540)
    p.line([(64, 1318), (1016, 1318)], QINK, 1)
    p.text('TRAVERTINE & BOUCLE', 64, 1348, 18, 'body', QINK, role='metadata', maxw=540, tracking=0.10)
    p.text('QL-01 / STUDY', 820, 1348, 18, 'body', QINK, role='metadata', maxw=196, align='right')
    p.save('Quiet form.')


def quiet02():
    p = Print('quiet-02', QPAPER)
    p.photo(0, 0, W, H, .55, .48)
    p.scrim(0, 0, W, 540, QPAPER, max_alpha=245, direction='top')
    p.scrim(0, 1140, W, 300, QINK, max_alpha=215, direction='bottom')
    p.text('REKA // ATELIER', 64, 52, 19, 'body', QINK, role='brand', maxw=320, tracking=0.14)
    p.text('CASHMERE', 720, 52, 19, 'body', QINK, role='metadata', maxw=296, align='right', tracking=0.14)
    p.line([(64, 96), (1016, 96)], QBRONZE, 1.5)
    p.text('LESS NOISE.', 64, 132, 118, 'cormorant', QINK, maxw=952)
    p.text('MORE PRESENCE.', 64, 246, 106, 'cormorant', QINK, maxw=952)
    p.text('Tailored calm on limestone.', 64, 368, 44, 'serif', QTAUPE, role='support', maxw=680)
    p.line([(64, 1320), (1016, 1320)], QBRONZE, 1.5)
    p.text('CALFSKIN & WOOL ARCHIVE', 64, 1350, 18, 'body', QPAPER, role='metadata', maxw=520, tracking=0.08)
    p.text('QL-02 / STUDY', 820, 1350, 18, 'body', QPAPER, role='metadata', maxw=196, align='right')
    p.save('Less noise.')


def quiet03():
    p = Print('quiet-03', QINK)
    p.grain(4)
    p.text('REKA // TABLE', 64, 56, 19, 'body', QPAPER, role='brand', maxw=320, tracking=0.14)
    p.text('MORNING LIGHT', 700, 56, 19, 'body', QBRONZE, role='metadata', maxw=316, align='right', tracking=0.14)
    p.line([(64, 104), (1016, 104)], QBRONZE, 1.5)
    p.text('TASTE IN', 64, 134, 128, 'cormorant', QPAPER, maxw=952)
    p.text('SILENCE.', 64, 260, 128, 'cormorant', QBRONZE, maxw=952)
    p.photo(64, 434, 952, 836, .5, .55, border=QBRONZE)
    p.line([(64, 1318), (1016, 1318)], QBRONZE, 1.5)
    p.text('MATTE STONEWARE & BELGIAN LINEN', 64, 1350, 18, 'body', QPAPER, role='metadata', maxw=640, tracking=0.08)
    p.text('QL-03 / STUDY', 820, 1350, 18, 'body', QPAPER, role='metadata', maxw=196, align='right')
    p.save('Taste in silence.')


def quiet04():
    p = Print('quiet-04', QINK)
    p.photo(0, 0, W, H, .5, .32)
    p.scrim(0, 0, W, 200, QINK, max_alpha=185, direction='top')
    p.scrim(0, 680, W, 760, QINK, max_alpha=245, direction='bottom')
    p.text('REKA // OBJECTS', 64, 56, 19, 'body', QPAPER, role='brand', maxw=340, tracking=0.14)
    p.text('CHRONO', 740, 56, 19, 'body', QBRONZE, role='metadata', maxw=276, align='right', tracking=0.14)
    p.line([(64, 836), (1016, 836)], QBRONZE, 1.5)
    p.text('MEASURED', 64, 874, 122, 'cormorant', QPAPER, maxw=952)
    p.text('TIME.', 64, 1004, 136, 'cormorant', QBRONZE, maxw=952)
    p.text('Brushed titanium on basalt.', 64, 1172, 48, 'serif', QPAPER, role='support', maxw=680)
    p.line([(64, 1318), (1016, 1318)], QBRONZE, 1.2)
    p.text('RESTRAINED FORM / NO. 04', 64, 1350, 18, 'body', QPAPER, role='metadata', maxw=540, tracking=0.08)
    p.text('QL-04 / STUDY', 820, 1350, 18, 'body', QPAPER, role='metadata', maxw=196, align='right')
    p.save('Measured time.')


def quiet05():
    p = Print('quiet-05', QPAPER)
    p.grain(4)
    p.text('REKA // BOTANIC', 64, 56, 19, 'body', QINK, role='brand', maxw=320, tracking=0.12)
    p.text('05 / ESSENCE', 720, 56, 19, 'body', QTAUPE, role='metadata', maxw=296, align='right', tracking=0.12)
    p.line([(64, 104), (1016, 104)], QBRONZE, 1.5)
    p.line([(292, 104), (292, 920)], QBRONZE, 1.5)
    p.text('AMBER', 64, 146, 18, 'body', QINK, role='metadata', maxw=196, tracking=0.10)
    p.text('GLASS', 64, 182, 18, 'body', QTAUPE, role='metadata', maxw=196, tracking=0.10)
    p.text('TRAVERTINE', 64, 218, 18, 'body', QTAUPE, role='metadata', maxw=196, tracking=0.10)
    p.text('QUIET', 64, 720, 18, 'body', QINK, role='metadata', maxw=196, tracking=0.12)
    p.text('BOTANICAL', 64, 756, 18, 'body', QTAUPE, role='metadata', maxw=196, tracking=0.12)
    p.photo(328, 138, 688, 760, .5, .5)
    p.line([(64, 920), (1016, 920)], QBRONZE, 1.5)
    p.text('PURE ESSENCE.', 64, 962, 118, 'cormorant', QINK, maxw=952)
    p.text('Warm light on unlabelled glass.', 64, 1122, 48, 'serif', QTAUPE, role='support', maxw=780)
    p.line([(64, 1318), (1016, 1318)], QINK, 1)
    p.text('LIMESTONE MONOGRAPH', 64, 1350, 18, 'body', QINK, role='metadata', maxw=520, tracking=0.08)
    p.text('QL-05 / STUDY', 820, 1350, 18, 'body', QINK, role='metadata', maxw=196, align='right')
    p.save('Pure essence.')


# --- New Family J: ORGANIC / FORM (organic-01..05) ---

def organic01():
    p = Print('organic-01', OPAPER)
    p.grain(6)
    p.text('reka // living craft', 64, 54, 21, 'body', OINK, role='brand', maxw=360)
    p.text('01 / CLAY', 740, 54, 21, 'body', OOLIVE, role='metadata', maxw=276, align='right')
    p.text('Living Clay', 64, 118, 132, 'fraunces', OINK, maxw=952)
    p.text('& Form.', 64, 260, 132, 'fraunces', OOLIVE, maxw=952)
    p.photo(64, 446, 952, 740, .5, .56, radius=74)
    p.text('Shaped by hand.', 64, 1226, 52, 'serif', OINK, role='support', maxw=520)
    p.curve((740, 1272), [((820, 1222), (915, 1222), (1004, 1272))], OOLIVE, 6)
    p.line([(64, 1322), (1016, 1322)], OOLIVE, 2)
    p.text('SPECKLED STONEWARE & OAT LINEN', 64, 1352, 18, 'body', OINK, role='metadata', maxw=600)
    p.text('OF-01 / STUDY', 820, 1352, 18, 'body', OOLIVE, role='metadata', maxw=196, align='right')
    p.save('Living clay & form.')


def organic02():
    p = Print('organic-02', OINK)
    p.photo(0, 0, W, H, .55, .48)
    p.scrim(0, 0, W, 200, OINK, max_alpha=185, direction='top')
    p.scrim(0, 620, W, 820, OINK, max_alpha=242, direction='bottom')
    p.text('reka // tea studio', 64, 54, 21, 'body', OPAPER, role='brand', maxw=360)
    p.text('02 / MATCHA', 740, 54, 21, 'body', OSAGE, role='metadata', maxw=276, align='right')
    p.text('Slow', 64, 830, 152, 'fraunces', OPAPER, maxw=952)
    p.text('Ritual.', 64, 976, 152, 'fraunces', OSAGE, maxw=952)
    p.rect(64, 1170, 396, 56, OOLIVE, radius=28)
    p.text('STONEWARE & BAMBOO', 96, 1188, 20, 'body', OPAPER, role='support', maxw=332)
    p.line([(64, 1318), (1016, 1318)], OSAGE, 1.5)
    p.text('HANDMADE CHAWAN & WHISK', 64, 1348, 18, 'body', OPAPER, role='metadata', maxw=560)
    p.text('OF-02 / STUDY', 820, 1348, 18, 'body', OSAGE, role='metadata', maxw=196, align='right')
    p.save('Slow ritual.')


def organic03():
    p = Print('organic-03', OOLIVE)
    p.grain(6)
    p.text('reka // harvest', 64, 54, 21, 'body', OPAPER, role='brand', maxw=360)
    p.text('03 / OLIVE', 740, 54, 21, 'body', OPAPER, role='metadata', maxw=276, align='right')
    p.photo(84, 132, 912, 740, .5, .52, radius=180, border=OPAPER)
    p.text('Pressed', 64, 914, 132, 'fraunces', OPAPER, maxw=952)
    p.text('from Earth.', 64, 1046, 132, 'fraunces', OPAPER, maxw=952)
    p.rect(64, 1216, 360, 56, OINK, radius=28)
    p.text('SUN-WARMED SANDSTONE', 94, 1234, 19, 'body', OPAPER, role='support', maxw=300)
    p.text('OF-03 / STUDY', 820, 1352, 18, 'body', OPAPER, role='metadata', maxw=196, align='right')
    p.text('COLD-PRESSED BOTANICALS', 64, 1352, 18, 'body', OPAPER, role='metadata', maxw=520)
    p.save('Pressed from earth.')


def organic04():
    p = Print('organic-04', OPAPER)
    p.grain(6)
    p.text('reka // pantry', 64, 54, 21, 'body', OINK, role='brand', maxw=360)
    p.text('04 / GRAIN', 740, 54, 21, 'body', OOLIVE, role='metadata', maxw=276, align='right')
    p.photo(360, 136, 656, 860, .48, .55, radius=64)
    p.rect(64, 136, 260, 860, OINK, radius=48)
    p.text('Wild', 92, 224, 92, 'fraunces', OPAPER, maxw=204)
    p.text('Grain', 92, 324, 92, 'fraunces', OSAGE, maxw=204)
    p.text('& Gold.', 92, 424, 82, 'fraunces', OPAPER, maxw=204)
    p.text('Dappled', 92, 850, 38, 'serif', OPAPER, role='support', maxw=204)
    p.text('oak light.', 92, 896, 38, 'serif', OSAGE, role='support', maxw=204)
    p.text('Fermented loaf & raw honey.', 64, 1068, 102, 'fraunces', OINK, maxw=952)
    p.line([(64, 1320), (1016, 1320)], OOLIVE, 2)
    p.text('RUSTIC OAK & LEAF SHADOW', 64, 1350, 18, 'body', OINK, role='metadata', maxw=520)
    p.text('OF-04 / STUDY', 820, 1350, 18, 'body', OOLIVE, role='metadata', maxw=196, align='right')
    p.save('Wild grain & gold.')


def organic05():
    p = Print('organic-05', OPAPER)
    p.photo(0, 0, W, 940, .5, .5)
    p.scrim(0, 0, W, 200, OINK, max_alpha=155, direction='top')
    p.text('reka // textiles', 64, 54, 21, 'body', OPAPER, role='brand', maxw=360)
    p.text('05 / FIBER', 740, 54, 21, 'body', OPAPER, role='metadata', maxw=276, align='right')
    p.rect(36, 840, W - 72, 560, OINK, radius=54)
    p.text('Woven', 78, 892, 136, 'fraunces', OPAPER, maxw=920)
    p.text('Stillness.', 78, 1032, 136, 'fraunces', OSAGE, maxw=920)
    p.curve((720, 1060), [((810, 995), (900, 995), (984, 1060))], OCLAY, 7)
    p.text('Undyed hemp & woven raffia.', 78, 1214, 48, 'serif', OPAPER, role='support', maxw=760)
    p.line([(78, 1308), (W - 78, 1308)], OOLIVE, 1.5)
    p.text('SLOW CRAFT ARCHIVE', 78, 1334, 18, 'body', OPAPER, role='metadata', maxw=460)
    p.text('OF-05 / STUDY', 780, 1334, 18, 'body', OSAGE, role='metadata', maxw=222, align='right')
    p.save('Woven stillness.')


# --- New Family K: Y2K / DIGITAL POP (y2k-01..05) ---

def _y2k_star(p, cx, cy, r, color):
    # Four-point Y2K chrome starburst built with polygon-like triangles/lines
    for dx, dy in ((0, -r), (r, 0), (0, r), (-r, 0)):
        p.line([(cx, cy), (cx + dx, cy + dy)], color, 4)
    r2 = round(r * 0.42)
    for dx, dy in ((r2, -r2), (r2, r2), (-r2, r2), (-r2, -r2)):
        p.line([(cx, cy), (cx + dx, cy + dy)], color, 3)


def y2k01():
    p = Print('y2k-01', YINK)
    p.photo(0, 0, W, H, .5, .52)
    p.scrim(0, 0, W, 560, YINK, max_alpha=225, direction='top')
    p.scrim(0, 980, W, 460, YINK, max_alpha=240, direction='bottom')
    p.rect(44, 44, W - 88, 3, YCYAN)
    p.text('REKA.OS // 01', 64, 70, 20, 'mono', YCYAN, role='brand', maxw=380)
    p.text('NODE: 2000+', 680, 70, 20, 'mono', YPAPER, role='metadata', maxw=336, align='right')
    p.text('CYBER', 64, 142, 168, 'chakra', YPAPER, maxw=952)
    p.text('POP // 01', 64, 312, 152, 'chakra', YCYAN, maxw=952)
    _y2k_star(p, 964, 212, 34, YCYAN)
    p.rect(64, 1184, 540, 62, YCYAN, radius=14)
    p.text('CHROME SIGNAL ONLINE', 92, 1200, 24, 'mono', YINK, role='support', maxw=484)
    p.line([(64, 1304), (1016, 1304)], YCYAN, 2)
    p.text('FROSTED COBALT & CHROME BUDS', 64, 1340, 19, 'mono', YPAPER, role='metadata', maxw=600)
    p.text('YK-01 / STUDY', 810, 1340, 18, 'mono', YCYAN, role='metadata', maxw=206, align='right')
    p.save('Cyber pop 01.')


def y2k02():
    p = Print('y2k-02', YINK)
    p.rect(48, 44, W - 96, 56, YINK, stroke=YCYAN, width=2)
    p.text('REKA // CHROME.EXE', 72, 60, 20, 'mono', YCYAN, role='brand', maxw=440)
    p.text('[ 02 / RUN ]', 740, 60, 20, 'mono', YPAPER, role='metadata', maxw=252, align='right')
    p.text('HYPER', 64, 136, 168, 'chakra', YPAPER, maxw=952)
    p.text('MOTION.', 64, 304, 168, 'chakra', YCYAN, maxw=952)
    _y2k_star(p, 960, 204, 36, YPINK)
    p.photo(64, 502, 952, 740, .5, .52, border=YCYAN)
    p.rect(64, 1266, 480, 52, YCYAN, radius=10)
    p.text('LIQUID SILVER SNEAKER STUDY', 86, 1280, 19, 'mono', YINK, role='support', maxw=436)
    p.text('YK-02 / STUDY', 810, 1280, 18, 'mono', YPAPER, role='metadata', maxw=206, align='right')
    p.save('Hyper motion.')


def y2k03():
    p = Print('y2k-03', YPAPER)
    p.rect(52, 52, W - 104, H - 104, YPAPER, stroke=YINK, width=4)
    p.rect(52, 52, W - 104, 68, YINK)
    p.text('REKA_POP.SYS', 80, 74, 20, 'mono', YCYAN, role='brand', maxw=400)
    p.circle(920, 86, 10, fill=YCYAN)
    p.circle(956, 86, 10, fill=YPINK)
    p.circle(992, 86, 10, fill=YPAPER)
    p.text('MIRROR', 82, 152, 148, 'chakra', YINK, maxw=916)
    p.text('GLOSS.', 82, 298, 148, 'chakra', YINK, maxw=916)
    _y2k_star(p, 944, 224, 32, YPINK)
    p.photo(82, 474, 916, 680, .5, .55, border=YINK)
    p.rect(82, 1188, 916, 92, YINK)
    p.text('HOLOGRAPHIC FOIL & NEON VISOR', 108, 1222, 21, 'mono', YCYAN, role='support', maxw=640)
    p.text('YK-03 / STUDY', 780, 1222, 18, 'mono', YPAPER, role='metadata', maxw=192, align='right')
    p.save('Mirror gloss.')


def y2k04():
    p = Print('y2k-04', YPAPER)
    p.text('REKA // CRT-04', 64, 54, 20, 'mono', YINK, role='brand', maxw=380)
    p.text('60 HZ / ICE', 700, 54, 20, 'mono', YINK, role='metadata', maxw=316, align='right')
    p.photo(64, 110, 952, 740, .5, .48, border=YINK)
    p.rect(64, 882, 952, 496, YINK)
    p.rect(64, 882, 952, 8, YCYAN)
    p.text('FUTURE', 96, 928, 152, 'chakra', YPAPER, maxw=888)
    p.text('ONLINE.', 96, 1082, 152, 'chakra', YCYAN, maxw=888)
    _y2k_star(p, 938, 980, 32, YCYAN)
    p.line([(96, 1266), (984, 1266)], YCYAN, 2)
    p.text('TRANSLUCENT CRT & CYBER AUDIO', 96, 1304, 19, 'mono', YPAPER, role='metadata', maxw=600)
    p.text('YK-04 / STUDY', 780, 1304, 18, 'mono', YCYAN, role='metadata', maxw=204, align='right')
    p.save('Future online.')


def y2k05():
    p = Print('y2k-05', YINK)
    p.photo(0, 0, W, H, .5, .48)
    p.scrim(0, 0, W, 520, YINK, max_alpha=215, direction='top')
    p.scrim(0, 1100, W, 340, YINK, max_alpha=235, direction='bottom')
    p.text('REKA // VISOR', 64, 54, 20, 'mono', YCYAN, role='brand', maxw=380)
    p.text('CHROME // 05', 700, 54, 20, 'mono', YPAPER, role='metadata', maxw=316, align='right')
    p.text('CHROME', 64, 122, 162, 'chakra', YPAPER, maxw=952)
    p.text('VISION.', 64, 286, 162, 'chakra', YCYAN, maxw=952)
    _y2k_star(p, 962, 198, 34, YPINK)
    p.rect(64, 1218, 600, 62, YCYAN, radius=10)
    p.text('NEXT GEN ARCHIVE // POP', 92, 1236, 22, 'mono', YINK, role='support', maxw=544)
    p.text('YK-05 / STUDY', 810, 1346, 18, 'mono', YPAPER, role='metadata', maxw=206, align='right')
    p.text('METALLIC PUFFER & REFLECTIVE SHIELD', 64, 1346, 18, 'mono', YCYAN, role='metadata', maxw=660)
    p.save('Chrome vision.')


# --- New Family L: BAUHAUS / MOD (bauhaus-01..05) ---

def _bauhaus_circle(p, cx, cy, r, color):
    p.draw.ellipse((round((cx - r) * S), round((cy - r) * S), round((cx + r) * S), round((cy + r) * S)), fill=color)
    p.svg.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}"/>')


def bauhaus01():
    p = Print('bauhaus-01', BPAPER)
    p.rect(0, 0, W, 520, BOCHRE)
    p.text('REKA // MOD 12', 64, 52, 20, 'body', BINK, role='brand', maxw=380, tracking=0.08)
    p.text('BAUHAUS ARCHIVE', 680, 52, 20, 'body', BINK, role='metadata', maxw=336, align='right', tracking=0.06)
    p.line([(64, 96), (1016, 96)], BINK, 3)
    p.text('FORM', 64, 128, 138, 'bricolage', BINK, maxw=740, tracking=-0.03)
    p.text('PLAYS BOLD.', 64, 266, 132, 'bricolage', BINK, maxw=952, tracking=-0.03)
    p.text('Geometry in warm daylight.', 64, 424, 44, 'serif', BINK, role='support', maxw=740)
    _bauhaus_circle(p, 948, 200, 48, BINK)
    _bauhaus_circle(p, 948, 200, 18, BOCHRE)
    p.photo(64, 554, W - 128, 720, .5, .52)
    p.line([(64, 1316), (1016, 1316)], BINK, 3)
    p.text('BM-01 / TUBULAR STEEL', 64, 1344, 18, 'body', BINK, role='metadata', maxw=460, tracking=0.08)
    p.text('STYLE STUDY · UNAPPROVED', 600, 1344, 18, 'body', BINK, role='metadata', maxw=416, align='right', tracking=0.08)
    p.save('Form plays bold.')


def bauhaus02():
    p = Print('bauhaus-02', BINK)
    p.text('REKA // STUDY 12', 64, 52, 20, 'body', BPAPER, role='brand', maxw=380, tracking=0.08)
    p.text('VOLUME / COLOR', 700, 52, 20, 'body', BOCHRE, role='metadata', maxw=316, align='right', tracking=0.08)
    p.rect(64, 108, W - 128, 760, BPAPER)
    p.photo(84, 128, W - 168, 720, .5, .5)
    p.text('PRIMARY', 64, 912, 138, 'bricolage', BOCHRE, maxw=952, tracking=-0.03)
    p.text('SHAPES.', 64, 1044, 138, 'bricolage', BPAPER, maxw=740, tracking=-0.03)
    _bauhaus_circle(p, 938, 1115, 52, BVERM)
    p.text('Sphere, cylinder, cube on travertine.', 64, 1215, 42, 'serif', BPAPER, role='support', maxw=860)
    p.line([(64, 1316), (1016, 1316)], BOCHRE, 2)
    p.text('BM-02 / OBJECT STUDY', 64, 1344, 18, 'body', BPAPER, role='metadata', maxw=440, tracking=0.08)
    p.text('MATTE PIGMENT & LIGHT', 580, 1344, 18, 'body', BOCHRE, role='metadata', maxw=436, align='right', tracking=0.08)
    p.save('Primary shapes.')


def bauhaus03():
    p = Print('bauhaus-03', BPAPER)
    p.rect(0, 0, 490, H, BOCHRE)
    p.photo(490, 0, W - 490, H, .46, .5)
    p.rect(490, 0, 4, H, BINK)
    p.text('REKA // MOD', 48, 56, 20, 'body', BINK, role='brand', maxw=390, tracking=0.08)
    _bauhaus_circle(p, 118, 224, 54, BINK)
    _bauhaus_circle(p, 152, 224, 22, BPAPER)
    p.text('SOLAR', 48, 360, 108, 'bricolage', BINK, maxw=410, tracking=-0.03)
    p.text('CURVE.', 48, 474, 108, 'bricolage', BINK, maxw=410, tracking=-0.03)
    p.text('Ascent in warm', 48, 634, 42, 'serif', BINK, role='support', maxw=390)
    p.text('ochre concrete.', 48, 682, 42, 'serif', BINK, role='support', maxw=390)
    p.rect(48, 1080, 390, 62, BINK)
    p.text('SPIRAL STAIR STUDY', 72, 1098, 22, 'body', BOCHRE, role='support', maxw=342, tracking=0.06)
    p.line([(48, 1316), (442, 1316)], BINK, 2.5)
    p.text('BM-03 / ARCHITECTURE', 48, 1344, 18, 'body', BINK, role='metadata', maxw=394, tracking=0.06)
    p.save('Solar curve.')


def bauhaus04():
    p = Print('bauhaus-04', BPAPER)
    _bauhaus_circle(p, 916, 178, 92, BOCHRE)
    _bauhaus_circle(p, 916, 178, 26, BINK)
    p.text('REKA // AUDIO', 64, 54, 20, 'body', BINK, role='brand', maxw=420, tracking=0.08)
    p.text('33 RPM / EDITION', 64, 86, 18, 'body', BINK, role='metadata', maxw=420, tracking=0.08)
    p.photo(64, 184, W - 128, 720, .5, .52, radius=32)
    p.line([(64, 944), (1016, 944)], BINK, 3)
    p.text('ANALOG', 64, 976, 140, 'bricolage', BINK, maxw=952, tracking=-0.03)
    p.text('RHYTHM.', 64, 1112, 140, 'bricolage', BINK, maxw=760, tracking=-0.03)
    p.rect(748, 1148, 268, 68, BOCHRE)
    p.text('YELLOW VINYL', 776, 1168, 24, 'body', BINK, role='support', maxw=212, tracking=0.06)
    p.text('Brushed aluminum & walnut hi-fi.', 64, 1256, 40, 'serif', BINK, role='support', maxw=720)
    p.line([(64, 1318), (1016, 1318)], BINK, 2)
    p.text('BM-04 / INDUSTRIAL DESIGN', 64, 1344, 18, 'body', BINK, role='metadata', maxw=520, tracking=0.08)
    p.text('STYLE STUDY', 800, 1344, 18, 'body', BINK, role='metadata', maxw=216, align='right', tracking=0.08)
    p.save('Analog rhythm.')


def bauhaus05():
    p = Print('bauhaus-05', BOCHRE)
    p.rect(48, 48, W - 96, 770, BINK)
    p.photo(64, 64, W - 128, 738, .5, .52)
    p.text('REKA // PORTAL', 64, 846, 20, 'body', BINK, role='brand', maxw=400, tracking=0.08)
    p.text('BM-05 / 2026', 760, 846, 20, 'body', BINK, role='metadata', maxw=256, align='right', tracking=0.08)
    p.line([(64, 886), (1016, 886)], BINK, 3)
    p.text('OPEN', 64, 916, 152, 'bricolage', BINK, maxw=680, tracking=-0.03)
    p.text('SPACE.', 64, 1066, 152, 'bricolage', BINK, maxw=680, tracking=-0.03)
    _bauhaus_circle(p, 910, 1030, 84, BINK)
    _bauhaus_circle(p, 910, 1030, 32, BPAPER)
    p.rect(64, 1234, 410, 56, BPAPER)
    p.text('MODERNIST COURTYARD', 88, 1249, 22, 'body', BINK, role='support', maxw=362, tracking=0.06)
    p.text('GEOMETRY IN STILLNESS', 640, 1344, 18, 'body', BINK, role='metadata', maxw=376, align='right', tracking=0.08)
    p.save('Open space.')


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

    ('emerald-01', 'emerald', 'UE—01', 'Karakter.', 'Outline slab / emerald brush script',
     'Foto street fashion beraksen emerald; headline slab-serif hollow di kaki bingkai dipadukan script kuas hijau di atasnya.',
     'Poster gelap berfoto perempuan dewasa fiktif bertopi rajut dan syal emerald, tulisan outline KARAKTER dan script hijau.', None, None, None),
    ('emerald-02', 'emerald', 'UE—02', 'Berani tampil.', 'Low-angle coat / stacked outline',
     'Sudut pandang rendah memberi ruang bayangan di kiri bawah untuk dua baris slab outline dan catatan script emerald.',
     'Poster street fashion berjaket puffer emerald dan tas hijau, tulisan outline BERANI TAMPIL dan script emerald di bawah.', None, None, None),
    ('emerald-03', 'emerald', 'UE—03', 'Gaya tanpa batas.', 'Cap portrait / layered script overlap',
     'Potret topi hijau bernuansa olive gelap; tiga baris headline outline bertumpuk dengan script hijau yang menempel di sudut akhir.',
     'Potret gelap perempuan dewasa fiktif bertopi hijau, tulisan outline tiga baris GAYA TANPA BATAS dan script hijau Hadir.', None, None, None),
    ('emerald-04', 'emerald', 'UE—04', 'Detail tegas.', 'Still life / top outline & bottom rule',
     'Kacamata emerald pada handle pintu mobil mengambil pusat bingkai; headline outline di atas dan dua baris pernyataan di bawah.',
     'Still life kacamata hijau di pintu mobil hitam, tulisan outline DETAIL TEGAS di atas dan subjudul hijau-putih di bawah.', None, None, None),
    ('emerald-05', 'emerald', 'UE—05', 'Arah baru kota.', 'Interior detail / shadow-zone stack',
     'Detail manset rajut dan kuku emerald di kemudi; tipografi outline mengisi area gelap di kiri tanpa menutup subjek.',
     'Detail tangan berkuku dan sweater emerald memegang setir gelap, tulisan outline ARAH BARU KOTA dan script hijau Kendali.', None, None, None),

    ('kinetic-01', 'kinetic', 'KR—01', 'Easy Run', 'Motion blur / marker baseline',
     'Foto lari motion-blur hangat; poin catatan mikro di kiri atas, lalu headline marker ekspresif di kaki halaman.',
     'Foto motion-blur pelari jalanan dengan catatan sudut kiri atas dan tulisan brush putih Easy Run di bawah.', None, None, None),
    ('kinetic-02', 'kinetic', 'KR—02', 'Weekend Running Club', 'Charcoal grain / tilted pill tags',
     'Latar charcoal bertekstur grain dengan topi putih kontras, tumpukan brush besar, tag sand/abu, dan strip jadwal miring.',
     'Poster charcoal WEEKEND RUNNING CLUB dengan foto topi putih, label Your Pace kuning pasir, dan strip jadwal putih.', None, None, None),
    ('kinetic-03', 'kinetic', 'KR—03', 'Social Run Coffee & Party', 'Group blur / solid-outline brush duo',
     'Foto pelari jembatan bernuansa dingin; headline brush solid bertumpuk dengan kata ber-outline di tengah bingkai.',
     'Foto motion-blur tiga pelari dengan tulisan brush SOCIAL RUN dan huruf outline COFFEE & PARTY di tengah.', None, None, None),
    ('kinetic-04', 'kinetic', 'KR—04', 'Trail Run 5KM', 'Forest trail / top marker & echo',
     'Pelari jalur hutan pinus berkabut; judul marker di kanopi atas ditemani gema outline 5KM dan jadwal rapat di kiri bawah.',
     'Foto pelari di hutan pinus berkabut dengan judul Trail Run, outline 5KM, dan informasi jadwal di kiri bawah.', None, None, None),
    ('kinetic-05', 'kinetic', 'KR—05', 'Run the Distance', 'Terracotta track / angled brush',
     'Lintasan lari terakota bergaris putih; aturan jadwal di tajuk atas dan headline brush miring mengikuti diagonal jalur.',
     'Foto lintasan lari merah terakota dengan dua pelari, garis jadwal putih di atas, dan tulisan miring Run the Distance.', None, None, None),

    ('studio-01', 'studio', 'SA—01', 'Generate AI Product Shoots', 'Studio portrait / hybrid sans-serif',
     'Potret studio rendah dengan objek keramik blush; tipografi grotesque rapat berpadu italic serif dan tombol pil krem.',
     'Potret studio perempuan dewasa fiktif memegang objek keramik blush, teks putih Generate AI Product Shoots dan tombol pil krem.', None, None, None),
    ('studio-02', 'studio', 'SA—02', 'Create Ads for Brands', 'Close-up beauty / bottom type stack',
     'Close-up wajah bercahaya alami tanpa gangguan di atas; tiga baris raksasa sans rapat dan italic serif memenuhi bagian bawah.',
     'Close-up potret wajah diterangi matahari dengan tulisan putih besar Create Ads for Brands di bagian bawah.', None, None, None),
    ('studio-03', 'studio', 'SA—03', 'Craft Identity for Agencies', 'Cobalt sky / asymmetric right-led type',
     'Sudut rendah langit kobalt dan botol terakota; headline putih kontras bersanding dengan serif italic dan pil aksi di kaki.',
     'Potret sudut rendah di bawah langit biru memegang botol terakota dengan tulisan putih Identity for Agencies dan pil krem.', None, None, None),
    ('studio-04', 'studio', 'SA—04', 'Brand System Hacks for Creators', 'Terracotta studio / left-stacked mix',
     'Latar terakota hangat dan objek kompak espresso; empat baris tipografi sans-serif campuran menggantung di kiri-tengah.',
     'Potret studio berlatar terakota memegang kompak espresso, teks putih Brand System Hacks for Creators.', None, None, None),
    ('studio-05', 'studio', 'SA—05', 'Visual to launch a product', 'Worm-eye cobalt / top-bottom split',
     'Perspektif ekstrem tapak sepatu di langit kobalt; dua kata raksasa mengapit subjek dari sisi atas dan bawah bingkai.',
     'Foto sudut bawah sol sepatu di atas langit biru dengan tulisan putih besar Visual di atas dan product di bawah.', None, None, None),

    ('swiss-01', 'swiss', 'SS—01', 'Form follows order.', 'Swiss grid / architectural module',
     'Kertas alabaster dan garis modul tegas; tajuk biru kobalt, indeks monospasi di kolom kiri, dan foto tangga brutalist.',
     'Poster grid Swiss putih abu-abu dengan judul biru FORM FOLLOWS ORDER., indeks monospasi, lencana 01 dan foto tangga beton.', None, None, None),
    ('swiss-02', 'swiss', 'SS—02', 'Precision craft.', 'Cobalt field / optical catalog frame',
     'Bidang biru kobalt penuh mengapit jendela objek optik aluminium dan prisma biru dengan tipografi geometris dan spek mono.',
     'Poster biru kobalt bertuliskan PRECISION CRAFT. mengapit foto lensa aluminium dan prisma biru di tengah.', None, None, None),
    ('swiss-03', 'swiss', 'SS—03', 'Structure as voice.', '50-50 diptych / vertical facade',
     'Pembagian vertikal 50:50 hitam karbon melawan kisi fasad kaca; tipografi bertingkat di kiri dengan koordinat monospasi.',
     'Poster diptych vertikal: panel kiri hitam bertuliskan STRUCTURE AS VOICE. dan sisi kanan foto kisi fasad modernis.', None, None, None),
    ('swiss-04', 'swiss', 'SS—04', 'Designed to last.', 'Alabaster frame / circular index 04',
     'Jendela foto studio headphone hitam di dalam garis halus, lencana bulat kobalt di sudut kanan atas, dan tipografi kokoh di bawah.',
     'Poster alabaster dengan foto headphone hitam di atas, lencana kobalt 04, dan tulisan besar DESIGNED TO LAST. di bawah.', None, None, None),
    ('swiss-05', 'swiss', 'SS—05', 'Clarity in motion.', 'Oculus triad / carbon-cobalt bands',
     'Atrium beton spiral diapit pita atas hitam karbon dan pita bawah biru kobalt, menghubungkan arsitektur dengan katalog mono.',
     'Poster atrium beton melingkar dengan pita hitam CLARITY di atas dan pita biru kobalt IN MOTION. di bawah.', None, None, None),

    ('atelier-01', 'atelier', 'AP—01', 'Pure form ritual.', 'Didone botanical / gold hairline',
     'Foto serum botani amber di atas batu travertine berlatar beludru burgundy gelap; bingkai garis emas tipis dan serif Didone ivory–emas.',
     'Poster burgundy plum dengan bingkai garis emas, botol serum amber di atas batu travertine, dan tulisan Didone PURE FORM. RITUAL.', None, None, None),
    ('atelier-02', 'atelier', 'AP—02', 'Quiet radiance.', 'Plum field / framed flacon',
     'Bidang burgundy plum tenang membingkai flakon kristal dan kuningan di tengah, diapit judul Didone di atas dan italic serif emas di bawah.',
     'Poster burgundy plum membingkai botol parfum kristal di atas sutra gelap dengan judul QUIET dan radiance. berwarna emas.', None, None, None),
    ('atelier-03', 'atelier', 'AP—03', 'Taste without haste.', 'Alabaster header / culinary crop',
     'Separuh atas alabaster ivory menampilkan tiga baris Didone plum kontras tinggi di atas garis emas tebal dan foto tart keramik artisan.',
     'Poster terbagi alabaster di atas dengan tulisan TASTE WITHOUT HASTE. dan foto tart beri di piring keramik dengan sendok garpu emas di bawah.', None, None, None),
    ('atelier-04', 'atelier', 'AP—04', 'Quiet gold.', 'Asymmetric rail / floral gold',
     'Kolom kiri burgundy plum dipisahkan garis vertikal emas dari foto bunga calla lily dan piringan emas, memadukan Didone dan italic.',
     'Poster dua kolom: sisi kiri burgundy plum bertuliskan QUIET GOLD. crafted in stillness. dan sisi kanan foto bunga calla lily, pita sutra, dan cincin emas.', None, None, None),
    ('atelier-05', 'atelier', 'AP—05', 'Space to breathe.', 'Travertine vault / ivory editorial band',
     'Foto lengkungan batu travertine bermandikan cahaya sore menopang kartu editorial ivory bergaris ganda dengan tipografi Didone plum.',
     'Poster arsitektur lengkungan batu travertine hangat dengan panel editorial ivory bertuliskan SPACE TO BREATHE. di bagian bawah.', None, None, None),

    ('riso-01', 'riso', 'RL—01', 'Loud signal.', 'Lilac zine / coral overprint disc',
     'Kertas lilac bertekstur grain dengan lingkaran halftone coral, display Syne lebar ink-violet, dan bingkai offset foto synthesizer analog.',
     'Poster kertas lilac dengan lingkaran coral overprint, tulisan Syne LOUD SIGNAL. dan foto synthesizer analog serta piringan hitam.', None, None, None),
    ('riso-02', 'riso', 'RL—02', 'Fresh edition.', 'Ink-violet ground / bakery offset',
     'Latar ink-violet gelap membingkai flat-lay kopi dan croissant berbayangan coral di atas judul Syne dua warna lilac dan coral.',
     'Poster ink-violet gelap dengan foto croissant dan dua cangkir espresso di atas latar lilac serta tulisan FRESH EDITION.', None, None, None),
    ('riso-03', 'riso', 'RL—03', 'Tactile freq.', 'Sunburst disc / acrylic audio frame',
     'Lingkaran coral lembut mengintip di balik tipografi Syne ink-violet, diikuti bingkai offset foto prisma akrilik dan headphone krom.',
     'Poster lilac dengan lingkaran coral di kiri atas, tulisan TACTILE FREQ. dan foto headphone krom bersama prisma akrilik coral.', None, None, None),
    ('riso-04', 'riso', 'RL—04', 'Ink on paper.', 'Coral cover / uncoated paper stack',
     'Sampul coral cerah dengan kontras Syne ink-violet–lilac, menyorot tumpukan kertas riso taktil dan vas keramik lavender.',
     'Poster coral cerah bertuliskan INK ON PAPER. dengan foto tumpukan kertas bertekstur lilac-coral dan vas keramik lavender.', None, None, None),
    ('riso-05', 'riso', 'RL—05', 'Open studio.', 'Registration crosshair / night session',
     'Tanda registrasi cetak di sudut kiri atas, headline Syne bertumpuk di atas pita coral, dan foto mikrofon studio serta lampu kobalt-violet.',
     'Poster lilac dengan tanda crosshair registrasi, pita coral, tulisan OPEN STUDIO. dan foto mikrofon studio di samping lampu violet.', None, None, None),

    ('quiet-01', 'quiet', 'QL—01', 'Quiet form.', 'Limestone gallery / corner brackets',
     'Bingkai batu limestone hangat dengan siku perunggu tipis, kursi boucle di samping plinth travertine, dan headline Cormorant Garamond.',
     'Poster limestone dengan foto kursi boucle krem dan travertine, siku hairline perunggu, serta tulisan Cormorant QUIET FORM.', None, None, None),
    ('quiet-02', 'quiet', 'QL—02', 'Less noise.', 'Architectural calm / cashmere drape',
     'Mantel cashmere camel dan tas kulit espresso di atas bangku batu limestone dengan tipografi Cormorant tenang di ruang atas.',
     'Poster quiet luxury berfoto mantel cashmere camel dan tas espresso dengan tulisan LESS NOISE. MORE PRESENCE. di atas.', None, None, None),
    ('quiet-03', 'quiet', 'QL—03', 'Taste in silence.', 'Espresso header / stoneware table',
     'Kepala halaman espresso gelap memadukan Cormorant ivory dan perunggu di atas foto teko keramik matte dan linen Belgia.',
     'Poster espresso gelap bertuliskan TASTE IN SILENCE. membingkai foto carafe keramik gelap dan linen di meja kayu.', None, None, None),
    ('quiet-04', 'quiet', 'QL—04', 'Measured time.', 'Horology study / basalt chiaroscuro',
     'Jam tangan titanium minimalis di atas batu basalt gelap dengan aturan garis perunggu dan tipografi Cormorant di bagian bawah.',
     'Poster gelap berfoto jam tangan titanium minimalis di batu basalt dengan tulisan MEASURED TIME. warna ivory dan perunggu.', None, None, None),
    ('quiet-05', 'quiet', 'QL—05', 'Pure essence.', 'Vertical index rail / botanical glass',
     'Kolom indeks vertikal di kiri dipisahkan garis perunggu tipis dari foto botol serum amber dan bayangan daun di dinding limestone.',
     'Poster arsitektur limestone dengan kolom metadata kiri, foto botol serum amber, dan judul Cormorant PURE ESSENCE.', None, None, None),

    ('organic-01', 'organic', 'OF—01', 'Living clay & form.', 'Oat linen / rounded clay aperture',
     'Kertas linen gandum dengan tipografi Fraunces organik di atas jendela foto sudut melengkung vas tanah liat dan ranting zaitun.',
     'Poster linen gandum bertuliskan Living Clay & Form. dengan jendela foto melengkung vas tanah liat dan bayangan daun.', None, None, None),
    ('organic-02', 'organic', 'OF—02', 'Slow ritual.', 'Deep moss ground / matcha still life',
     'Latar hijau lumut dalam menyelimuti mangkuk keramik matcha dan pengocok bambu dengan headline Fraunces linen–sage serta pil zaitun.',
     'Poster gelap berfoto mangkuk matcha keramik dan pengocok bambu di kayu gelap dengan tulisan Fraunces Slow Ritual.', None, None, None),
    ('organic-03', 'organic', 'OF—03', 'Pressed from earth.', 'Olive field / arched sandstone crop',
     'Bidang hijau zaitun penuh mengapit jendela foto melengkung botol minyak zaitun di batu pasir hangat dan tipografi Fraunces linen.',
     'Poster hijau zaitun dengan foto melengkung botol kaca hijau zaitun di batu pasir dan judul Pressed from Earth.', None, None, None),
    ('organic-04', 'organic', 'OF—04', 'Wild grain & gold.', 'Split moss rail / dappled bakery',
     'Kolom kiri hijau lumut gelap bersanding dengan foto roti sourdough dan madu berbingkai lembut di bawah cahaya daun sore.',
     'Poster dua kolom linen gandum dan panel lumut bertuliskan Wild Grain & Gold. di samping foto roti sourdough dan madu.', None, None, None),
    ('organic-05', 'organic', 'OF—05', 'Woven stillness.', 'Curved moss card / raw fiber study',
     'Foto keranjang rafia anyaman dan kain linen mentah di bagian atas disambut kartu lumut membulat dengan lengkung tanah liat hangat.',
     'Poster berfoto keranjang rafia dan tekstil linen dengan panel bawah hijau lumut bertuliskan Woven Stillness.', None, None, None),

    ('y2k-01', 'y2k', 'YK—01', 'Cyber pop 01.', 'Indigo bezel / frosted flip gadget',
     'Layar indigo gelap membingkai ponsel lipat biru transparan dan earbud krom dengan headline Chakra Petch cyan serta starburst empat titik.',
     'Poster indigo Y2K berfoto ponsel lipat biru transparan dan earbud krom dengan tulisan CYBER POP // 01 warna cyan.', None, None, None),
    ('y2k-02', 'y2k', 'YK—02', 'Hyper motion.', 'OS bar / metallic silver sneaker',
     'Bilah atas ala sistem operasi tahun 2000-an, tipografi Chakra Petch bertumpuk putih-cyan, dan foto sneaker krom bercahaya studio.',
     'Poster indigo dengan bilah REKA // CHROME.EXE, tulisan HYPER MOTION., dan foto sneaker metalik perak-cyan.', None, None, None),
    ('y2k-03', 'y2k', 'YK—03', 'Mirror gloss.', 'Ice silver dialog / holographic foil',
     'Bingkai jendela dialog perak es dengan bilah judul indigo dan titik status warna pop di atas foto cermin holografik dan kacamata pink.',
     'Poster jendela dialog perak es bertuliskan MIRROR GLOSS. dengan foto cermin holografik dan kacamata neon pink di nampan krom.', None, None, None),
    ('y2k-04', 'y2k', 'YK—04', 'Future online.', 'Retro CRT deck / ice-indigo split',
     'Foto monitor CRT biru es dan headphone krom di bagian atas berpadu dek indigo di bawah dengan tipografi Chakra Petch menyala cyan.',
     'Poster terbagi perak es dan indigo berfoto monitor CRT biru es dan headphone perak dengan tulisan FUTURE ONLINE.', None, None, None),
    ('y2k-05', 'y2k', 'YK—05', 'Chrome vision.', 'Pop flash / metallic puffer visor',
     'Foto kilat studio rompi puffer perak dan kacamata visor krom di latar biru indigo, ditandai tipografi Chakra Petch serta pil status cyan.',
     'Poster indigo Y2K berfoto rompi perak metalik dan kacamata visor krom dengan tulisan besar CHROME VISION.', None, None, None),

    ('bauhaus-01', 'bauhaus', 'BM—01', 'Form plays bold.', 'Ochre header / tubular steel study',
     'Kepala halaman ochre Bauhaus dengan tipografi Bricolage Grotesque, lencana lingkaran ganda hitam, dan kursi besi tubular di atas batu kapur.',
     'Poster Bauhaus ochre keemasan dan kertas tulang bertuliskan FORM PLAYS BOLD. di atas foto kursi besi tubular hitam.', None, None, None),
    ('bauhaus-02', 'bauhaus', 'BM—02', 'Primary shapes.', 'Charcoal frame / geometric still life',
     'Bingkai hitam arang membingkai bola kobalt, silinder ochre, dan kubus terakota di batu travertine dengan tipografi ochre–tulang dan titik vermilion.',
     'Poster hitam arang membingkai studi geometri bola biru, silinder kuning, dan kubus terakota dengan tulisan PRIMARY SHAPES.', None, None, None),
    ('bauhaus-03', 'bauhaus', 'BM—03', 'Solar curve.', '50-50 ochre split / spiral concrete',
     'Pembagian vertikal kolom ochre di kiri melawan foto tangga spiral beton berlapis di kanan, disatukan lingkaran ganda hitam.',
     'Poster terbagi vertikal ochre dan foto tangga spiral beton dengan tulisan SOLAR CURVE.', None, None, None),
    ('bauhaus-04', 'bauhaus', 'BM—04', 'Analog rhythm.', 'Bone paper / yellow vinyl turntable',
     'Kertas tulang lapang membingkai pemutar piringan hitam kuning dan walnut dengan aksen cakram ochre serta tipografi Bricolage Grotesque.',
     'Poster kertas tulang dengan foto pemutar piringan hitam kuning dan tulisan ANALOG RHYTHM.', None, None, None),
    ('bauhaus-05', 'bauhaus', 'BM—05', 'Open space.', 'Ochre monolith / courtyard portal',
     'Portal arsitektur gelap membuka ke halaman dalam ochre bermandikan matahari di atas dek Bauhaus ochre dengan tipografi Bricolage Grotesque.',
     'Poster ochre Bauhaus berbingkai portal hitam ke halaman dalam keemasan dengan tulisan OPEN SPACE.', None, None, None),
]


def write_manifest():
    works = []
    for ident, family, code, title, layout, detail, alt, poster, photo, kind in WORKS:
        poster = poster or f'examples/landing-studies/posters/{ident}.jpg'
        photo = photo or f'examples/landing-studies/photos/{ident}.jpg'
        works.append({
            'id': ident,
            'family': family,
            'code': code,
            'title': title,
            'layout': layout,
            'detail': detail,
            'alt': alt,
            'poster': poster,
            'photo': photo,
            'kind': kind or 'LANDING_VISUAL_STUDY',
            'approved': False,
            'photo_origin': 'AI-generated; fictional adults where present',
            'canvas': [W, H],
            'poster_sha256': hashlib.sha256((ROOT / poster).read_bytes()).hexdigest(),
            'photo_sha256': hashlib.sha256((ROOT / photo).read_bytes()).hexdigest(),
        })
    result = {
        'schema': 'sbs-landing-archive/1',
        'version': '2.8.0',
        'scope': '60 unapproved landing studies across 12 visual families: two preserved runtime pilots plus fifty-eight explicitly requested photo-and-poster studies. Not an approved brand feed.',
        'approval': False,
        'writes_to_brand_vault': False,
        'count': 60,
        'families': {
            'bold': 5, 'warm': 5, 'emerald': 5, 'kinetic': 5, 'studio': 5,
            'swiss': 5, 'atelier': 5, 'riso': 5, 'quiet': 5, 'organic': 5, 'y2k': 5, 'bauhaus': 5,
        },
        'works': works,
    }
    (OUT / 'manifest.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')


def main():
    builders = [
        bold02, bold03, bold04, bold05,
        warm02, warm03, warm04, warm05,
        emerald01, emerald02, emerald03, emerald04, emerald05,
        kinetic01, kinetic02, kinetic03, kinetic04, kinetic05,
        studio01, studio02, studio03, studio04, studio05,
        swiss01, swiss02, swiss03, swiss04, swiss05,
        atelier01, atelier02, atelier03, atelier04, atelier05,
        riso01, riso02, riso03, riso04, riso05,
        quiet01, quiet02, quiet03, quiet04, quiet05,
        organic01, organic02, organic03, organic04, organic05,
        y2k01, y2k02, y2k03, y2k04, y2k05,
        bauhaus01, bauhaus02, bauhaus03, bauhaus04, bauhaus05,
    ]
    for fn in builders:
        fn()
    write_manifest()
    print('60-work manifest written. No runtime, calibration pilot, approval or brand-vault changes.')


if __name__ == '__main__':
    main()
