#!/usr/bin/env python3
"""Compile the original SBS landing into one genuinely offline HTML file.

Standard-library only: no CDN, framework, remote font, or build-time web fetch.
Ten images are embedded ONCE each; every view refers to a stable artwork ID.
The two visual families share the exact validated palette tokens of their pilots.
"""
from pathlib import Path
import base64
import hashlib
import html
import json
import re

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'skills/social-brand-studio'
SITE = ROOT / 'site'


def data(path, mime):
    return 'data:' + mime + ';base64,' + base64.b64encode(path.read_bytes()).decode('ascii')


def safe_json(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026')


FAMILY_DEFS = [
    ('bold', 'bold-neon', 'Bold / Neon', [('ink', 'OBSIDIAN'), ('accent', 'LIME'), ('paper', 'CHALK'), ('secondary', 'CHARCOAL'), ('highlight', 'OLIVE')]),
    ('warm', 'warm-editorial', 'Warm / Editorial', [('paper', 'CREAM'), ('ink', 'CARBON'), ('accent', 'VERMILION'), ('secondary', 'TAUPE'), ('highlight', 'WALNUT')]),
    ('emerald', 'urban-emerald', 'Urban / Emerald', [('ink', 'ONYX'), ('accent', 'EMERALD'), ('paper', 'ALABASTER'), ('secondary', 'SLATE'), ('highlight', 'SAGE')]),
    ('kinetic', 'kinetic-run', 'Kinetic / Run', [('paper', 'CHALK'), ('ink', 'CARBON'), ('accent', 'TERRACOTTA'), ('secondary', 'ASPHALT'), ('highlight', 'SAND')]),
    ('studio', 'studio-ad', 'Studio / Ad', [('paper', 'LINEN'), ('ink', 'ESPRESSO'), ('accent', 'TERRACOTTA'), ('secondary', 'COBALT'), ('highlight', 'CLAY')]),
    ('swiss', 'swiss-system', 'Swiss / System', [('paper', 'MIST'), ('ink', 'JET'), ('accent', 'COBALT'), ('secondary', 'SKY'), ('highlight', 'GRAPHITE')]),
    ('atelier', 'atelier-plum', 'Atelier / Plum', [('ink', 'PLUM'), ('accent', 'GOLD'), ('paper', 'IVORY'), ('secondary', 'BURGUNDY'), ('highlight', 'VELVET')]),
    ('riso', 'riso-lilac', 'Riso / Lilac', [('paper', 'LILAC'), ('ink', 'VIOLET'), ('accent', 'CORAL'), ('secondary', 'LAVENDER'), ('highlight', 'ORCHID')]),
    ('quiet', 'quiet-luxe', 'Quiet / Luxe', [('paper', 'LIMESTONE'), ('ink', 'ESPRESSO'), ('accent', 'BRONZE'), ('secondary', 'TAUPE'), ('highlight', 'TRAVERTINE')]),
    ('organic', 'organic-form', 'Organic / Form', [('paper', 'OAT'), ('ink', 'MOSS'), ('accent', 'OLIVE'), ('secondary', 'CLAY'), ('highlight', 'SAGE')]),
    ('y2k', 'y2k-pop', 'Y2K / Digital Pop', [('ink', 'INDIGO'), ('accent', 'CYAN'), ('paper', 'ICE'), ('secondary', 'MAGENTA'), ('highlight', 'COBALT')]),
    ('bauhaus', 'bauhaus-mod', 'Bauhaus / Mod', [('accent', 'OCHRE'), ('ink', 'CARBON'), ('paper', 'CREAM'), ('secondary', 'VERMILION'), ('highlight', 'COBALT')]),
]
FAMILIES = [f[0] for f in FAMILY_DEFS]
FAMILY_NAMES = {f[0]: f[2] for f in FAMILY_DEFS}


def _hex_lum(hex_value):
    rgb = [int(hex_value[i:i + 2], 16) / 255.0 for i in (1, 3, 5)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def _contrast(a, b):
    la, lb = _hex_lum(a), _hex_lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def study_data():
    result = {}
    for key, family, _, order in FAMILY_DEFS:
        palette = json.loads((ROOT / 'examples/profiles' / family / 'brand.json').read_text())['visual']['palette']
        tokens = {
            'ink': palette['text'],
            'paper': palette['background'],
            'accent': palette['primary'],
            'secondary': palette['secondary'],
            'highlight': palette['accent'],
        }
        if not all(re.fullmatch(r'#[0-9a-fA-F]{6}', value) for value in tokens.values()):
            raise ValueError('Invalid pilot color: ' + family)
        tokens = {name: value.upper() for name, value in tokens.items()}
        colors = {'ink': tokens['ink'], 'paper': tokens['paper'], 'accent': tokens['accent']}
        result[key] = {
            'family': family,
            'colors': colors,
            'swatches': [{'token': token, 'label': label, 'hex': tokens[token],
                          'text': colors['paper'] if _contrast(tokens[token], colors['paper']) > _contrast(tokens[token], colors['ink']) else colors['ink']}
                         for token, label in order],
        }
    return result


def swatch_html(profile):
    return ''.join(
        '<li class="palette-chip" data-color="' + s['hex'] + '" style="--swatch:' + s['hex'] + ';--swatch-text:' + s['text'] + '"><span>' + html.escape(s['label']) + '</span><code>' + s['hex'] + '</code></li>'
        for s in profile['swatches']
    )


def checked_asset(relative):
    if not isinstance(relative, str) or relative.startswith('/') or '..' in Path(relative).parts:
        raise ValueError('Unsafe archive asset path')
    path = ROOT / relative
    try:
        path.resolve().relative_to(ROOT.resolve() / 'examples')
    except ValueError as exc:
        raise ValueError('Unsafe archive asset path') from exc
    if path.suffix != '.jpg' or not path.is_file():
        raise ValueError('Missing JPEG archive asset: ' + relative)
    return path


def archive_data():
    manifest = json.loads((ROOT / 'examples/landing-studies/manifest.json').read_text())
    works = manifest['works']
    wanted = [f'{family}-{i:02d}' for family in FAMILIES for i in range(1, 6)]
    if [w.get('id') for w in works] != wanted:
        raise ValueError('Archive must contain sixty ordered, unique artwork IDs')
    if manifest.get('approval') is not False or manifest.get('writes_to_brand_vault') is not False:
        raise ValueError('Landing studies are never brand approval or vault writes')
    for w in works:
        if w.get('family') != w['id'].split('-')[0] or w.get('approved') is not False:
            raise ValueError('Invalid family or approval in archive study')
        if w.get('canvas') != [1080, 1440]:
            raise ValueError('Archive posters must be 1080 × 1440')
        for key in ['poster', 'photo']:
            asset = checked_asset(w[key])
            if hashlib.sha256(asset.read_bytes()).hexdigest() != w.get(key + '_sha256'):
                raise ValueError('Archive asset changed: ' + w['id'] + ' / ' + key)
        for key in ['title', 'code', 'layout', 'detail', 'alt']:
            if not isinstance(w.get(key), str) or not w[key].strip():
                raise ValueError('Missing accessible archive metadata: ' + key)
    return works


def load_publication():
    """Validate source-only publication settings and BOTH complete copy catalogs."""
    from urllib.parse import urlparse
    from html.parser import HTMLParser
    config = json.loads((SITE / 'publication.json').read_text())
    for field in ['base_url', 'repository', 'author_url']:
        parsed = urlparse(config[field])
        if parsed.scheme != 'https' or not parsed.netloc or parsed.username or parsed.password or parsed.query or parsed.fragment:
            raise ValueError('Unsafe publication URL: ' + field)
    if not config['base_url'].endswith('/') or not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+', config['repository_source']):
        raise ValueError('Invalid publication base URL or repository source')
    manifest = json.loads((SITE / 'copy-manifest.json').read_text())
    if manifest['locales'] != ['en-US', 'id-ID']:
        raise ValueError('Expected en-US and id-ID catalogs')
    formats = manifest['messages']
    allowed_tags = {'span', 'br', 'em', 'strong', 'b', 'i', 'small', 'sup', 'sub', 'u', 'code', 'a'}

    class SafeCopy(HTMLParser):
        def handle_starttag(self, tag, attrs):
            if tag not in allowed_tags:
                raise ValueError('Unsafe HTML in copy: ' + tag)
            for name, value in attrs:
                if name not in {'class', 'aria-hidden', 'href', 'target', 'rel'}:
                    raise ValueError('Unsafe copy attribute: ' + name)
                if name == 'href' and not value.startswith(('https://', '#')):
                    raise ValueError('Unsafe link in copy')
        def handle_endtag(self, tag):
            if tag not in allowed_tags:
                raise ValueError('Unsafe closing tag in copy')
        def handle_comment(self, data):
            raise ValueError('Comments are not public copy')

    catalogs = {}
    expected_works = [f'{family}-{i:02d}' for family in FAMILIES for i in range(1, 6)]
    question_ids = ['question.' + q['id'] for q in json.loads((SKILL / 'assets/onboarding.questions.json').read_text())['questions']]
    for locale in manifest['locales']:
        catalog = json.loads((SITE / 'locales' / (locale + '.json')).read_text())
        messages = catalog['messages']
        if catalog['locale'] != locale or set(messages) != set(formats):
            raise ValueError('Locale message parity mismatch: ' + locale)
        if set(catalog['metadata']) != {'title', 'description', 'social_title', 'social_description', 'image_alt'}:
            raise ValueError('Incomplete publication metadata: ' + locale)
        if not all(isinstance(v, str) and v.strip() and '<' not in v and '>' not in v for v in catalog['metadata'].values()):
            raise ValueError('Unsafe or missing plain metadata: ' + locale)
        if list(catalog['artworks']) != expected_works:
            raise ValueError('Incomplete localized artwork archive: ' + locale)
        for key, message in messages.items():
            if not isinstance(message, str) or not message.strip() or '__BANK_COUNT__' in message or '__QUESTION_COUNT__' in message:
                raise ValueError('Missing or unresolved copy: ' + locale + ' / ' + key)
            if formats[key]['format'] == 'html':
                SafeCopy().feed(message)
            elif '<' in message or '>' in message:
                raise ValueError('Markup in plain copy: ' + key)
        if not all(key in messages for key in question_ids):
            raise ValueError('Missing translated real question IDs')
        for work in catalog['artworks'].values():
            if set(work) != {'title', 'layout', 'detail', 'alt'} or not all(isinstance(v, str) and v.strip() for v in work.values()):
                raise ValueError('Invalid localized artwork metadata')
        catalogs[locale] = catalog
    return config, catalogs, formats


def translate(catalog, key, **params):
    if key not in catalog['messages']:
        raise ValueError('Missing copy key: ' + key)
    values = {'questionCount': 26, **params}
    return re.sub(r'\{([A-Za-z][\w]*)\}', lambda m: str(values[m[1]]) if m[1] in values else m[0], catalog['messages'][key])


def localize_source(page, catalog, formats):
    def replace(match):
        key = match[1]
        value = translate(catalog, key)
        return value if formats[key]['format'] == 'html' else html.escape(value, quote=True)
    return re.sub(r'\[\[([A-Za-z0-9_.-]+)\]\]', replace, page)


def locale_links(page, locale, mode, config):
    """Correct native fallback destinations/current-state in every static snapshot."""
    def replace(match):
        raw = match[0]
        key = re.search(r'data-set-locale="([^"]+)"', raw)[1]
        if key not in {'en-US', 'id-ID'}:
            raise ValueError('Unsupported locale link')
        destination = ('?lang=' + key) if mode == 'portable' else config['base_url'] + ('id/' if key == 'id-ID' else '')
        raw = re.sub(r' href="[^"]*"', ' href="' + html.escape(destination, quote=True) + '"', raw)
        raw = re.sub(r' aria-current="[^"]*"', '', raw)
        return raw[:-1] + (' aria-current="page"' if key == locale else '') + '>'
    return re.sub(r'<a\b[^>]*\bdata-set-locale="[^"]+"[^>]*>', replace, page)


def localized_picker(works, context, catalog):
    attr = 'data-deck-pick' if context == 'deck' else 'data-dialog-pick'
    klass = 'archive-pick' if context == 'deck' else 'dialog-pick'
    result = []
    for w in works:
        key = w['id']
        state = (' aria-current="true" tabindex="0"' if key == 'bold-01' else ' tabindex="-1"') + (' hidden' if w['family'] == 'warm' else '')
        label = html.escape(translate(catalog, 'archive.show', code=w['code'], title=w['title']), quote=True)
        result.append(f'<button type="button" class="{klass}" id="{context}Pick-{key}" {attr}="{key}" aria-label="{label}"{state}><img data-photo="{key}" width="1080" height="1440" loading="lazy" draggable="false" alt=""><span>{key[-2:]}</span></button>')
    return ''.join(result)


def localized_register(works, family, catalog):
    prints = []
    for w in works:
        if w['family'] != family:
            continue
        label = html.escape(translate(catalog, 'archive.enlarge', code=w['code'], title=w['title']), quote=True)
        prints.append('<li><button type="button" class="study-print" data-zoom="' + w['id'] + '" aria-label="' + label + '"><img data-photo="' + w['id'] + '" width="1080" height="1440" loading="lazy" alt=""><span>' + html.escape(w['code']) + '</span></button></li>')
    name = FAMILY_NAMES[family]
    label = html.escape(translate(catalog, 'archive.register.aria', name=name), quote=True)
    return '<div class="study-register"><p class="study-register-label"><span data-i18n-html="archive.register">' + translate(catalog, 'archive.register') + '</span><span data-i18n-html="archive.register.hint">' + translate(catalog, 'archive.register.hint') + '</span></p><ol class="study-print-list" aria-label="' + label + '">' + ''.join(prints) + '</ol></div>'


def font_css(mode, config):
    fonts = []
    for family, file, webfile, weight, style in [
        ('ImpactDisplay', 'Anton-Regular.ttf', 'Anton-Regular.woff2', '400', 'normal'),
        ('UI', 'Geist[wght].ttf', 'Geist-Variable.woff2', '100 900', 'normal'),
        ('EditorialSerif', 'InstrumentSerif-Italic.ttf', 'InstrumentSerif-Italic.woff2', '400', 'italic'),
    ]:
        if mode == 'portable':
            source = data(SKILL / 'assets/fonts' / file, 'font/ttf')
        else:
            from urllib.parse import urlparse
            source = urlparse(config['base_url']).path + 'assets/fonts/' + webfile
        fonts.append('@font-face{font-family:"' + family + '";src:url("' + source + '");font-weight:' + weight + ';font-style:' + style + ';font-display:swap}')
    for notice in ('anton-OFL.txt', 'geist-OFL.txt', 'instrumentserif-OFL.txt'):
        text = (SKILL / 'assets/fonts' / notice).read_text()
        if '*/' in text or '</style' in text.lower():
            raise ValueError('Unsafe CSS comment in font license notice')
        fonts.append('/* BUNDLED FONT NOTICE: ' + notice + '\n' + text + '\n*/')
    return '\n'.join(fonts)


def metadata_html(locale, mode, config, catalog):
    from urllib.parse import urlparse
    canonical = config['base_url'] + ('id/' if locale == 'id-ID' else '')
    m = catalog['metadata']
    tags = ['<meta name="color-scheme" content="light">', '<meta name="theme-color" content="#F4F3EC">']
    def meta(name, value, prop=False):
        tags.append('<meta ' + ('property' if prop else 'name') + '="' + name + '" content="' + html.escape(value, quote=True) + '">')
    meta('description', m['description']); meta('author', config['author'])
    meta('robots', 'noindex,follow' if mode == 'portable' else 'index,follow,max-image-preview:large')
    tags.append('<title>' + html.escape(m['title']) + '</title>')
    tags.append('<link rel="canonical" href="' + canonical + '">')
    for other in ['en-US', 'id-ID', 'x-default']:
        tags.append('<link rel="alternate" hreflang="' + other + '" href="' + config['base_url'] + ('id/' if other == 'id-ID' else '') + '">')
    for name, value in [('type', 'website'), ('site_name', 'Social Brand Studio'), ('title', m['social_title']), ('description', m['social_description']), ('url', canonical), ('locale', locale.replace('-', '_')), ('locale:alternate', ('id-ID' if locale == 'en-US' else 'en-US').replace('-', '_')), ('image', config['base_url'] + 'assets/social/og-' + locale + '.jpg'), ('image:width', '1200'), ('image:height', '630'), ('image:alt', m['image_alt'])]:
        meta('og:' + name, value, True)
    for name, value in [('card', 'summary_large_image'), ('title', m['social_title']), ('description', m['social_description']), ('image', config['base_url'] + 'assets/social/og-' + locale + '.jpg'), ('image:alt', m['image_alt'])]:
        meta('twitter:' + name, value)
    icon = ROOT / 'assets/brand/favicon.svg'
    fallback = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" fill="#10110F"/><path d="M12 12h40v40H12Z" fill="none" stroke="#D8FF3E" stroke-width="5"/></svg>'
    favicon = data(icon, 'image/svg+xml') if mode == 'portable' and icon.exists() else ('data:image/svg+xml;base64,' + base64.b64encode(fallback.encode()).decode() if mode == 'portable' else urlparse(config['base_url']).path + 'assets/brand/favicon.svg')
    tags.append('<link rel="icon" type="image/svg+xml" href="' + favicon + '">')
    if mode == 'web':
        base = urlparse(config['base_url']).path
        for name in ['Anton-Regular.woff2', 'Geist-Variable.woff2']:
            tags.append('<link rel="preload" as="font" type="font/woff2" crossorigin="anonymous" href="' + base + 'assets/fonts/' + name + '">')
    graph = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'Person', '@id': config['base_url'] + '#author', 'name': config['author'], 'url': config['author_url']},
        {'@type': 'WebSite', '@id': config['base_url'] + '#website', 'url': config['base_url'], 'name': 'Social Brand Studio', 'inLanguage': ['en-US', 'id-ID'], 'publisher': {'@id': config['base_url'] + '#author'}},
        {'@type': 'SoftwareSourceCode', '@id': config['base_url'] + '#skill', 'name': 'Social Brand Studio', 'alternateName': 'SBS', 'codeRepository': config['repository'], 'programmingLanguage': ['Python', 'JavaScript'], 'runtimePlatform': 'Python 3.10+ for the local runtime', 'license': 'https://opensource.org/license/mit', 'inLanguage': ['en-US', 'id-ID'], 'author': {'@id': config['base_url'] + '#author'}, 'version': config['runtime_version']},
        {'@type': 'WebPage', '@id': canonical + '#page', 'url': canonical, 'name': m['title'], 'description': m['description'], 'inLanguage': locale, 'isPartOf': {'@id': config['base_url'] + '#website'}, 'mainEntity': {'@id': config['base_url'] + '#skill'}},
    ]}
    tags.append('<script id="structuredData" type="application/ld+json">' + safe_json(graph) + '</script>')
    return '\n'.join(tags)


