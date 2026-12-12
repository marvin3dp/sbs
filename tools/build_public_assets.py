#!/usr/bin/env python3
"""Reproduce SBS public media from bundled fonts and existing, fictional studies.

Maintainer-only: Pillow + fontTools + Brotli. No generation, download, vault,
client/reference upload, publishing, or runtime approval is performed here.
"""
from pathlib import Path
import hashlib
import html
import json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen

ROOT = Path(__file__).resolve().parents[1]
FONTS = ROOT / 'skills/social-brand-studio/assets/fonts'
ASSETS = ROOT / 'assets'
PAPER = '#F4F3EC'
INK = '#10110F'
LIME = '#D8FF3E'
RED = '#B92A1E'
ICC = Image.open(ROOT / 'examples/calibration/bold-neon/p01.jpg').info.get('icc_profile')


def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def outline(text, filename, x, top, height, color):
    f = TTFont(FONTS / filename, recalcTimestamp=False)
    glyphs = f.getGlyphSet(); cmap = f.getBestCmap(); advance = 0; paths = []; bounds = []
    for character in text:
        name = cmap[ord(character)]; glyph = glyphs[name]
        pen = SVGPathPen(glyphs); glyph.draw(pen)
        b = BoundsPen(glyphs); glyph.draw(b)
        if b.bounds:
            left, bottom, right, upper = b.bounds; bounds.append((left + advance, bottom, right + advance, upper))
        paths.append((advance, pen.getCommands())); advance += f['hmtx'][name][0]
    bottom = min(b[1] for b in bounds); upper = max(b[3] for b in bounds); left = min(b[0] for b in bounds)
    scale = height / (upper - bottom)
    if x is None: x = (128 - (max(b[2] for b in bounds) - left) * scale) / 2
    content = ''.join('<path transform="translate(' + str(a) + ',0)" d="' + p + '"/>' for a, p in paths if p)
    return '<g fill="' + color + '" transform="translate(' + str(x - left * scale) + ',' + str(top + upper * scale) + ') scale(' + str(scale) + ',' + str(-scale) + ')">' + content + '</g>'


def mark(dark=False, favicon=False):
    foreground = PAPER if dark else INK
    background = INK if dark else PAPER
    paths = outline('SBS', 'Anton-Regular.ttf', None, 35, 58, foreground)
    corners = '<path d="M10 34V10h24M94 10h24v24M118 94v24H94M34 118H10V94" fill="none" stroke="' + LIME + '" stroke-width="4"/>'
    return '<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="title" viewBox="0 0 128 128"><title id="title">SBS — Social Brand Studio</title><rect width="128" height="128" rx="2" fill="' + background + '"/>' + corners + paths + '</svg>'


def lockup(dark):
    foreground = PAPER if dark else INK
    icon = mark(dark).replace('aria-labelledby="title"', 'aria-labelledby="markTitle"').replace('id="title"', 'id="markTitle"').replace('<svg ', '<svg x="0" y="0" width="128" height="128" ')
    return '<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="title" viewBox="0 0 460 128"><title id="title">SBS — Social Brand Studio</title>' + icon + outline('SOCIAL BRAND', 'Geist[wght].ttf', 160, 24, 29, foreground) + outline('STUDIO', 'Geist[wght].ttf', 160, 74, 29, foreground) + '</svg>'


def save_jpeg(image, path, quality=91):
    path.parent.mkdir(parents=True, exist_ok=True)
    image.convert('RGB').save(path, 'JPEG', quality=quality, optimize=True, subsampling=0, icc_profile=ICC)


def paste_print(canvas, path, xy, width, angle):
    photo = Image.open(path).convert('RGBA'); photo = photo.resize((width, round(width * 4 / 3)), Image.Resampling.LANCZOS)
    photo = photo.rotate(angle, Image.Resampling.BICUBIC, expand=True)
    shadow = Image.new('RGBA', (photo.width + 60, photo.height + 60))
    opacity = photo.getchannel('A').point(lambda x: round(x * .28))
    shade = Image.new('RGBA', photo.size, '#000000'); shade.putalpha(opacity); shadow.alpha_composite(shade, (30, 30)); shadow = shadow.filter(ImageFilter.GaussianBlur(16))
    canvas.alpha_composite(shadow, (xy[0] - 25, xy[1] - 20)); canvas.alpha_composite(photo, xy)


