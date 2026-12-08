"""Optional OpenAI Image API adapter. No SDK dependency, no retries, no arbitrary host.

Native image tools can also be used by the host agent after a reserve-generation call.
Provider availability/model support requires a real account and has NOT been live-tested here.
"""
from __future__ import annotations

import base64
import json
import os
import tempfile
import uuid
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from .core import StudioError, digest, file_hash

BASE = 'https://api.openai.com/v1/images/'
MAX_RESPONSE = 80 * 1024 * 1024


def multipart(fields, references):
    boundary='sbs-'+uuid.uuid4().hex
    chunks=[]
    for key,value in fields.items():
        chunks.extend([f'--{boundary}\r\nContent-Disposition: form-data; name="{key}"\r\n\r\n{value}\r\n'.encode()])
    for i,path in enumerate(references):
        mime={'.png':'image/png','.jpg':'image/jpeg','.jpeg':'image/jpeg','.webp':'image/webp'}[path.suffix.lower()]
        chunks.append(f'--{boundary}\r\nContent-Disposition: form-data; name="image[]"; filename="reference-{i+1}{path.suffix}"\r\nContent-Type: {mime}\r\n\r\n'.encode())
        chunks.extend([path.read_bytes(),b'\r\n'])
    chunks.append(f'--{boundary}--\r\n'.encode())
    return b''.join(chunks),'multipart/form-data; boundary='+boundary


def request_image(api_key,model,prompt,size='auto',quality=None,references=()):
    fields={'model':model,'prompt':prompt,'n':1,'size':size,'output_format':'png'}
    if quality:fields['quality']=quality
    if references:
        payload,ctype=multipart(fields,references);endpoint='edits'
    else:
        payload=json.dumps(fields).encode();ctype='application/json';endpoint='generations'
    req=Request(BASE+endpoint,data=payload,headers={'Authorization':'Bearer '+api_key,'Content-Type':ctype},method='POST')
    try:
        with urlopen(req,timeout=180) as response:
            raw=response.read(MAX_RESPONSE+1)
        if len(raw)>MAX_RESPONSE:raise StudioError('Respons provider melebihi batas 80 MiB.')
        data=json.loads(raw)
        encoded=data['data'][0].get('b64_json')
        if not encoded:raise StudioError('Provider tidak mengembalikan b64_json. URL remote tidak diunduh otomatis; periksa model/adapter.')
        return base64.b64decode(encoded,validate=True),data.get('usage')
    except HTTPError as e:
        detail=''
        try:
            body=json.loads(e.read(8192));detail=str(body.get('error',{}).get('message',''))[:300]
        except Exception:
            pass
        detail=detail.replace(api_key,'[REDACTED]')
        raise StudioError(f'Provider HTTP {e.code}. {detail} Tidak ada retry otomatis; percobaan tetap dihitung.') from None
    except (URLError,TimeoutError) as e:
        raise StudioError('Jaringan/timeout provider. Biaya aktual belum diketahui; percobaan tetap dihitung. Periksa dashboard sebelum mengulang.') from None
    except (ValueError,KeyError,IndexError,TypeError) as e:
        raise StudioError('Format respons provider tidak sesuai. Periksa model dan dokumentasi API; jangan mengulang tanpa persetujuan.') from e


def generate_asset(studio,brand_id,job_id,post_id,prompt,estimated_usd,note,confirm_call,
                   model=None,size='auto',quality=None,reference_ids=(),allow_upload=False):
    key=os.environ.get('OPENAI_API_KEY')
    model=model or os.environ.get('OPENAI_IMAGE_MODEL')
    if not key:raise StudioError('OPENAI_API_KEY belum tersedia. Simpan sebagai environment variable, bukan di brand.json atau chat.')
    if not model or len(model)>120:raise StudioError('Tentukan --model atau OPENAI_IMAGE_MODEL berdasarkan akses akun dan dokumentasi terbaru; tidak ada model default tersembunyi.')
    if not 1<=len(prompt)<=20000:raise StudioError('Prompt harus 1–20000 karakter.')
    job=studio.get_job(brand_id,job_id);studio.require_approval(job,'copy')
    if post_id not in [p['id'] for p in job['copy']['posts']]:raise StudioError('Post ID tidak ditemukan.')
    if job['brief']['asset_mode'] not in ('generated','mixed'):
        raise StudioError('Brief tidak mengizinkan generasi. Revisi brief dan minta approval ulang.')
    if reference_ids and not allow_upload:
        raise StudioError('Mengirim aset ke provider perlu izin khusus. Minta consent lalu gunakan --allow-upload.')
    paths=[];reference_hashes=[]
    if len(reference_ids)>3:raise StudioError('Adapter membatasi maksimal 3 reference photo per panggilan.')
    for aid in reference_ids:
        meta,path=studio.asset_file(brand_id,aid,kind='photo',for_upload=True)
        if job['brand_snapshot']['profile']['constraints']['people_policy']=='no-identifiable-people' and meta['identifiable_people']:
            raise StudioError('Aturan brand melarang penggunaan identitas ini untuk generasi.')
        paths.append(path);reference_hashes.append(meta['sha256'])
    input_hash=studio.section_hash(job,'copy')
    call=studio.reserve_generation(brand_id,job_id,estimated_usd,'openai',note,confirm_call,post_id=post_id)
    work=studio.job_dir(brand_id,job_id)/'prompts';work.mkdir(exist_ok=True)
    (work/(call['id']+'.txt')).write_text(prompt,encoding='utf-8')
    try:
        image,usage=request_image(key,model,prompt,size,quality,paths)
        fd,temp=tempfile.mkstemp(suffix='.png',dir=work)
        try:
            with os.fdopen(fd,'wb') as f:f.write(image)
            meta=studio.add_asset(brand_id,temp,'photo','ai-generated',
                'AI-generated via configured provider; inspect product/identity/rights before use.',
                origin={'provider':'openai','model':model,'call_id':call['id'],'prompt_sha256':digest(prompt),
                        'reference_sha256':reference_hashes,'usage':usage,'input_hash':input_hash})
        finally:
            Path(temp).unlink(missing_ok=True)
        current=studio.get_job(brand_id,job_id)
        if studio.section_hash(current,'copy')!=input_hash:
            raise StudioError('Input berubah saat generasi berlangsung. Aset tersimpan tetapi tidak dipasang otomatis; review dan attach manual.')
        studio.attach(brand_id,job_id,post_id,meta['id'])
        studio.finish_generation(brand_id,job_id,call['id'],True,'Image imported: '+meta['id'])
        return meta
    except Exception as error:
        studio.finish_generation(brand_id,job_id,call['id'],False,type(error).__name__)
        raise
