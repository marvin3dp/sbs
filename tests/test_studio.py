"""Offline regression tests. All approvals in this file are synthetic TEST fixtures."""
from __future__ import annotations
import base64
import copy
import io
import json
import os
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'skills/social-brand-studio/scripts'))
from sbs.core import Studio, StudioError, ASSETS, atomic_json, digest, read_json, slug, validate
from sbs.render import render_job
from sbs.provider import generate_asset, request_image, multipart
from PIL import Image

ACTOR='TEST FIXTURE — NOT USER'
EVIDENCE='Synthetic test fixture, not a real user approval.'


class StudioTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.s=Studio(Path(self.temp.name)/'vault')
        self.brand=read_json(ROOT/'tests/fixtures/brand.json')
        self.brief=read_json(ROOT/'tests/fixtures/brief.json');self.brief.update(count=1,deliverable='single',asset_mode='type-only')
        self.direction=read_json(ROOT/'tests/fixtures/direction.json');self.direction['posts']=self.direction['posts'][1:2];self.direction['posts'][0]['id']='p01'
        self.copy=read_json(ROOT/'tests/fixtures/copy.json');self.copy['posts']=self.copy['posts'][1:2];self.copy['posts'][0]['id']='p01'
        self.image=Path(self.temp.name)/'image.png';Image.new('RGB',(1080,1350),'#363b32').save(self.image)

    def ready_brand(self,id='alpha'):
        self.s.save_brand(id,self.brand,'Test fixture',create=True)
        self.s.approve_brand(id,ACTOR,EVIDENCE)
        return id

    def ready_job(self,layout=None):
        self.ready_brand();self.s.create_job('alpha','job',self.brief)
        self.s.approve_job('alpha','job','brief',ACTOR,EVIDENCE)
        if layout:self.direction['posts'][0]['layout']=layout
        self.s.set_section('alpha','job','direction',self.direction,'Test direction')
        self.s.approve_job('alpha','job','direction',ACTOR,EVIDENCE)
        self.s.set_section('alpha','job','copy',self.copy,'Test copy')
        self.s.approve_job('alpha','job','copy',ACTOR,EVIDENCE)
        return self.s.get_job('alpha','job')

    def good_review(self):
        r=read_json(ASSETS/'templates/review.template.json')
        r['scores']={k:5 for k in r['scores']};r['checks']={k:'pass' for k in r['checks']}
        r['hard_failures']=[];r['notes']='Synthetic test values only; not a visual judgment.'
        return r

    def render_ready(self):
        self.ready_job();result=render_job(self.s,'alpha','job')
        self.assertTrue(result['automatic_passed'],result['failed'])
        self.s.run_qa('alpha','job')
        return result

    def test_slug_rejects_traversal(self):
        for s in ('../other','UPPER','a/b','a--b','-a','a'*65):
            with self.subTest(s=s),self.assertRaises(StudioError):slug(s)

    def test_invalid_json_and_nan_rejected(self):
        p=Path(self.temp.name)/'bad.json'
        for text in ('{','{"n":NaN}'):
            p.write_text(text)
            with self.assertRaises(StudioError):read_json(p)

    def test_schema_rejects_unknown_fields(self):
        self.brand['api_key']='should-not-be-here'
        with self.assertRaises(StudioError):validate('brand',self.brand)

    def test_memory_consent_required(self):
        self.brand['memory']['consent']=False
        with self.assertRaises(StudioError):self.s.save_brand('alpha',self.brand,'Test',True)
        self.assertFalse((self.s.brand_dir('alpha')/'brand.json').exists())

    def test_incomplete_brand_cannot_approve(self):
        self.brand['visual']['palette']['primary']=None
        self.s.save_brand('alpha',self.brand,'Test',True)
        with self.assertRaises(StudioError):self.s.approve_brand('alpha',ACTOR,EVIDENCE)

    def test_font_license_consent_required(self):
        self.brand['visual']['typography']['license_confirmed']=False
        self.s.save_brand('alpha',self.brand,'Test',True)
        with self.assertRaises(StudioError):self.s.approve_brand('alpha',ACTOR,EVIDENCE)

    def test_low_contrast_brand_blocked(self):
        self.brand['visual']['palette']['text']=self.brand['visual']['palette']['background']
        self.s.save_brand('alpha',self.brand,'Test',True)
        with self.assertRaises(StudioError):self.s.approve_brand('alpha',ACTOR,EVIDENCE)

    def test_draft_brand_cannot_start_job(self):
        self.s.save_brand('alpha',self.brand,'Test',True)
        with self.assertRaises(StudioError):self.s.create_job('alpha','job',self.brief)

    def test_brand_history_and_pinned_snapshot(self):
        self.ready_job();p=copy.deepcopy(self.brand);p['visual']['palette']['primary']='#A8D850'
        self.s.save_brand('alpha',p,'User requested palette revision')
        j=self.s.get_job('alpha','job')
        self.assertEqual(j['brand_snapshot']['revision'],1)
        self.assertEqual(self.s.get_brand('alpha')['revision'],2)
        self.s.require_approval(j,'copy')
        h=self.s.brand_dir('alpha')/'history'
        self.assertEqual(len(list(h.glob('*.json'))),3)

    def test_brand_tamper_detected(self):
        self.ready_brand();p=self.s.brand_dir('alpha')/'brand.json';b=read_json(p);b['profile']['name']='Changed';atomic_json(p,b)
        with self.assertRaises(StudioError):self.s.get_brand('alpha')

    def test_approval_order_enforced(self):
        self.ready_brand();self.s.create_job('alpha','job',self.brief)
        with self.assertRaises(StudioError):self.s.approve_job('alpha','job','copy',ACTOR,EVIDENCE)

    def test_placeholders_cannot_be_approved(self):
        self.ready_brand();b=copy.deepcopy(self.brief);b['message']='ISI pesan'
        self.s.create_job('alpha','job',b)
        with self.assertRaises(StudioError):self.s.approve_job('alpha','job','brief',ACTOR,EVIDENCE)

    def test_scheduler_3x4_requires_adaptation(self):
        self.ready_brand();self.brief.update(format='portrait-3x4',publish_method='scheduler')
        self.s.create_job('alpha','job',self.brief)
        with self.assertRaises(StudioError):self.s.approve_job('alpha','job','brief',ACTOR,EVIDENCE)

    def test_schedule_needs_timezone(self):
        self.ready_brand();self.brief['schedule']['publish_at']='2027-01-02T09:00:00'
        self.s.create_job('alpha','job',self.brief)
        with self.assertRaises(StudioError):self.s.approve_job('alpha','job','brief',ACTOR,EVIDENCE)

    def test_section_revision_invalidates_downstream(self):
        self.ready_job();b=copy.deepcopy(self.brief);b['cta']='Bicara sekarang'
        self.s.set_section('alpha','job','brief',b,'Changed CTA with consent')
        j=self.s.get_job('alpha','job');self.assertEqual(j['approvals'],{})
        with self.assertRaises(StudioError):self.s.require_approval(j,'copy')

    def test_manual_copy_tamper_detected(self):
        self.ready_job();p=self.s.job_dir('alpha','job')/'job.json';j=read_json(p)
        j['copy']['posts'][0]['headline']='Unapproved change';atomic_json(p,j)
        with self.assertRaises(StudioError):render_job(self.s,'alpha','job')

    def test_wrong_post_count_cannot_approve(self):
        self.ready_job();c=copy.deepcopy(self.copy);c['posts'][0]['id']='p02'
        self.s.set_section('alpha','job','copy',c,'Test invalid sequence')
        with self.assertRaises(StudioError):self.s.approve_job('alpha','job','copy',ACTOR,EVIDENCE)

    def test_cross_brand_asset_isolation(self):
        self.ready_brand('alpha');self.ready_brand('beta')
        a=self.s.add_asset('alpha',self.image,'photo','owned','Test image')
        with self.assertRaises(StudioError):self.s.asset_file('beta',a['id'],kind='photo')

    def test_style_reference_not_production_or_upload(self):
        self.ready_brand();a=self.s.add_asset('alpha',self.image,'reference','style-only','Style only, not owned')
        with self.assertRaises(StudioError):self.s.asset_file('alpha',a['id'],kind='photo')
        with self.assertRaises(StudioError):self.s.asset_file('alpha',a['id'],kind='reference',for_upload=True)

    def test_identity_consent_required(self):
        self.ready_brand()
        with self.assertRaises(StudioError):self.s.add_asset('alpha',self.image,'photo','owned','Test face',True,False)

    def test_asset_tamper_detected(self):
        self.ready_brand();a=self.s.add_asset('alpha',self.image,'photo','owned','Test')
        p=self.s.brand_dir('alpha')/a['file'];p.write_bytes(b'changed')
        with self.assertRaises(StudioError):self.s.asset_file('alpha',a['id'],kind='photo')

    def test_asset_path_traversal_detected(self):
        self.ready_brand();a=self.s.add_asset('alpha',self.image,'photo','owned','Test')
        p=self.s.brand_dir('alpha')/'assets/index.json';reg=read_json(p);reg[a['id']]['file']='../../../image.png';atomic_json(p,reg)
        with self.assertRaises(StudioError):self.s.asset_file('alpha',a['id'],kind='photo')

    def test_type_render_has_real_files_and_editable_text(self):
        result=self.render_ready();d=Path(result['directory'])
        for f in ('p01.png','p01.jpg','p01.svg','p01.layout.json','manifest.json','phone-preview.jpg','grid-preview.jpg'):self.assertTrue((d/f).is_file())
        svg=(d/'p01.svg').read_text();self.assertIn('<text ',svg);self.assertIn('data:font/ttf;base64,',svg)
        self.assertNotIn('https://fonts',svg)

    def test_photo_and_split_layouts(self):
        self.brief['asset_mode']='provided';self.direction['posts'][0]['layout']='photo-headline'
        self.ready_job();a=self.s.add_asset('alpha',self.image,'photo','owned','Test photo')
        self.s.attach('alpha','job','p01',a['id']);r=render_job(self.s,'alpha','job');self.assertTrue(r['automatic_passed'],r['failed'])
        d=copy.deepcopy(self.direction);d['posts'][0]['layout']='split-editorial'
        self.s.set_section('alpha','job','direction',d,'Switch test layout')
        self.s.approve_job('alpha','job','direction',ACTOR,EVIDENCE);self.s.approve_job('alpha','job','copy',ACTOR,EVIDENCE)
        r=render_job(self.s,'alpha','job');self.assertTrue(r['automatic_passed'],r['failed'])

    def test_list_card_layout(self):
        self.copy['posts'][0]['list_items']=['Strategi brand','Sistem konten']
        self.ready_job('list-card');r=render_job(self.s,'alpha','job');self.assertTrue(r['automatic_passed'],r['failed'])

    def test_photo_layout_requires_asset(self):
        self.brief['asset_mode']='provided';self.ready_job('photo-headline')
        with self.assertRaises(StudioError):render_job(self.s,'alpha','job')

    def test_text_overflow_never_silently_truncates(self):
        self.copy['posts'][0]['headline']='W'*130;self.ready_job()
        with self.assertRaises(StudioError):render_job(self.s,'alpha','job')

    def test_missing_glyph_blocked(self):
        self.copy['posts'][0]['headline']='Ide 🦕';self.ready_job()
        with self.assertRaises(StudioError):render_job(self.s,'alpha','job')

    def test_auto_qa_is_not_final_approval(self):
        self.render_ready();j=self.s.get_job('alpha','job');self.assertFalse(self.s.qa_passed(j))
        with self.assertRaises(StudioError):self.s.export('alpha','job')

    def test_hard_failure_blocks_perfect_score(self):
        self.render_ready();r=self.good_review();r['hard_failures']=['Wrong product shape']
        q=self.s.review_qa('alpha','job',r,ACTOR,EVIDENCE);self.assertFalse(q['review']['passed'])

    def test_critical_check_cannot_be_skipped(self):
        self.render_ready();r=self.good_review();r['checks']['rights_and_consent']='not-applicable'
        q=self.s.review_qa('alpha','job',r,ACTOR,EVIDENCE);self.assertFalse(q['review']['passed'])

    def test_low_review_score_blocks_final(self):
        self.render_ready();r=self.good_review();r['scores']['brand_alignment']=1
        q=self.s.review_qa('alpha','job',r,ACTOR,EVIDENCE);self.assertFalse(q['review']['passed'])
        with self.assertRaises(StudioError):self.s.approve_job('alpha','job','final',ACTOR,EVIDENCE)

    def test_final_export_and_output_tamper(self):
        r=self.render_ready();self.s.review_qa('alpha','job',self.good_review(),ACTOR,EVIDENCE)
        self.s.approve_job('alpha','job','final',ACTOR,EVIDENCE)
        path=self.s.export('alpha','job');self.assertTrue(zipfile.is_zipfile(path))
        with zipfile.ZipFile(path) as z:self.assertIn('captions.md',z.namelist());self.assertIn('p01.svg',z.namelist())
        (Path(r['directory'])/'p01.jpg').write_bytes(b'tampered')
        with self.assertRaises(StudioError):self.s.export('alpha','job')

    def test_re_render_invalidates_visual_review(self):
        self.render_ready();self.s.review_qa('alpha','job',self.good_review(),ACTOR,EVIDENCE)
        render_job(self.s,'alpha','job');self.assertIsNone(self.s.get_job('alpha','job')['qa'])

    def test_budget_blocks_unconfirmed_or_excess_calls(self):
        self.ready_job()
        with self.assertRaises(StudioError):self.s.reserve_generation('alpha','job',0,'native','Test',False)
        with self.assertRaises(StudioError):self.s.reserve_generation('alpha','job',1,'openai','Test',True)

    def test_failed_attempt_still_counts_and_cannot_reuse(self):
        self.brief['asset_mode']='generated';self.brief['budget']={'max_generation_calls':1,'max_estimated_usd':1};self.ready_job()
        c=self.s.reserve_generation('alpha','job',.3,'native','Approved test call',True)
        self.s.finish_generation('alpha','job',c['id'],False,'Simulated timeout')
        with self.assertRaises(StudioError):self.s.reserve_generation('alpha','job',.3,'native','Test retry',True)
        with self.assertRaises(StudioError):self.s.finish_generation('alpha','job',c['id'],True,'Reuse')

    def test_budget_cannot_be_lowered_below_reserved_estimate(self):
        self.brief['asset_mode']='generated';self.brief['budget']={'max_generation_calls':2,'max_estimated_usd':1};self.ready_job()
        self.s.reserve_generation('alpha','job',.4,'native','Approved test call',True)
        b=copy.deepcopy(self.brief);b['budget']['max_estimated_usd']=.1
        with self.assertRaises(StudioError):self.s.set_section('alpha','job','brief',b,'Test lower budget')

    def test_provider_requires_credentials_without_consuming_budget(self):
        self.brief['asset_mode']='generated';self.brief['budget']={'max_generation_calls':2,'max_estimated_usd':2};self.ready_job()
        with patch.dict(os.environ,{},clear=True),self.assertRaises(StudioError):
            generate_asset(self.s,'alpha','job','p01','Test photo',.1,'Approved test',True,model='explicit-test-model')
        self.assertEqual(len(self.s.get_job('alpha','job')['generation_ledger']),0)

    def test_provider_failure_no_auto_retry_and_consumes_attempt(self):
        self.brief['asset_mode']='generated';self.brief['budget']={'max_generation_calls':1,'max_estimated_usd':2};self.ready_job()
        with patch.dict(os.environ,{'OPENAI_API_KEY':'fake-test-key'}),patch('sbs.provider.request_image',side_effect=StudioError('Simulated timeout')) as call:
            with self.assertRaises(StudioError):generate_asset(self.s,'alpha','job','p01','Test photo',.1,'Approved test',True,model='explicit-test-model')
            self.assertEqual(call.call_count,1)
        ledger=self.s.get_job('alpha','job')['generation_ledger'];self.assertEqual(ledger[0]['status'],'failed')

    def test_provider_generation_and_multipart_contract(self):
        image=io.BytesIO();Image.new('RGB',(20,20)).save(image,'PNG')
        payload=json.dumps({'data':[{'b64_json':base64.b64encode(image.getvalue()).decode()}]}).encode()
        class Response:
            def __enter__(self):return self
            def __exit__(self,*a):return None
            def read(self,*a):return payload
        with patch('sbs.provider.urlopen',return_value=Response()) as call:
            result,_=request_image('fake-key','explicit-model','No text photo')
            self.assertEqual(result,image.getvalue())
            req=call.call_args[0][0];self.assertEqual(req.full_url,'https://api.openai.com/v1/images/generations')
            self.assertEqual(json.loads(req.data)['n'],1)
        body,ctype=multipart({'model':'explicit-model','n':1},[self.image])
        self.assertIn(b'name="image[]"',body);self.assertIn('boundary=',ctype)
        self.assertNotIn(str(self.image).encode(),body)

    def test_explicit_headline_breaks_are_preserved(self):
        self.copy['posts'][0]['headline']='Langkah baru,\narah yang sama.'
        self.copy['posts'][0]['emphasis_lines']=[1]
        self.ready_job();r=render_job(self.s,'alpha','job')
        layout=read_json(Path(r['directory'])/'p01.layout.json')
        lines=[t['text'] for t in layout['text_layers'] if t['source']=='headline']
        self.assertEqual(lines,['Langkah baru,','arah yang sama.'])

    def test_campaign_palette_does_not_mutate_brand(self):
        self.brief['palette_override']={'primary':'#BFD6F3'}
        self.ready_job();r=render_job(self.s,'alpha','job')
        with Image.open(Path(r['directory'])/'p01.png') as im:
            self.assertEqual(im.getpixel((0,0)),(191,214,243))
        self.assertEqual(self.s.get_brand('alpha')['profile']['visual']['palette']['primary'],'#D6ED72')

    def test_type_only_cannot_reserve_generation(self):
        self.brief['budget']={'max_generation_calls':2,'max_estimated_usd':1};self.ready_job()
        with self.assertRaises(StudioError):self.s.reserve_generation('alpha','job',0,'native','Approved fixture',True)

    def test_export_excludes_unknown_local_files(self):
        r=self.render_ready();self.s.review_qa('alpha','job',self.good_review(),ACTOR,EVIDENCE)
        self.s.approve_job('alpha','job','final',ACTOR,EVIDENCE)
        (Path(r['directory'])/'do-not-export.txt').write_text('Unrelated local note, not a deliverable.')
        with zipfile.ZipFile(self.s.export('alpha','job')) as z:
            self.assertNotIn('do-not-export.txt',z.namelist())
            self.assertIn('delivery-manifest.json',z.namelist())

    def test_other_supported_dimensions(self):
        from sbs.render import FORMATS
        self.ready_job()
        for fmt in ('square','portrait-3x4','story-9x16'):
            with self.subTest(format=fmt):
                brief=copy.deepcopy(self.brief);brief['format']=fmt
                brief['deliverable']='story' if fmt=='story-9x16' else 'single'
                self.s.set_section('alpha','job','brief',brief,'Test format')
                for phase in ('brief','direction','copy'):self.s.approve_job('alpha','job',phase,ACTOR,EVIDENCE)
                r=render_job(self.s,'alpha','job')
                self.assertTrue(r['automatic_passed'],r['failed'])
                with Image.open(Path(r['directory'])/'p01.png') as im:self.assertEqual(im.size,FORMATS[fmt])

    def test_all_json_templates_are_structurally_valid(self):
        for kind in ('brand','brief','direction','copy','review'):
            with self.subTest(kind=kind):validate(kind,read_json(ASSETS/'templates'/f'{kind}.template.json'))


if __name__=='__main__':unittest.main(verbosity=2)