def web_media(config, works):
    from urllib.parse import urlparse
    base = urlparse(config['base_url']).path + 'assets/prints/'
    return {w['id']: {'preview': base + w['id'] + '-640.jpg', 'srcset': ', '.join(base + w['id'] + '-' + str(size) + '.jpg ' + str(size) + 'w' for size in [320, 640, 1080])} for w in works}


def prerender_web_images(page, works, media):
    """Make public images discoverable without JavaScript; preserve SVG case/source."""
    from html.parser import HTMLParser
    by_id = {w['id']: w for w in works}
    class Images(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=False)
            self.lines = [0] + [m.end() for m in re.finditer('\n', page)]
            self.edits = []
        def handle_starttag(self, tag, attrs):
            if tag != 'img':
                return
            a = dict(attrs)
            if 'data-photo' not in a:
                return
            key = a['data-photo']; line, col = self.getpos(); start = self.lines[line - 1] + col
            raw = self.get_starttag_text()
            role = 'hero' if 'fetchpriority' in a else 'image'
            if a.get('alt'):
                raw = re.sub(r'(?<=\s)alt="[^"]*"', 'alt="' + html.escape(by_id[key]['alt'], quote=True) + '"', raw)
            sizes = '(max-width:760px) 70vw, 38vw' if role == 'hero' else '(max-width:760px) 18vw, 10vw'
            if a.get('loading') != 'lazy' and role != 'hero':
                raw = raw[:-1] + ' loading="lazy">'
            extra = ' src="' + media[key]['preview'] + '" srcset="' + media[key]['srcset'] + '" sizes="' + sizes + '" decoding="async"'
            self.edits.append((start, start + len(self.get_starttag_text()), raw[:-1] + extra + '>'))
    parser = Images(); parser.feed(page)
    for start, end, value in reversed(parser.edits):
        page = page[:start] + value + page[end:]
    return page


