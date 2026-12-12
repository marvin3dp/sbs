"""Offline landing build checks. These are not aesthetic acceptance tests."""
import importlib.util
import json
from html.parser import HTMLParser
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('guide_builder', ROOT / 'tools/build_guide.py')
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class Elements(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.items = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        self.items.append((tag, dict(attrs)))


class GuideBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = (ROOT / 'MULAI-DI-SINI.html').read_text()
        cls.elements = Elements(cls.html).items

    def test_profile_tokens_are_the_actual_pilot_fixture_tokens(self):
        for family, profile in builder.study_data().items():
            brand = json.loads((ROOT / 'examples/profiles' / profile['family'] / 'brand.json').read_text())
            palette = brand['visual']['palette']
            self.assertEqual(profile['colors'], {
                'ink': palette['text'], 'paper': palette['background'], 'accent': palette['primary'],
            })
            self.assertEqual(len(profile['swatches']), 5)

    def test_all_twelve_profiles_expose_five_distinct_palette_swatches(self):
        for family, profile in builder.study_data().items():
            brand = json.loads((ROOT / 'examples/profiles' / profile['family'] / 'brand.json').read_text())
            palette = brand['visual']['palette']
            colors = {s['hex'] for s in profile['swatches']}
            expected = {v.upper() for v in palette.values()}
            self.assertEqual(len(expected), 5, family)
            self.assertEqual(colors, expected, family)
            for s in profile['swatches']:
                self.assertEqual(s['label'], s['label'].upper(), family)
                self.assertNotIn(s['label'], {'INK', 'PAPER'}, family)

    def test_all_palette_translations_are_uppercase_color_names(self):
        _, catalogs, _ = builder.load_publication()
        for locale, catalog in catalogs.items():
            for key, value in catalog['messages'].items():
                if key.startswith('palette.'):
                    self.assertEqual(value, value.upper(), f'{locale}:{key}')
                    self.assertNotIn(value, {'INK', 'PAPER', 'TINTA', 'KERTAS'}, f'{locale}:{key}')

    def test_rejects_invalid_color_before_interpolating_into_css(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for family in ['bold-neon', 'warm-editorial', 'urban-emerald', 'kinetic-run', 'studio-ad', 'swiss-system', 'atelier-plum', 'riso-lilac', 'quiet-luxe', 'organic-form', 'y2k-pop', 'bauhaus-mod']:
                dest = root / 'examples/profiles' / family / 'brand.json'
                dest.parent.mkdir(parents=True)
                profile = json.loads((ROOT / 'examples/profiles' / family / 'brand.json').read_text())
                if family == 'bold-neon':
                    profile['visual']['palette']['text'] = '#10110F; background:url(https://example.invalid)'
                dest.write_text(json.dumps(profile))
            with patch.object(builder, 'ROOT', root):
                with self.assertRaisesRegex(ValueError, 'Invalid pilot color'):
                    builder.study_data()

    def test_embedded_json_cannot_close_its_script_element(self):
        value = {'label': '</script><script>alert(1)</script>'}
        encoded = builder.safe_json(value)
        self.assertNotIn('</script', encoded)
        self.assertEqual(json.loads(encoded), value)

    def test_compiled_runtime_assets_are_self_contained(self):
        self.assertNotRegex(self.html, r'__[A-Z_]+__')
        urls = re.findall(r'url\([\"\']?([^\"\')]+)', self.html)
        self.assertEqual(len(urls), 3)
        self.assertTrue(all(url.startswith('data:font/ttf;base64,') for url in urls))
        for tag, attrs in self.elements:
            if tag in {'script', 'img'} and attrs.get('src'):
                self.assertTrue(attrs['src'].startswith('data:'))
            if tag == 'link':
                self.assertNotIn(attrs.get('rel'), {'stylesheet', 'preload', 'prefetch'})
        self.assertEqual(self.html.count('BUNDLED FONT NOTICE:'), 3)

    def test_each_ui_svg_has_an_explicit_shared_viewbox(self):
        icons = [attrs for tag, attrs in self.elements if tag == 'svg' and 'icon' in attrs.get('class', '').split()]
        self.assertGreaterEqual(len(icons), 40)
        for attrs in icons:
            self.assertEqual(attrs.get('viewbox'), '0 0 24 24')
            self.assertEqual(attrs.get('focusable'), 'false')
        self.assertIn('id="i-close"', self.html)
        self.assertIn('id="i-star"', self.html)

    def test_ui_has_no_automatic_network_or_storage_calls(self):
        for source in ['site.js', 'archive.js', 'brand-form.js', 'particles.js']:
            js = (ROOT / 'site' / source).read_text()
            self.assertNotRegex(js, r'\b(?:fetch|XMLHttpRequest|WebSocket)\s*\(')
            self.assertNotRegex(js, r'\b(?:localStorage|sessionStorage)\s*\.')
        self.assertNotIn('document.cookie', (ROOT / 'site/site.js').read_text())

    def test_desk_styles_are_modular_and_compiled_verbatim(self):
        css = (ROOT / 'site/desk.css').read_text()
        self.assertIn(css, self.html)
        self.assertIn('.dossier{', css)
        self.assertIn('.dispatch-board{', css)

    def test_old_form_and_terminal_shells_are_absent(self):
        classes = {name for _, attrs in self.elements for name in attrs.get('class', '').split()}
        self.assertTrue(classes.isdisjoint({'qa-layout', 'wizard', 'side-panel', 'terminal', 'terminal-dots'}))

    def test_tab_controls_and_panels_have_matching_semantics(self):
        controls = {attrs['id']: attrs for tag, attrs in self.elements if tag == 'button' and 'data-step' in attrs}
        panels = {attrs['id']: attrs for _, attrs in self.elements if 'data-panel' in attrs}
        self.assertEqual(len(controls), 3)
        self.assertEqual(len(panels), 3)
        for control_id, attrs in controls.items():
            self.assertEqual(attrs['role'], 'tab')
            self.assertNotIn('aria-pressed', attrs)
            panel = panels[attrs['aria-controls']]
            self.assertEqual(panel['role'], 'tabpanel')
            self.assertEqual(panel['aria-labelledby'], control_id)

    def test_initial_consents_are_not_selected(self):
        boxes = {attrs['id']: attrs for tag, attrs in self.elements if tag == 'input' and attrs.get('type') == 'checkbox'}
        self.assertEqual(set(boxes), {'colorsConfirmed', 'fontConsent', 'memoryConsent', 'feedbackConsent'})
        for attrs in boxes.values():
            self.assertNotIn('checked', attrs)

    def test_dispatch_targets_are_explicit_and_single_selected(self):
        targets = [attrs for tag, attrs in self.elements if tag == 'button' and 'data-agent-target' in attrs]
        self.assertEqual({x['data-agent-target'] for x in targets}, {'all', 'claude-code', 'codex', 'cursor'})
        self.assertEqual([x['data-agent-target'] for x in targets if x['aria-pressed'] == 'true'], ['all'])
        self.assertIn(builder.translate(builder.load_publication()[1]['id-ID'], 'page.079'), self.html)

    def test_question_drawers_keep_all_real_questions(self):
        import html
        bank = json.loads((ROOT / 'skills/social-brand-studio/assets/onboarding.questions.json').read_text())['questions']
        catalog = builder.load_publication()[1]['id-ID']
        actual = [a['data-i18n-html'] for t, a in self.elements if t == 'li' and a.get('data-i18n-html', '').startswith('question.')]
        self.assertEqual(set(actual), {'question.' + q['id'] for q in bank})
        self.assertEqual(len(actual), 26)
        for question in bank:
            key = 'question.' + question['id']
            self.assertIn('<li data-question="' + question['id'] + '" data-i18n-html="' + key + '">' + html.escape(catalog['messages'][key], quote=False) + '</li>', self.html)
        self.assertEqual({attrs['data-scope'] for tag, attrs in self.elements if tag == 'details' and 'data-scope' in attrs}, {'brand', 'job', 'approval'})

    def test_ids_are_unique_and_label_destinations_exist(self):
        ids = [attrs['id'] for _, attrs in self.elements if 'id' in attrs]
        self.assertEqual(len(ids), len(set(ids)))
        for tag, attrs in self.elements:
            if tag == 'label' and 'for' in attrs:
                self.assertIn(attrs['for'], ids)

    def test_build_is_byte_reproducible(self):
        before = (ROOT / 'MULAI-DI-SINI.html').read_bytes()
        subprocess.run([sys.executable, 'tools/build_guide.py'], cwd=ROOT, check=True, capture_output=True)
        self.assertEqual((ROOT / 'MULAI-DI-SINI.html').read_bytes(), before)


if __name__ == '__main__':
    unittest.main()
