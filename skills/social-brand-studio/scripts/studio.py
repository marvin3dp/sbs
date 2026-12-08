#!/usr/bin/env python3
"""Run with python /absolute/path/to/skill/scripts/studio.py --help."""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import platform
import shutil
import sys
from pathlib import Path

# Friendly diagnostics before importing optional runtime packages.
if __name__=='__main__':
    missing=[m for m in ('PIL','jsonschema','fontTools') if importlib.util.find_spec(m) is None]
    if missing:
        print('Dependency belum tersedia: '+', '.join(missing)+'\nInstall: python -m pip install -r '+str(Path(__file__).resolve().parents[1]/'requirements.txt'),file=sys.stderr)
        raise SystemExit(2)

from sbs.core import ASSETS, SKILL_DIR, Studio, StudioError, hex_contrast, read_json
from sbs.render import render_job
from sbs.provider import generate_asset


def output(data):
    print(json.dumps(data,ensure_ascii=False,indent=2))


def parser():
    p=argparse.ArgumentParser(description='Social Brand Studio — local-first, multi-brand, approval-gated.')
    p.add_argument('--vault',default=os.environ.get('SBS_VAULT',str(Path.cwd()/'brand-vault')),help='Data workspace, never the installed skill directory.')
    commands=p.add_subparsers(dest='command',required=True)
    commands.add_parser('doctor',help='Offline capability check; does not verify API access.')
    q=commands.add_parser('questions');q.add_argument('--scope',choices=['all','brand','job','approval'],default='all')
    t=commands.add_parser('template');t.add_argument('kind',choices=['brand','brief','direction','copy','review']);t.add_argument('--out',required=True)
    v=commands.add_parser('validate');v.add_argument('kind',choices=['brand','brief','direction','copy','review']);v.add_argument('--file',required=True)
    pal=commands.add_parser('palette',help='Candidate colors only; never modifies a brand.');pal.add_argument('--file',required=True);pal.add_argument('--colors',type=int,default=5)
    c=commands.add_parser('contrast');c.add_argument('--foreground',required=True);c.add_argument('--background',required=True)
    b=commands.add_parser('brand').add_subparsers(dest='action',required=True)
    b.add_parser('list')
    for name in ('show','create','update','approve'):
        s=b.add_parser(name);s.add_argument('--brand',required=True)
        if name in ('create','update'):
            s.add_argument('--file',required=True);s.add_argument('--reason',default='Initial onboarding' if name=='create' else None,required=name=='update')
        if name=='approve':approval_args(s)
    a=commands.add_parser('asset').add_subparsers(dest='action',required=True)
    s=a.add_parser('add');s.add_argument('--brand',required=True);s.add_argument('--file',required=True)
    s.add_argument('--kind',required=True,choices=['photo','logo','reference','font'])
    s.add_argument('--rights',required=True,choices=['owned','licensed','permission','ai-generated','style-only'])
    s.add_argument('--note',required=True);s.add_argument('--identifiable-people',action='store_true');s.add_argument('--identity-consent',action='store_true')
    j=commands.add_parser('job').add_subparsers(dest='action',required=True)
    for name in ('create','show','set','approve','attach','reserve-generation','finish-generation','render','export'):
        s=j.add_parser(name);job_args(s)
        if name=='create':s.add_argument('--file',required=True)
        if name=='set':s.add_argument('--section',required=True,choices=['brief','direction','copy']);s.add_argument('--file',required=True);s.add_argument('--reason',required=True)
        if name=='approve':s.add_argument('--phase',required=True,choices=['brief','direction','copy','style','final']);approval_args(s)
        if name=='attach':s.add_argument('--post',required=True);s.add_argument('--asset',required=True)
        if name=='render':s.add_argument('--post',help='Render one style probe before a multi-post batch.')
        if name=='reserve-generation':
            s.add_argument('--post',help='Required for multi-post generation; only the pilot is allowed before style approval.')
            s.add_argument('--kind',choices=['native','openai'],required=True);s.add_argument('--estimated-usd',required=True);s.add_argument('--note',required=True);s.add_argument('--confirm-call',action='store_true')
        if name=='finish-generation':
            s.add_argument('--call',required=True);s.add_argument('--success',action='store_true');s.add_argument('--detail',required=True)
    qa=commands.add_parser('qa').add_subparsers(dest='action',required=True)
    s=qa.add_parser('run');job_args(s)
    s=qa.add_parser('review');job_args(s);s.add_argument('--file',required=True);approval_args(s)
    g=commands.add_parser('generate',help='One paid provider call; explicit model and cost estimate required.');job_args(g)
    g.add_argument('--post',required=True);g.add_argument('--prompt-file',required=True);g.add_argument('--model')
    g.add_argument('--size',default='auto');g.add_argument('--quality');g.add_argument('--ref-asset',action='append',default=[])
    g.add_argument('--allow-upload',action='store_true');g.add_argument('--confirm-call',action='store_true')
    g.add_argument('--estimated-usd',required=True);g.add_argument('--note',required=True)
    return p


def job_args(p):
    p.add_argument('--brand',required=True);p.add_argument('--job',required=True)


def approval_args(p):
    p.add_argument('--by',required=True);p.add_argument('--evidence',required=True)


