"""The landing archive is a visual study, never a client approval or runtime batch."""
import base64
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('archive_guide_builder', ROOT/'tools/build_guide.py')
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class LandingArchiveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = (ROOT/'MULAI-DI-SINI.html').read_text()
        cls.manifest = json.loads((ROOT/'examples/landing-studies/manifest.json').read_text())
        cls.works = builder.archive_data()

    def test_sixty_ordered_works_five_per_family_are_explicitly_unapproved(self):
        self.assertEqual(len(self.works), 60)
        self.assertEqual([w['id'] for w in self.works], [f'{f}-{i:02}' for f in builder.FAMILIES for i in range(1,6)])
        self.assertTrue(all(w['approved'] is False for w in self.works))
        self.assertIs(self.manifest['approval'], False)
        self.assertIs(self.manifest['writes_to_brand_vault'], False)
        self.assertEqual(sum(w['kind']=='RUNTIME_STYLE_PILOT' for w in self.works), 2)
        self.assertEqual(sum(w['kind']=='LANDING_VISUAL_STUDY' for w in self.works), 58)

    def test_every_poster_payload_is_embedded_once_and_equals_the_actual_file(self):
        raw = re.search(r'<script id="artData" type="application/json">(.*?)</script>',self.page,re.S).group(1)
        images = json.loads(raw)
        self.assertEqual(set(images), {w['id'] for w in self.works})
        for w in self.works:
            uri = images[w['id']]
            self.assertEqual(base64.b64decode(uri.split(',')[1]), (ROOT/w['poster']).read_bytes())
            self.assertEqual(self.page.count(uri), 1)
        self.assertEqual(len(set(images.values())), 60)

    def test_all_works_have_hero_and_popup_pickers_and_direct_print_register_access(self):
        wanted = {w['id'] for w in self.works}
        for attr in ['data-deck-pick', 'data-dialog-pick']:
            self.assertEqual(set(re.findall(attr+r'="([a-z0-9]+-\d+)"',self.page)), wanted)
        self.assertEqual(set(re.findall(r'data-zoom="([a-z0-9]+-\d+)"',self.page)),wanted)
        self.assertEqual(self.page.count('class="study-print"'),60)

    def test_menu_and_study_room_are_real_labeled_dialogs(self):
        self.assertIn('<dialog id="navigationDialog"',self.page)
        self.assertIn('aria-controls="navigationDialog"',self.page)
        self.assertIn('aria-haspopup="dialog"',self.page)
        self.assertIn('<dialog id="artDialog"',self.page)
        self.assertIn('id="closeNavigation"',self.page)
        self.assertIn('id="closeDialog"',self.page)
        self.assertIn('(max-width:1100px)',(ROOT/'site/archive.js').read_text())

    def test_five_real_destinations_exist_in_both_navigation_modes(self):
        for target in ['arah','cara-kerja','onboarding','install','notes']:
            self.assertEqual(self.page.count('data-nav-section="'+target+'"'),2)
            self.assertIn('id="'+target+'"',self.page)

    def test_new_components_are_modular_and_compiled_verbatim(self):
        for f in ['archive.css','archive.js']:
            self.assertIn((ROOT/'site'/f).read_text(),self.page)
        self.assertIn('no autoplay/network/storage',(ROOT/'site/archive.js').read_text())

    def test_unsafe_asset_paths_are_rejected(self):
        for path in ['/etc/passwd','../outside.jpg','examples/../../outside.jpg','site/site.js','examples/nonexistent.jpg']:
            with self.subTest(path=path), self.assertRaises(ValueError):
                builder.checked_asset(path)

    def test_duplicate_or_missing_artwork_ids_are_rejected_before_compilation(self):
        for action in ['duplicate','missing']:
            m=copy.deepcopy(self.manifest)
            if action=='duplicate':m['works'][-1]['id']='bold-01'
            else:m['works'].pop()
            with tempfile.TemporaryDirectory() as tmp:
                root=Path(tmp);dest=root/'examples/landing-studies/manifest.json';dest.parent.mkdir(parents=True);dest.write_text(json.dumps(m))
                with patch.object(builder,'ROOT',root),self.assertRaisesRegex(ValueError,'sixty ordered'):
                    builder.archive_data()

    def test_archive_cannot_be_relabelled_as_approval_or_a_vault_write(self):
        for field in ['approval','writes_to_brand_vault']:
            m=copy.deepcopy(self.manifest);m[field]=True
            with tempfile.TemporaryDirectory() as tmp:
                root=Path(tmp);dest=root/'examples/landing-studies/manifest.json';dest.parent.mkdir(parents=True);dest.write_text(json.dumps(m))
                with patch.object(builder,'ROOT',root),self.assertRaisesRegex(ValueError,'never brand approval'):
                    builder.archive_data()

    def test_tampered_asset_bytes_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad=Path(tmp)/'bad.jpg';bad.write_bytes(b'not the original image')
            with patch.object(builder,'checked_asset',return_value=bad),self.assertRaisesRegex(ValueError,'asset changed'):
                builder.archive_data()

    def test_fifty_eight_photographs_are_distinct_real_included_files(self):
        provenance=json.loads((ROOT/'examples/landing-studies/photo-provenance.json').read_text())
        self.assertEqual(len(provenance),58)
        self.assertEqual(len({p['photo_sha256'] for p in provenance}),58)
        for p in provenance:
            photo=ROOT/p['included_photo']
            self.assertEqual(hashlib.sha256(photo.read_bytes()).hexdigest(),p['photo_sha256'])
            with Image.open(photo) as im:
                self.assertEqual(im.size,(1024,1024));self.assertEqual(im.mode,'RGB')
            self.assertIs(p['approved'],False)

    def test_all_new_rasters_are_1080_by_1440_with_fixed_srgb_profile(self):
        for w in self.works:
            if w['kind']!='LANDING_VISUAL_STUDY':continue
            for ext in ['.jpg','.png']:
                p=(ROOT/w['poster']).with_suffix(ext)
                with Image.open(p) as im:
                    self.assertEqual(im.size,(1080,1440));self.assertEqual(im.mode,'RGB');self.assertTrue(im.info.get('icc_profile'))

    def test_all_new_text_stays_in_frame_and_headline_samples_meet_three_to_one(self):
        for p in sorted((ROOT/'examples/landing-studies/posters').glob('*.layout.json')):
            d=json.loads(p.read_text());self.assertIs(d['runtime_batch'],False)
            self.assertEqual(d['status'],'UNAPPROVED_LANDING_STUDY')
            for layer in d['text']:
                x,y,w,h=layer['box'];self.assertGreaterEqual(x,0);self.assertGreaterEqual(y,0);self.assertLessEqual(x+w,1080.1);self.assertLessEqual(y+h,1440.1)
                self.assertGreaterEqual(layer['font_size'],18)
                if layer['role']=='headline':self.assertGreaterEqual(layer['sampled_contrast_p05'],3)
            for crop in d['photos']:
                x,y,w,h=crop['source_crop'];self.assertGreaterEqual(x,0);self.assertGreaterEqual(y,0);self.assertLessEqual(x+w,1024.01);self.assertLessEqual(y+h,1024.01)

    def test_editable_svgs_embed_one_photo_fonts_and_all_actual_text_layers(self):
        ns={'s':'http://www.w3.org/2000/svg'}
        for p in sorted((ROOT/'examples/landing-studies/posters').glob('*.svg')):
            xml=ET.fromstring(p.read_text());self.assertEqual(xml.attrib['viewBox'],'0 0 1080 1440')
            images=xml.findall('.//s:image',ns);self.assertEqual(len(images),1)
            self.assertTrue(images[0].attrib['href'].startswith('data:image/jpeg;base64,'))
            text=[e.text for e in xml.findall('.//s:text',ns)]
            layout=json.loads(p.with_suffix('.layout.json').read_text())
            self.assertEqual(text,[x['text'] for x in layout['text']])
            self.assertNotRegex(p.read_text(),r'url\(https?:')
            self.assertIn('data:font/ttf;base64,',p.read_text())
            self.assertIn('SIL OPEN FONT LICENSE',p.read_text())


if __name__=='__main__':unittest.main()