def cover(works, locale, dark=False):
    bg = INK if dark else PAPER; fg = PAPER if dark else INK; muted = '#B8B9AF' if dark else '#575A50'
    im = Image.new('RGBA', (1600, 840), bg); d = ImageDraw.Draw(im)
    display = font('Anton-Regular.ttf', 160); italic = font('InstrumentSerif-Italic.ttf', 178); ui = font('Geist[wght].ttf', 22); micro = font('Geist[wght].ttf', 13)
    # An original printer's registration mark, repeated across logo, favicon and cover.
    d.line((72, 120, 72, 52, 94, 52), fill=LIME, width=4); d.line((156, 52, 178, 52, 178, 76), fill=LIME, width=4)
    d.text((87, 50), 'SBS', font=font('Anton-Regular.ttf', 64), fill=fg)
    d.text((209, 69), 'SOCIAL BRAND STUDIO', font=ui, fill=fg)
    d.line((72, 151, 1528, 151), fill=muted, width=1)
    d.text((72, 170), 'BRAND', font=display, fill=fg); d.text((72, 322), 'FIRST.' if locale == 'en-US' else 'DULU.', font=display, fill=fg)
    d.text((66, 456), 'always.' if locale == 'en-US' else 'selalu.', font=italic, fill=fg)
    subtitle = ['One creative workflow.', 'Distinct brands. Your agent.'] if locale == 'en-US' else ['Satu alur kreatif.', 'Beda brand. Agent Anda.']
    for i, text in enumerate(subtitle): d.text((76, 676 + i * 31), text, font=ui, fill=muted)
    d.line((72, 770, 1528, 770), fill=muted, width=1)
    d.text((72, 793), 'ASK / DIRECT / MAKE / REVIEW' if locale == 'en-US' else 'TANYA / ARAHKAN / BUAT / TINJAU', font=micro, fill=fg)
    right = 'CONCEPT ART / AI PHOTOGRAPHY' if locale == 'en-US' else 'STUDI KONSEP / FOTO AI'
    d.text((1528 - d.textlength(right, font=micro), 793), right, font=micro, fill=muted)
    paste_print(im, ROOT / works['warm-04']['poster'], (1110, 176), 306, 8)
    paste_print(im, ROOT / works['warm-05']['poster'], (1220, 310), 270, -6)
    paste_print(im, ROOT / works['bold-03']['poster'], (822, 193), 380, -8)
    return im.convert('RGB')


def study_index(works):
    families = [
        ('bold', 'A / BOLD—NEON', INK, PAPER, LIME),
        ('warm', 'B / WARM—EDITORIAL', PAPER, INK, RED),
        ('emerald', 'C / URBAN—EMERALD', '#141613', '#ECEEE8', '#1DA857'),
        ('kinetic', 'D / KINETIC—RUN', '#F4F2EC', '#161615', '#BD391E'),
        ('studio', 'E / STUDIO—AD', '#241D1A', '#F6F2EC', '#D9785C'),
        ('swiss', 'F / SWISS—SYSTEM', '#EAECEF', '#111317', '#0B3B91'),
        ('atelier', 'G / ATELIER—PLUM', '#3A1026', '#FBF6EE', '#D9B26F'),
        ('riso', 'H / RISO—LILAC', '#E5DBF7', '#24163D', '#FF407D'),
        ('quiet', 'I / QUIET—LUXE', '#F4F1EA', '#1D1B18', '#8C6D46'),
        ('organic', 'J / ORGANIC—FORM', '#232B1E', '#F4EFE4', '#B7C99E'),
        ('y2k', 'K / Y2K—DIGITAL POP', '#0B0F2E', '#EEF4FF', '#00D4FF'),
        ('bauhaus', 'L / BAUHAUS—MOD', '#F2B705', '#161412', '#FBF6EA'),
    ]
    im = Image.new('RGB', (1600, 580 * len(families)), PAPER); d = ImageDraw.Draw(im)
    ui = font('Geist[wght].ttf', 20); big = font('Anton-Regular.ttf', 38)
    for row, (family, title, bg, fg, accent) in enumerate(families):
        top = row * 580
        d.rectangle((0, top, 1600, top + 580), fill=bg)
        d.text((68, top + 34), title, font=big, fill=fg)
        d.text((1220, top + 51), '05 CONCEPT STUDIES', font=ui, fill=accent)
        for i in range(1, 6):
            w = works[family + '-' + str(i).zfill(2)]; x = 68 + (i - 1) * 297; y = top + 112
            image = Image.open(ROOT / w['poster']).convert('RGB').resize((276, 368), Image.Resampling.LANCZOS)
            im.paste(image, (x, y)); d.text((x, y + 24 + 368), w['code'], font=ui, fill=fg)
    return im


