"""Bilingual static publication, media, provenance and privacy regressions.

These tests are technical evidence, never aesthetic or campaign approval.
"""
from pathlib import Path
from html.parser import HTMLParser
from xml.etree import ElementTree as ET
from unittest.mock import patch
import copy
import hashlib
import importlib.util
import json
import re
import sys
import tempfile
import unittest
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import build_guide as guide
import build_site as web


class Document(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.elements = []; self.h1 = []; self.stack = []; self.scripts = {}; self.current_script = None
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs); self.elements.append((tag, attrs)); self.stack.append(tag)
        if tag == 'script':
            self.current_script = attrs.get('id', '__runtime__'); self.scripts[self.current_script] = ''

    def handle_endtag(self, tag):
        if tag == 'script': self.current_script = None
        if tag in self.stack:
            at = len(self.stack) - 1 - self.stack[::-1].index(tag)
            self.stack = self.stack[:at]

    def handle_data(self, data):
        if self.current_script is not None: self.scripts[self.current_script] += data
        if 'h1' in self.stack: self.h1.append(data)

    def attrs(self, tag, **expected):
        return [a for t, a in self.elements if t == tag and all(a.get(k) == v for k, v in expected.items())]


class PublicationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config, cls.catalogs, cls.formats = guide.load_publication()
        cls.base_path = urlparse(cls.config['base_url']).path
        cls.pages = {locale: guide.render_page(locale, 'web') for locale in cls.catalogs}
        cls.docs = {locale: Document(source) for locale, source in cls.pages.items()}
        cls.portable = (ROOT / 'MULAI-DI-SINI.html').read_text()
        cls.tmp = tempfile.TemporaryDirectory(); cls.output = web.build_site(Path(cls.tmp.name) / 'public')

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_complete_paired_copy_and_same_interpolation_contract(self):
        self.assertEqual(set(self.catalogs), {'en-US', 'id-ID'})
        self.assertGreaterEqual(len(self.formats), 448)
        for key in self.formats:
            self.assertEqual(set(re.findall(r'\{(\w+)\}', self.catalogs['en-US']['messages'][key])), set(re.findall(r'\{(\w+)\}', self.catalogs['id-ID']['messages'][key])), key)
        for catalog in self.catalogs.values():
            self.assertEqual(set(catalog['messages']), set(self.formats))
            self.assertEqual(len([k for k in catalog['messages'] if k.startswith('question.')]), 26)
            self.assertEqual(len(catalog['artworks']), 10)

    def test_static_main_content_is_genuinely_localized(self):
        self.assertIn('BRAND FIRST.', ''.join(self.docs['en-US'].h1))
        self.assertIn('always.', ''.join(self.docs['en-US'].h1))
        self.assertIn('BRAND DULU.', ''.join(self.docs['id-ID'].h1))
        self.assertIn('selalu.', ''.join(self.docs['id-ID'].h1))
        for locale, doc in self.docs.items():
            self.assertEqual(doc.attrs('html')[0]['lang'], locale)
            self.assertEqual(len(doc.attrs('h1')), 1)
            self.assertEqual(len([a for t, a in doc.elements if t == 'li' and 'data-question' in a]), 26)
            self.assertEqual(len([a for t, a in doc.elements if t == 'button' and 'data-zoom' in a and a['data-zoom'] not in ['bold', 'warm']]), 10)

    def test_canonical_and_reciprocal_hreflang_are_absolute(self):
        base = self.config['base_url']
        expected = {'en-US': base, 'id-ID': base + 'id/', 'x-default': base}
        for locale, doc in self.docs.items():
            self.assertEqual(doc.attrs('link', rel='canonical')[0]['href'], expected[locale])
            self.assertEqual({a['hreflang']: a['href'] for a in doc.attrs('link', rel='alternate')}, expected)
            self.assertTrue(all(a['href'].startswith('https://') for a in doc.attrs('link', rel='alternate')))

    def test_web_indexable_portable_duplicate_not_indexable(self):
        for doc in self.docs.values():
            self.assertEqual(doc.attrs('meta', name='robots')[0]['content'], 'index,follow,max-image-preview:large')
        self.assertEqual(Document(self.portable).attrs('meta', name='robots')[0]['content'], 'noindex,follow')
        self.assertEqual(Document(self.portable).attrs('html')[0]['lang'], 'id-ID')

    def test_localized_open_graph_and_twitter_cards(self):
        for locale, doc in self.docs.items():
            meta = self.catalogs[locale]['metadata']
            self.assertEqual(doc.attrs('meta', property='og:locale')[0]['content'], locale.replace('-', '_'))
            self.assertEqual(doc.attrs('meta', property='og:title')[0]['content'], meta['social_title'])
            self.assertEqual(doc.attrs('meta', property='og:image:alt')[0]['content'], meta['image_alt'])
            self.assertEqual(doc.attrs('meta', name='twitter:image')[0]['content'], self.config['base_url'] + 'assets/social/og-' + locale + '.jpg')
            self.assertEqual(doc.attrs('meta', property='og:image:width')[0]['content'], '1200')
            self.assertEqual(doc.attrs('meta', property='og:image:height')[0]['content'], '630')

    def test_structured_data_reports_real_project_not_fake_ratings(self):
        for locale, doc in self.docs.items():
            data = json.loads(doc.scripts['structuredData']); nodes = {n['@type']: n for n in data['@graph']}
            self.assertEqual(nodes['Person']['name'], 'Marvin Edi Pratama')
            self.assertEqual(nodes['SoftwareSourceCode']['version'], '2.0.0')
            self.assertEqual(nodes['SoftwareSourceCode']['codeRepository'], 'https://github.com/marvin3dp/sbs')
            self.assertEqual(nodes['WebPage']['inLanguage'], locale)
            self.assertNotIn('aggregateRating', json.dumps(data))
            self.assertNotIn('marvinedp@asu.edu', json.dumps(data))

    def test_same_localized_artwork_titles_and_unapproved_source_records(self):
        for locale, doc in self.docs.items():
            works = json.loads(doc.scripts['archiveData'])
            self.assertEqual(len(works), 10)
            for work in works:
                self.assertFalse(work['approved'])
                self.assertEqual(work['title'], self.catalogs[locale]['artworks'][work['id']]['title'])
                self.assertEqual(work['alt'], self.catalogs[locale]['artworks'][work['id']]['alt'])

    def test_public_images_are_responsive_and_not_base64_posters(self):
        for locale, doc in self.docs.items():
            images = json.loads(doc.scripts['artData'])
            self.assertEqual(len(images), 10)  # each full-resolution work appears only once
            self.assertTrue(all(v.startswith(self.base_path + 'assets/prints/') for v in images.values()))
            visible = [a for a in doc.attrs('img') if 'data-photo' in a]
            self.assertGreaterEqual(len(visible), 15)
            self.assertTrue(all('320w' in a.get('srcset', '') and '640w' in a.get('srcset', '') and '1080w' in a.get('srcset', '') for a in visible))
            lead = [a for a in visible if a.get('fetchpriority') == 'high']
            self.assertEqual(len(lead), 1); self.assertEqual(lead[0]['loading'], 'eager')
            self.assertNotIn('data:image/jpeg;base64,', self.pages[locale])

    def test_no_remote_runtime_script_or_cdn_font(self):
        for locale, doc in self.docs.items():
            self.assertFalse(any(a.get('src') for a in doc.attrs('script')))
            urls = re.findall(r'url\([\"\']?([^\"\')]+)', self.pages[locale])
            self.assertEqual(len(urls), 3)
            self.assertTrue(all(u.startswith(self.base_path + 'assets/fonts/') and u.endswith('.woff2') for u in urls))
            self.assertEqual(len(doc.attrs('link', rel='preload')), 2)
            self.assertEqual(self.pages[locale].count('BUNDLED FONT NOTICE:'), 3)

    def test_no_unresolved_markers_or_silent_non_strict_bootstrap(self):
        for source in [self.portable, *self.pages.values()]:
            self.assertNotRegex(source, r'__[A-Z_]+__|\[\[[A-Za-z][\w.-]*\]\]')
            self.assertTrue(Document(source).scripts['__runtime__'].lstrip().startswith("'use strict';"))

    def test_prerendering_never_overwrites_i18n_attribute_keys(self):
        for source in [self.portable, *self.pages.values()]:
            for tag, attrs in Document(source).elements:
                for name, key in attrs.items():
                    if name.startswith('data-i18n-'):
                        self.assertIn(key, self.formats, name + ' must contain a catalog key, not translated copy')

    def test_json_embedding_cannot_enter_html_script_or_comment_states(self):
        value = {'label': '<!--<script></ScRiPt>&\u2028\u2029'}
        encoded = guide.safe_json(value)
        self.assertNotIn('<', encoded); self.assertNotIn('>', encoded)
        self.assertEqual(json.loads(encoded), value)

    def mutated_catalog(self, key, value):
        config = json.loads((ROOT / 'site/publication.json').read_text())
        tmp = tempfile.TemporaryDirectory(); directory = Path(tmp.name); (directory / 'locales').mkdir()
        (directory / 'publication.json').write_text(json.dumps(config)); (directory / 'copy-manifest.json').write_bytes((ROOT / 'site/copy-manifest.json').read_bytes())
        for locale, catalog in self.catalogs.items():
            candidate = copy.deepcopy(catalog)
            if locale == 'en-US': candidate['messages'][key] = value
            (directory / 'locales' / (locale + '.json')).write_text(json.dumps(candidate))
        return tmp, directory

    def test_catalog_rejects_executable_markup_and_bad_protocols(self):
        html_key = next(k for k, v in self.formats.items() if v['format'] == 'html')
        for bad in ['<script>alert(1)</script>', '<span onclick="alert(1)">Hello</span>', '<a href="javascript:alert(1)">Hello</a>', '<img src=x onerror=alert(1)>', '<!-- injection -->']:
            tmp, directory = self.mutated_catalog(html_key, bad)
            try:
                with patch.object(guide, 'SITE', directory):
                    with self.assertRaises(ValueError): guide.load_publication()
            finally: tmp.cleanup()

    def test_catalog_rejects_missing_copy_and_markup_in_plain_labels(self):
        key = next(k for k, v in self.formats.items() if v['format'] != 'html')
        for value in ['', '<b>Not plain</b>']:
            tmp, directory = self.mutated_catalog(key, value)
            try:
                with patch.object(guide, 'SITE', directory):
                    with self.assertRaises(ValueError): guide.load_publication()
            finally: tmp.cleanup()

    def test_browser_source_has_no_network_storage_or_language_detection(self):
        for source in ['localization.js', 'site.js', 'archive.js', 'brand-form.js', 'particles.js']:
            js = (ROOT / 'site' / source).read_text()
            self.assertNotRegex(js, r'\b(?:fetch|XMLHttpRequest|WebSocket)\s*\(')
            self.assertNotRegex(js, r'\b(?:localStorage|sessionStorage)\s*\.|document\.cookie|navigator\.languages?\b')

    def test_allowlisted_artifact_has_no_vault_source_or_credentials(self):
        paths = [p.relative_to(self.output).as_posix() for p in self.output.rglob('*') if p.is_file()]
        self.assertEqual(len(paths), 50)
        self.assertFalse(any(p.startswith(('skills/', 'site/', 'tests/', 'docs/', 'brand-vault/', '.git/')) for p in paths))
        self.assertFalse(any(Path(p).suffix in ['.py', '.env', '.key', '.pem', '.zip', '.png'] for p in paths))
        self.assertEqual((self.output / 'MULAI-DI-SINI.html').read_text(), self.portable)
        for locale, relative in [('en-US', 'index.html'), ('id-ID', 'id/index.html')]:
            self.assertEqual((self.output / relative).read_text(), self.pages[locale])

    def test_public_artifact_manifest_hashes_and_rebuild_are_exact(self):
        before = json.loads((self.output / 'build-manifest.json').read_text())
        for relative, expected in before['files'].items(): self.assertEqual(hashlib.sha256((self.output / relative).read_bytes()).hexdigest(), expected, relative)
        web.build_site(self.output)
        self.assertEqual(json.loads((self.output / 'build-manifest.json').read_text()), before)

    def test_public_builder_refuses_non_generated_directory_and_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            destination = Path(tmp); (destination / 'keep.txt').write_text('keep')
            with self.assertRaises(ValueError): web.build_site(destination)
            self.assertEqual((destination / 'keep.txt').read_text(), 'keep')
        with self.assertRaises(ValueError): web.build_site(ROOT)

    def test_media_manifest_is_complete_and_hash_checked(self):
        manifest = web.validated_public_assets(); self.assertEqual(len(manifest['files']), 33)
        sources = {w['id']: w for w in guide.archive_data()}
        for item in manifest['files']:
            if '/prints/' in item['path']:
                work = sources[Path(item['path']).name.rsplit('-', 1)[0]]
                self.assertEqual(item['source_sha256'], work['poster_sha256'])
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); (root / 'assets/web').mkdir(parents=True)
            (root / 'assets/web/manifest.json').write_text(json.dumps({'version': 1, 'files': [{'path': '../secret', 'sha256': 'x'}]}))
            with patch.object(web, 'ROOT', root):
                with self.assertRaises(ValueError): web.validated_public_assets()

    def test_original_poster_bytes_are_preserved_in_public_full_images(self):
        for work in guide.archive_data():
            actual = self.output / 'assets/prints' / (work['id'] + '-1080.jpg')
            self.assertEqual(hashlib.sha256(actual.read_bytes()).hexdigest(), work['poster_sha256'])

    def test_media_dimensions_and_absence_of_exif_personal_metadata(self):
        from PIL import Image
        for path in (ROOT / 'assets/social').glob('*.jpg'):
            with Image.open(path) as image: self.assertEqual(image.size, (1200, 630)); self.assertFalse(image.getexif())
        for path in (ROOT / 'assets/web/prints').glob('*.jpg'):
            size = int(path.stem.rsplit('-', 1)[1])
            with Image.open(path) as image: self.assertEqual(image.size, (size, round(size * 4 / 3))); self.assertFalse(image.getexif())

    def test_woff2_conversion_preserves_font_family_cmap_metrics_and_axes(self):
        from fontTools.ttLib import TTFont
        for source_name, web_name in [('Anton-Regular.ttf', 'Anton-Regular.woff2'), ('Geist[wght].ttf', 'Geist-Variable.woff2'), ('InstrumentSerif-Italic.ttf', 'InstrumentSerif-Italic.woff2')]:
            before = TTFont(guide.SKILL / 'assets/fonts' / source_name); after = TTFont(ROOT / 'assets/web/fonts' / web_name)
            self.assertEqual(before.getBestCmap(), after.getBestCmap()); self.assertEqual(before['hmtx'].metrics, after['hmtx'].metrics)
            self.assertEqual({r.toUnicode() for r in before['name'].names if r.nameID in [1, 2, 4, 6]}, {r.toUnicode() for r in after['name'].names if r.nameID in [1, 2, 4, 6]})
            if 'fvar' in before: self.assertEqual([(a.axisTag, a.minValue, a.defaultValue, a.maxValue) for a in before['fvar'].axes], [(a.axisTag, a.minValue, a.defaultValue, a.maxValue) for a in after['fvar'].axes])
            before.close(); after.close()
        for name in ['anton-OFL.txt', 'geist-OFL.txt', 'instrumentserif-OFL.txt']:
            self.assertEqual((self.output / 'assets/fonts' / name).read_bytes(), (guide.SKILL / 'assets/fonts' / name).read_bytes())

    def test_svg_branding_is_self_contained_with_unique_ids(self):
        for path in (ROOT / 'assets/brand').glob('*.svg'):
            root = ET.fromstring(path.read_text()); ids = [e.attrib['id'] for e in root.iter() if 'id' in e.attrib]
            self.assertEqual(len(ids), len(set(ids)))
            self.assertTrue(any(e.tag.endswith('path') for e in root.iter()))
            self.assertFalse(any(e.tag.endswith(('script', 'image', 'foreignObject')) for e in root.iter()))
            self.assertNotIn('https://', path.read_text())

    def test_sitemap_only_lists_canonical_locale_urls_and_404_is_noindex(self):
        tree = ET.fromstring((self.output / 'sitemap.xml').read_text())
        self.assertEqual([e.text for e in tree.findall('.//{*}loc')], [self.config['base_url'], self.config['base_url'] + 'id/'])
        self.assertIn('Sitemap: ' + self.config['base_url'] + 'sitemap.xml', (self.output / 'robots.txt').read_text())
        self.assertEqual(Document((self.output / '404.html').read_text()).attrs('meta', name='robots')[0]['content'], 'noindex,follow')

    def test_bilingual_readmes_have_local_theme_aware_original_visuals(self):
        for name, locale in [('README.md', 'en-US'), ('README.id-ID.md', 'id-ID')]:
            source = (ROOT / name).read_text(); parsed = Document(source)
            self.assertGreaterEqual(len(parsed.attrs('picture')), 2)
            self.assertIn('npx skills add marvin3dp/sbs --skill social-brand-studio', source)
            self.assertIn('cover-' + locale + '-light.jpg', source)
            for tag in ['img', 'source']:
                for attrs in parsed.attrs(tag):
                    relative = attrs.get('src', attrs.get('srcset'))
                    self.assertTrue((ROOT / relative).is_file(), relative)
            self.assertNotIn('OWNER/', source); self.assertNotIn('npm ci', source)


if __name__ == '__main__':
    unittest.main()