def main(argv=None):
    args=parser().parse_args(argv);studio=Studio(args.vault)
    try:
        cmd=args.command
        if cmd=='doctor':
            output({'python':platform.python_version(),'skill_dir':str(SKILL_DIR),'vault':str(studio.root),
                    'dependencies':{m:bool(importlib.util.find_spec(m)) for m in ('PIL','jsonschema','fontTools')},
                    'font_assets':all((ASSETS/'fonts'/f).is_file() for f in ('BarlowCondensed-Bold.ttf','Barlow-Regular.ttf','InstrumentSerif-Italic.ttf','Anton-Regular.ttf','Geist[wght].ttf')),
                    'openai_key_present':bool(os.environ.get('OPENAI_API_KEY')),'openai_model_configured':bool(os.environ.get('OPENAI_IMAGE_MODEL')),
                    'tesseract_available':bool(shutil.which('tesseract')),
                    'network_tested':False,'note':'No model, browser, OCR, or publishing capability is implied by installing a skill.'})
        elif cmd=='questions':
            bank=read_json(ASSETS/'onboarding.questions.json')
            if args.scope!='all':bank['questions']=[q for q in bank['questions'] if q['scope']==args.scope]
            output(bank)
        elif cmd=='template':
            target=Path(args.out).expanduser()
            if target.exists():raise StudioError('File output sudah ada; tidak akan ditimpa.')
            target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(ASSETS/'templates'/f'{args.kind}.template.json',target)
            output({'file':str(target.resolve()),'status':'template-only, not approved'})
        elif cmd=='validate':
            from sbs.core import validate
            validate(args.kind,read_json(args.file));output({'valid':True,'note':'Structural validation only, not approval/readiness.'})
        elif cmd=='palette':
            from PIL import Image,ImageOps
            if not 2<=args.colors<=10:raise StudioError('--colors harus 2–10.')
            with Image.open(args.file) as image:
                if image.width*image.height>40_000_000:raise StudioError('Gambar terlalu besar.')
                image=ImageOps.exif_transpose(image).convert('RGB');image.thumbnail((256,256))
                quant=image.quantize(colors=args.colors);palette=quant.getpalette()
                colors=sorted(quant.getcolors(),reverse=True)
                output({'candidates':['#%02X%02X%02X' % tuple(palette[i*3:i*3+3]) for count,i in colors],
                        'approved':False,'note':'Kandidat hasil kuantisasi, bukan identitas brand. Tanyakan pilihan pengguna dan cek kontras.'})
        elif cmd=='contrast':
            import re
            if not all(re.fullmatch(r'#[0-9a-fA-F]{6}',s) for s in (args.foreground,args.background)):raise StudioError('Warna harus #RRGGBB.')
            output({'ratio':round(hex_contrast(args.foreground,args.background),3),'note':'Contrast ratio of flat colors; not a guarantee for text on photography.'})
        elif cmd=='brand':
            if args.action=='list':output(studio.list_brands())
            elif args.action=='show':output(studio.get_brand(args.brand))
            elif args.action in ('create','update'):output(studio.save_brand(args.brand,read_json(args.file),args.reason,create=args.action=='create'))
            else:output(studio.approve_brand(args.brand,args.by,args.evidence))
        elif cmd=='asset':output(studio.add_asset(args.brand,args.file,args.kind,args.rights,args.note,args.identifiable_people,args.identity_consent))
        elif cmd=='job':
            a=args.action
            if a=='create':result=studio.create_job(args.brand,args.job,read_json(args.file))
            elif a=='show':
                result=studio.get_job(args.brand,args.job);result['computed_phase']=studio.phase(result)
            elif a=='set':result=studio.set_section(args.brand,args.job,args.section,read_json(args.file),args.reason)
            elif a=='approve':result=studio.approve_job(args.brand,args.job,args.phase,args.by,args.evidence)
            elif a=='attach':result=studio.attach(args.brand,args.job,args.post,args.asset)
            elif a=='reserve-generation':result=studio.reserve_generation(args.brand,args.job,args.estimated_usd,args.kind,args.note,args.confirm_call,post_id=args.post)
            elif a=='finish-generation':result=studio.finish_generation(args.brand,args.job,args.call,args.success,args.detail)
            elif a=='render':result=render_job(studio,args.brand,args.job,post_id=args.post)
            elif a=='export':result={'file':studio.export(args.brand,args.job)}
            output(result)
        elif cmd=='qa':
            output(studio.run_qa(args.brand,args.job) if args.action=='run' else studio.review_qa(args.brand,args.job,read_json(args.file),args.by,args.evidence))
        elif cmd=='generate':
            p=Path(args.prompt_file)
            if p.stat().st_size>100000:raise StudioError('File prompt terlalu besar.')
            output(generate_asset(studio,args.brand,args.job,args.post,p.read_text(encoding='utf-8'),args.estimated_usd,args.note,args.confirm_call,
                                  args.model,args.size,args.quality,args.ref_asset,args.allow_upload))
        return 0
    except (StudioError,OSError,ValueError,KeyError,TypeError) as e:
        print('ERROR: '+str(e),file=sys.stderr)
        return 2


if __name__=='__main__':
    raise SystemExit(main())