def main():
    works = {w['id']: w for w in json.loads((ROOT / 'examples/landing-studies/manifest.json').read_text())['works']}
    for folder in ['brand', 'readme', 'social', 'web/fonts', 'web/prints']:
        (ASSETS / folder).mkdir(parents=True, exist_ok=True)
    for dark in [False, True]:
        (ASSETS / 'brand' / ('sbs-lockup-' + ('dark' if dark else 'light') + '.svg')).write_text(lockup(dark))
    (ASSETS / 'brand/favicon.svg').write_text(mark(True, True))
    files = []
    for w in works.values():
        source = ROOT / w['poster']; image = Image.open(source)
        for size in [320, 640]:
            output = ASSETS / 'web/prints' / (w['id'] + '-' + str(size) + '.jpg')
            save_jpeg(image.resize((size, round(size * 4 / 3)), Image.Resampling.LANCZOS), output, 89)
            files.append({'path': output.relative_to(ROOT).as_posix(), 'width': size, 'source_sha256': sha(source), 'sha256': sha(output)})
    for filename in ['Anton-Regular.ttf', 'Geist[wght].ttf', 'InstrumentSerif-Italic.ttf']:
        source = FONTS / filename; output = ASSETS / 'web/fonts' / filename.replace('[wght]', '-Variable').replace('.ttf', '.woff2')
        f = TTFont(source, recalcTimestamp=False); f.flavor = 'woff2'; f.save(output)
        files.append({'path': output.relative_to(ROOT).as_posix(), 'source_sha256': sha(source), 'sha256': sha(output)})
    for locale in ['en-US', 'id-ID']:
        for dark in [False, True]:
            im = cover(works, locale, dark)
            output = ASSETS / 'readme' / ('cover-' + locale + '-' + ('dark' if dark else 'light') + '.jpg')
            save_jpeg(im, output); files.append({'path': output.relative_to(ROOT).as_posix(), 'sha256': sha(output)})
            if not dark:
                output = ASSETS / 'social' / ('og-' + locale + '.jpg')
                save_jpeg(im.resize((1200, 630), Image.Resampling.LANCZOS), output)
                files.append({'path': output.relative_to(ROOT).as_posix(), 'sha256': sha(output)})
    output = ASSETS / 'readme/study-index.jpg'; save_jpeg(study_index(works), output); files.append({'path': output.relative_to(ROOT).as_posix(), 'sha256': sha(output)})
    for output in sorted((ASSETS / 'brand').glob('*.svg')): files.append({'path': output.relative_to(ROOT).as_posix(), 'sha256': sha(output)})
    manifest = {'version': 1, 'source': 'Existing fictional REKA studies and bundled OFL fonts; no new photo generation or client assets.', 'fonts': 'Format conversion and outlined branding only. Font license notices remain bundled. No glyph/family-name changes.', 'files': files}
    (ASSETS / 'web/manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    print('Built', len(files), 'original-brand / derived-media files. No external requests or vault/approval writes.')


if __name__ == '__main__':
    main()