def render_page(locale='id-ID', mode='portable'):
    if mode not in {'portable', 'web'}:
        raise ValueError('Unknown publication mode')
    config, catalogs, formats = load_publication()
    if locale not in catalogs:
        raise ValueError('Unsupported publication locale')
    catalog = catalogs[locale]
    bank = json.loads((SKILL / 'assets/onboarding.questions.json').read_text())['questions']
    if len(bank) != 26:
        raise ValueError('Review localized question count before changing the bank')
    questions = []
    for index, scope in enumerate(['brand', 'job', 'approval'], 1):
        qs = [q for q in bank if q['scope'] == scope]
        key = 'questions.' + scope
        questions.append('<details class="q-group" data-scope="' + scope + '"><summary><span class="q-index" aria-hidden="true">' + str(index).zfill(2) + '</span><span class="q-title" data-i18n-html="' + key + '">' + translate(catalog, key) + '</span><span class="q-size" data-question-count="' + str(len(qs)) + '">' + translate(catalog, 'questions.count', count=len(qs)) + '</span><svg class="icon" viewBox="0 0 24 24" focusable="false" aria-hidden="true"><use href="#i-plus"/></svg></summary><ol>' + ''.join('<li data-question="' + q['id'] + '" data-i18n-html="question.' + q['id'] + '">' + html.escape(translate(catalog, 'question.' + q['id'])) + '</li>' for q in qs) + '</ol></details>')
    works = [{**w, **catalog['artworks'][w['id']]} for w in archive_data()]
    from urllib.parse import urlparse
    base = urlparse(config['base_url']).path
    art = {w['id']: (data(checked_asset(w['poster']), 'image/jpeg') if mode == 'portable' else base + 'assets/prints/' + w['id'] + '-1080.jpg') for w in works}
    metadata = [{key: w[key] for key in ['id', 'family', 'code', 'title', 'layout', 'detail', 'alt', 'kind', 'approved']} for w in works]
    studies = study_data()
    tokens = ':root{' + ''.join('--' + family + '-' + name + ':' + value + ';' for family, profile in studies.items() for name, value in profile['colors'].items()) + '}'
    media = web_media(config, works) if mode == 'web' else {}
    payload = {'config': config, 'mode': mode, 'initialLocale': locale, 'catalogs': catalogs, 'counts': {'questionCount': len(bank)}, 'media': media}
    def swatches(profile):
        result = swatch_html(profile)
        for s in profile['swatches']:
            result = result.replace('<span>' + s['label'] + '</span>', '<span data-i18n-html="palette.' + s['label'] + '">' + translate(catalog, 'palette.' + s['label']) + '</span>')
        return result
    replacements = {
        '__LOCALE__': locale, '__METADATA__': metadata_html(locale, mode, config, catalog),
        '__OFFLINE_URL__': '' if mode == 'portable' else base + 'MULAI-DI-SINI.html',
        '__NAVIGATION__': (SITE / 'navigation.html').read_text(),
        '__HERO_ARCHIVE__': (SITE / 'hero-archive.html').read_text(),
        '__STUDY_ROOM__': (SITE / 'study-room.html').read_text(),
        '__DECK_PICKS__': localized_picker(works, 'deck', catalog), '__DIALOG_PICKS__': localized_picker(works, 'dialog', catalog),
        '__BOLD_REGISTER__': localized_register(works, 'bold', catalog), '__WARM_REGISTER__': localized_register(works, 'warm', catalog),
        '__EMERALD_REGISTER__': localized_register(works, 'emerald', catalog), '__KINETIC_REGISTER__': localized_register(works, 'kinetic', catalog),
        '__STUDIO_REGISTER__': localized_register(works, 'studio', catalog), '__SWISS_REGISTER__': localized_register(works, 'swiss', catalog),
        '__ATELIER_REGISTER__': localized_register(works, 'atelier', catalog), '__RISO_REGISTER__': localized_register(works, 'riso', catalog),
        '__QUIET_REGISTER__': localized_register(works, 'quiet', catalog), '__ORGANIC_REGISTER__': localized_register(works, 'organic', catalog),
        '__Y2K_REGISTER__': localized_register(works, 'y2k', catalog), '__BAUHAUS_REGISTER__': localized_register(works, 'bauhaus', catalog),
        '__FONTS__': font_css(mode, config), '__STUDY_TOKENS__': tokens,
        '__CSS__': (SITE / 'site.css').read_text(), '__DESK_CSS__': (SITE / 'desk.css').read_text(),
        '__ARCHIVE_CSS__': (SITE / 'archive.css').read_text(), '__PUBLICATION_CSS__': (SITE / 'publication.css').read_text(), '__FORM__': (SITE / 'brand-form.html').read_text(),
        '__LOCALIZATION_JS__': (SITE / 'localization.js').read_text(), '__FORM_JS__': (SITE / 'brand-form.js').read_text(), '__SITE_JS__': (SITE / 'site.js').read_text(),
        '__ARCHIVE_JS__': (SITE / 'archive.js').read_text(), '__PARTICLES_JS__': (SITE / 'particles.js').read_text(), '__QUESTIONS__': '\n'.join(questions),
        '__ART_DATA__': safe_json(art), '__ARCHIVE_DATA__': safe_json(metadata), '__STUDY_DATA__': safe_json(studies),
        '__BOLD_SWATCHES__': swatches(studies['bold']), '__WARM_SWATCHES__': swatches(studies['warm']),
        '__EMERALD_SWATCHES__': swatches(studies['emerald']), '__KINETIC_SWATCHES__': swatches(studies['kinetic']),
        '__STUDIO_SWATCHES__': swatches(studies['studio']), '__SWISS_SWATCHES__': swatches(studies['swiss']),
        '__ATELIER_SWATCHES__': swatches(studies['atelier']), '__RISO_SWATCHES__': swatches(studies['riso']),
        '__QUIET_SWATCHES__': swatches(studies['quiet']), '__ORGANIC_SWATCHES__': swatches(studies['organic']),
        '__Y2K_SWATCHES__': swatches(studies['y2k']), '__BAUHAUS_SWATCHES__': swatches(studies['bauhaus']),
        '__BRAND__': safe_json(json.loads((ROOT / 'examples/profiles/bold-neon/brand.json').read_text())),
        '__COPY_DATA__': safe_json(payload),
    }
    page = (SITE / 'index.template.html').read_text()
    for marker, value in replacements.items():
        if page.count(marker) != 1:
            raise ValueError('Expected one placeholder: ' + marker)
        page = page.replace(marker, value)
    page = localize_source(page, catalog, formats)
    page = locale_links(page, locale, mode, config)
    if re.search(r'__[A-Z_]+__|\[\[[A-Za-z0-9_.-]+\]\]', page):
        raise ValueError('Unresolved publication placeholder')
    return prerender_web_images(page, works, media) if mode == 'web' else page


def main():
    page = render_page()
    out = ROOT / 'MULAI-DI-SINI.html'
    out.write_text(page)
    print(str(out.relative_to(ROOT)) + ' / ' + format(out.stat().st_size, ',') + ' bytes / en-US + id-ID / 60 artworks / 26 questions / zero remote runtime assets')


if __name__ == '__main__':
    main()
