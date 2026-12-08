#!/usr/bin/env python3
"""Reproduce two v2 style probes. All data/approvals are explicitly DEMO fixtures.

Stops BEFORE style approval and batch production. Does not call a paid provider.
Never point --vault at an existing brand vault: the script refuses overwrites.
"""
from pathlib import Path
import argparse,json,shutil,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'skills/social-brand-studio/scripts'))
from sbs.core import Studio,StudioError,read_json
from sbs.render import render_job
ACTOR='DEMO FIXTURE — NOT USER APPROVAL'
EVIDENCE='Synthetic fixture for reproducible examples; not a user design approval.'


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--vault',required=True);p.add_argument('--copy-previews',action='store_true')
    args=p.parse_args();studio=Studio(args.vault);results=[]
    for family in ('bold-neon','warm-editorial'):
        bid='reka-'+family+'-demo';job='style-calibration'
        if (studio.brand_dir(bid)/'brand.json').exists():raise StudioError('Refusing to overwrite an existing example brand. Use a fresh --vault.')
        data=ROOT/'examples/profiles'/family
        studio.save_brand(bid,read_json(data/'brand.json'),EVIDENCE,create=True);studio.approve_brand(bid,ACTOR,EVIDENCE)
        studio.create_job(bid,job,read_json(data/'brief.json'));studio.approve_job(bid,job,'brief',ACTOR,EVIDENCE)
        for section in ('direction','copy'):
            studio.set_section(bid,job,section,read_json(data/(section+'.json')),EVIDENCE);studio.approve_job(bid,job,section,ACTOR,EVIDENCE)
        asset=studio.add_asset(bid,ROOT/'examples/assets'/(family+'.jpg'),'photo','ai-generated',
            'AI-generated fictional adult, no intended real-person identity. Created 2026-12-08 as an original photographic layer; reference image used for mood only. Original uploaded feed images are not distributed.',False,False,
            origin={'mode':'native-image-tool','model':'host-selected; not exposed by tool','generated_at':'2026-12-08','fictional_people':True})
        studio.attach(bid,job,'p01',asset['id']);result=render_job(studio,bid,job,post_id='p01')
        result.update(family=family,stage=studio.phase(studio.get_job(bid,job)),user_style_approval=False,final_export=False)
        if args.copy_previews:
            dest=ROOT/'examples/calibration'/family;dest.mkdir(parents=True,exist_ok=True)
            for name in ('p01.png','p01.jpg','p01.svg','p01.layout.json','phone-preview.jpg','grid-preview.jpg','contact-sheet.jpg','manifest.json'):
                shutil.copyfile(Path(result['directory'])/name,dest/name)
            from PIL import Image
            from sbs.render import SRGB
            preview=ROOT/'skills/social-brand-studio/assets/style-profiles/previews'/(family+'.jpg')
            preview.parent.mkdir(parents=True,exist_ok=True)
            with Image.open(dest/'p01.jpg') as im:im.resize((540,720),Image.Resampling.LANCZOS).save(preview,'JPEG',quality=92,subsampling=0,icc_profile=SRGB)
        results.append(result)
    print(json.dumps(results,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
