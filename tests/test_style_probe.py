"""v2 style-calibration regression tests. Synthetic approvals, NOT visual approval."""
from __future__ import annotations
import copy
import json
import tempfile
import unittest
from pathlib import Path
import test_studio as legacy
from sbs.core import Studio,StudioError,read_json
from sbs.render import render_job

ACTOR=legacy.ACTOR;EVIDENCE=legacy.EVIDENCE;ROOT=legacy.ROOT

class StyleProbeTests(unittest.TestCase):
    setUp=legacy.StudioTests.setUp
    ready_brand=legacy.StudioTests.ready_brand
    ready_job=legacy.StudioTests.ready_job
    good_review=legacy.StudioTests.good_review

    def multi(self,mode='type-only'):
        self.brief.update(count=2,deliverable='feed-series',asset_mode=mode)
        self.direction['posts'].append(copy.deepcopy(self.direction['posts'][0]));self.direction['posts'][1]['id']='p02'
        self.copy['posts'].append(copy.deepcopy(self.copy['posts'][0]));self.copy['posts'][1]['id']='p02'
        return self.ready_job()

    def probe_and_approve(self,mode='type-only'):
        self.multi(mode);r=render_job(self.s,'alpha','job',post_id='p01')
        self.assertTrue(r['automatic_passed'],r['failed'])
        self.s.approve_job('alpha','job','style',ACTOR,EVIDENCE)
        return r

    def test_batch_blocked_without_style_probe(self):
        self.multi()
        with self.assertRaises(StudioError):render_job(self.s,'alpha','job')
        with self.assertRaises(StudioError):self.s.approve_job('alpha','job','style',ACTOR,EVIDENCE)

    def test_probe_only_one_post_is_not_final_render_or_approval(self):
        self.multi();r=render_job(self.s,'alpha','job',post_id='p01');d=Path(r['directory']);job=self.s.get_job('alpha','job')
        self.assertTrue((d/'p01.png').exists());self.assertFalse((d/'p02.png').exists())
        self.assertIsNone(job['render']);self.assertNotIn('style',job['approvals']);self.assertEqual(self.s.phase(job),'STYLE_PROBE_READY')
        self.assertFalse(r['style_approved'])
        with self.assertRaises(StudioError):self.s.export('alpha','job')
        with self.assertRaises(StudioError):render_job(self.s,'alpha','job')

    def test_approved_probe_allows_batch_but_not_final_export(self):
        self.probe_and_approve();self.assertEqual(self.s.phase(self.s.get_job('alpha','job')),'STYLE_APPROVED')
        r=render_job(self.s,'alpha','job');self.assertTrue(r['automatic_passed']);self.assertTrue((Path(r['directory'])/'p02.jpg').exists())
        self.s.require_style_approval(self.s.get_job('alpha','job'))
        with self.assertRaises(StudioError):self.s.export('alpha','job')

    def test_probe_pixel_tamper_blocks_approval_and_batch(self):
        r=self.probe_and_approve();(Path(r['directory'])/'p01.jpg').write_bytes(b'tampered')
        with self.assertRaises(StudioError):self.s.require_style_approval(self.s.get_job('alpha','job'))
        with self.assertRaises(StudioError):render_job(self.s,'alpha','job')

    def test_probe_manifest_tamper_blocks_style_approval(self):
        self.multi();r=render_job(self.s,'alpha','job',post_id='p01');p=Path(r['directory'])/'manifest.json';p.write_text(p.read_text()+' ')
        with self.assertRaises(StudioError):self.s.approve_job('alpha','job','style',ACTOR,EVIDENCE)

    def test_other_post_asset_preserves_pilot_approval(self):
        self.probe_and_approve(mode='provided');a=self.s.add_asset('alpha',self.image,'photo','owned','Synthetic test asset')
        self.s.attach('alpha','job','p02',a['id']);self.s.require_style_approval(self.s.get_job('alpha','job'))
        self.s.attach('alpha','job','p01',a['id'])
        with self.assertRaises(StudioError):self.s.require_style_approval(self.s.get_job('alpha','job'))

    def test_copy_revision_invalidates_style(self):
        self.probe_and_approve();c=copy.deepcopy(self.copy);c['posts'][1]['cta']='Revisi CTA fixture'
        self.s.set_section('alpha','job','copy',c,'Synthetic copy revision')
        j=self.s.get_job('alpha','job');self.assertIsNone(j['style_probe']);self.assertNotIn('style',j['approvals'])

    def test_rerender_probe_requires_new_style_approval(self):
        self.probe_and_approve();render_job(self.s,'alpha','job',post_id='p01');j=self.s.get_job('alpha','job')
        self.assertNotIn('style',j['approvals'])
        with self.assertRaises(StudioError):render_job(self.s,'alpha','job')

    def test_non_pilot_generation_blocked_before_style_approval(self):
        self.brief['budget']={'max_generation_calls':4,'max_estimated_usd':2};self.multi(mode='generated')
        with self.assertRaises(StudioError):self.s.reserve_generation('alpha','job',.1,'native',EVIDENCE,True)
        with self.assertRaises(StudioError):self.s.reserve_generation('alpha','job',.1,'native',EVIDENCE,True,post_id='p02')
        self.s.reserve_generation('alpha','job',.1,'native',EVIDENCE,True,post_id='p01')
        render_job(self.s,'alpha','job',post_id='p01');self.s.approve_job('alpha','job','style',ACTOR,EVIDENCE)
        self.s.reserve_generation('alpha','job',.1,'native',EVIDENCE,True,post_id='p02')

    def test_unknown_pilot_id_rejected(self):
        self.multi()
        with self.assertRaises(StudioError):render_job(self.s,'alpha','job',post_id='p99')

    def test_single_post_can_still_render_without_batch_gate(self):
        self.ready_job();r=render_job(self.s,'alpha','job');self.assertTrue(r['automatic_passed']);self.assertIsNone(self.s.get_job('alpha','job').get('style_probe'))

    def test_all_twelve_editorial_profiles_reproduce_as_unapproved_probes(self):
        photo_map = {
            'bold-neon': ROOT/'examples/assets/bold-neon.jpg',
            'warm-editorial': ROOT/'examples/assets/warm-editorial.jpg',
            'urban-emerald': ROOT/'examples/landing-studies/photos/emerald-01.jpg',
            'kinetic-run': ROOT/'examples/landing-studies/photos/kinetic-02.jpg',
            'studio-ad': ROOT/'examples/landing-studies/photos/studio-01.jpg',
            'swiss-system': ROOT/'examples/landing-studies/photos/swiss-01.jpg',
            'atelier-plum': ROOT/'examples/landing-studies/photos/atelier-01.jpg',
            'riso-lilac': ROOT/'examples/landing-studies/photos/riso-01.jpg',
            'quiet-luxe': ROOT/'examples/landing-studies/photos/quiet-01.jpg',
            'organic-form': ROOT/'examples/landing-studies/photos/organic-01.jpg',
            'y2k-pop': ROOT/'examples/landing-studies/photos/y2k-01.jpg',
            'bauhaus-mod': ROOT/'examples/landing-studies/photos/bauhaus-01.jpg',
        }
        for family,bad in [('bold-neon',False),('warm-editorial',False),('warm-editorial',True),('urban-emerald',False),('kinetic-run',False),('studio-ad',False),('swiss-system',False),('atelier-plum',False),('riso-lilac',False),('quiet-luxe',False),('organic-form',False),('y2k-pop',False),('bauhaus-mod',False)]:
            with self.subTest(family=family,bad_contrast=bad),tempfile.TemporaryDirectory() as t:
                s=Studio(Path(t)/'vault');src=ROOT/'examples/profiles'/family;bid='demo';job='pilot'
                b=read_json(src/'brand.json');brief=read_json(src/'brief.json')
                if bad:b['visual']['palette']['accent']=b['visual']['palette']['background']
                s.save_brand(bid,b,EVIDENCE,create=True);s.approve_brand(bid,ACTOR,EVIDENCE);s.create_job(bid,job,brief);s.approve_job(bid,job,'brief',ACTOR,EVIDENCE)
                for section in ('direction','copy'):
                    s.set_section(bid,job,section,read_json(src/(section+'.json')),EVIDENCE);s.approve_job(bid,job,section,ACTOR,EVIDENCE)
                a=s.add_asset(bid,photo_map[family],'photo','ai-generated','Fictional AI adult; synthetic fixture.');s.attach(bid,job,'p01',a['id'])
                r=render_job(s,bid,job,post_id='p01')
                if bad:
                    self.assertFalse(r['automatic_passed']);self.assertEqual(s.phase(s.get_job(bid,job)),'STYLE_PROBE_NEEDS_FIX')
                    with self.assertRaises(StudioError):s.approve_job(bid,job,'style',ACTOR,EVIDENCE)
                else:
                    self.assertTrue(r['automatic_passed'],r['failed']);self.assertEqual(s.phase(s.get_job(bid,job)),'STYLE_PROBE_READY')
                text=(Path(r['directory'])/'p01.svg').read_text();self.assertIn('data:font/ttf;base64,',text);self.assertIn('<text ',text)

    def test_editorial_type_uses_actual_bundled_fonts(self):
        self.brand['visual']['typography'].update(display='bundled:impact',body='bundled:ui')
        self.direction['posts'][0].update(layout='editorial-type',variant='primary');self.copy['posts'][0].update(headline='REKA',subhead='Creative\nby nature.',emphasis_lines=[])
        self.ready_job();r=render_job(self.s,'alpha','job');self.assertTrue(r['automatic_passed'],r['failed'])

    def test_editorial_respects_no_signature_and_real_campaign_has_no_demo_claim(self):
        self.brand['visual']['typography'].update(display='bundled:impact',body='bundled:ui')
        self.brand['visual']['signature']='none'
        self.direction['posts'][0].update(layout='editorial-type',variant='primary',signature=True)
        self.copy['posts'][0].update(headline='REKA',subhead='Creative\nby nature.',emphasis_lines=[])
        self.ready_job();r=render_job(self.s,'alpha','job');d=read_json(Path(r['directory'])/'p01.layout.json')
        self.assertTrue(r['automatic_passed'],r['failed'])
        self.assertFalse(any(op['op'] in ('gesture','signature') for op in d['operations']))
        self.assertNotIn('NOT A CLIENT CAMPAIGN',' '.join(t['text'] for t in d['text_layers']))

    def test_annotation_cannot_be_approved_for_unsupported_layout(self):
        self.copy['posts'][0]['annotation']='Extra copy must not silently disappear.'
        with self.assertRaises(StudioError):self.ready_job()

    def test_editorial_layout_rejects_unimplemented_square_format(self):
        self.brief['format']='square';self.direction['posts'][0]['layout']='editorial-type';self.ready_job()
        with self.assertRaises(StudioError):render_job(self.s,'alpha','job')

if __name__=='__main__':unittest.main(verbosity=2)
