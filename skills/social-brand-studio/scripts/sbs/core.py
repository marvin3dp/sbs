"""Validated, file-backed brand memory and bounded production state machine.

Approval records are audit evidence, NOT authentication or a multi-tenant security boundary.
The calling agent must obtain the user's actual consent before recording an approval.
"""
from __future__ import annotations

import contextlib
import hashlib
import json
import os
import re
import shutil
import tempfile
import uuid
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

from jsonschema import Draft202012Validator

SKILL_DIR = Path(__file__).resolve().parents[2]
ASSETS = SKILL_DIR / 'assets'
SLUG = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')
POST_ID = re.compile(r'^p[0-9]{2}$')
PHASES = ('brief', 'direction', 'copy')
WEIGHTS = {'brand_alignment': 25, 'brief_accuracy': 20, 'hierarchy_legibility': 20,
           'photo_craft': 15, 'feed_rhythm': 10, 'rights_accuracy': 10}
MAX_FILE = 50 * 1024 * 1024


class StudioError(Exception):
    """Actionable user-facing failure; no secret values should be included."""


def now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def slug(value):
    if not isinstance(value, str) or len(value) > 64 or not SLUG.fullmatch(value):
        raise StudioError('ID harus berupa slug a-z, 0-9, dan tanda hubung; maksimal 64 karakter.')
    return value


def canonical(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def digest(data):
    return hashlib.sha256(canonical(data)).hexdigest()


def file_hash(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def read_json(path):
    path = Path(path)
    try:
        if path.stat().st_size > 10 * 1024 * 1024:
            raise StudioError('JSON melebihi batas 10 MiB.')
        def reject_constant(value):
            raise ValueError('NaN/Infinity tidak diizinkan')
        return json.loads(path.read_text(encoding='utf-8'), parse_constant=reject_constant)
    except (OSError, ValueError) as e:
        raise StudioError(f'Tidak dapat membaca JSON {path.name}: {e}') from e


def atomic_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    content = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + '\n'
    fd, temp = tempfile.mkstemp(prefix='.write-', dir=path.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            f.write(content)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def within(path, root):
    path, root = Path(path).resolve(), Path(root).resolve()
    if not path.is_relative_to(root):
        raise StudioError('Path berada di luar workspace yang diizinkan.')
    return path


def validate(kind, data):
    sch = read_json(ASSETS / 'schemas' / f'{kind}.schema.json')
    errors = sorted(Draft202012Validator(sch).iter_errors(data), key=lambda e: str(list(e.path)))
    if errors:
        parts = ['.'.join(map(str, e.path)) + ': ' + e.message for e in errors[:8]]
        raise StudioError(f'{kind} tidak valid:\n- ' + '\n- '.join(parts))


def reject_placeholders(value):
    if isinstance(value, dict):
        for v in value.values():
            reject_placeholders(v)
    elif isinstance(value, list):
        for v in value:
            reject_placeholders(v)
    elif isinstance(value, str) and value.upper().startswith(('ISI ', 'TODO:', 'TBD:', 'PLACEHOLDER', 'BELUM DIREVIEW')):
        raise StudioError('Masih ada placeholder. Lengkapi jawaban atau copy sebelum approval.')


def approval(actor, evidence, fingerprint):
    if not actor or not actor.strip() or len(actor) > 100:
        raise StudioError('Isi --by dengan identitas/peran pemberi persetujuan, bukan secret.')
    if not evidence or len(evidence.strip()) < 8 or len(evidence) > 2000:
        raise StudioError('Isi --evidence dengan bukti singkat persetujuan aktual (8–2000 karakter).')
    return {'actor': actor.strip(), 'evidence': evidence.strip(), 'at': now(), 'fingerprint': fingerprint}


def hex_contrast(a, b):
    def lum(c):
        channels = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        channels = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in channels]
        return sum(x * w for x, w in zip(channels, (.2126, .7152, .0722)))
    x, y = sorted((lum(a), lum(b)))
    return (y + .05) / (x + .05)


class Studio:
    def __init__(self, root):
        self.root = Path(root).expanduser().resolve()

    def brand_dir(self, brand_id):
        return within(self.root / 'brands' / slug(brand_id), self.root)

    def job_dir(self, brand_id, job_id):
        return within(self.brand_dir(brand_id) / 'jobs' / slug(job_id), self.brand_dir(brand_id))

    @contextlib.contextmanager
    def lock(self, brand_id):
        directory = self.brand_dir(brand_id)
        directory.mkdir(parents=True, exist_ok=True)
        lock = within(directory / '.write.lock', directory)
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError as e:
            raise StudioError('Brand sedang ditulis proses lain. Jika proses crash, periksa lalu hapus .write.lock secara manual.') from e
        try:
            os.write(fd, str(os.getpid()).encode())
            os.close(fd)
            yield
        finally:
            lock.unlink(missing_ok=True)

    def list_brands(self):
        directory = self.root / 'brands'
        if not directory.exists():
            return []
        out = []
        for p in sorted(directory.iterdir()):
            if p.is_dir() and (p / 'brand.json').is_file():
                b = self.get_brand(p.name)
                out.append({'id': b['id'], 'name': b['profile']['name'], 'revision': b['revision'], 'status': b['status']})
        return out

    def get_brand(self, brand_id):
        b = read_json(self.brand_dir(brand_id) / 'brand.json')
        if b.get('id') != brand_id or digest(b['profile']) != b.get('profile_hash'):
            raise StudioError('Integritas profil brand berubah di luar workflow. Import sebagai revisi baru.')
        return b

    def save_brand(self, brand_id, profile, reason, create=False):
        validate('brand', profile)
        if profile['memory']['consent'] is not True:
            raise StudioError('Belum ada izin penyimpanan brand. Minta consent dulu; untuk sesi saja gunakan workspace sementara dengan izin.')
        with self.lock(brand_id):
            p = self.brand_dir(brand_id) / 'brand.json'
            if create and p.exists():
                raise StudioError('Brand ID sudah ada; gunakan brand update dengan alasan perubahan.')
            previous = self.get_brand(brand_id) if p.exists() else None
            if not create and previous is None:
                raise StudioError('Brand belum ada; gunakan brand create.')
            if not reason.strip():
                raise StudioError('Alasan perubahan wajib diisi.')
            revision = previous['revision'] + 1 if previous else 1
            b = {'schema_version': '1.0', 'id': brand_id, 'revision': revision, 'status': 'draft',
                 'profile': profile, 'profile_hash': digest(profile), 'approval': None,
                 'reason': reason, 'created_at': previous['created_at'] if previous else now(), 'updated_at': now()}
            history = self.brand_dir(brand_id) / 'history' / f'v{revision:04d}-draft.json'
            if history.exists():
                raise StudioError('Revisi history sudah ada; tidak akan ditimpa.')
            atomic_json(history, b)
            atomic_json(p, b)
            return b

    def approve_brand(self, brand_id, actor, evidence):
        with self.lock(brand_id):
            b = self.get_brand(brand_id)
            p = b['profile']
            validate('brand', p)
            reject_placeholders(p)
            required = [p[k] for k in ('name', 'industry', 'offering', 'positioning', 'audience', 'language')]
            required += list(p['visual']['palette'].values())
            required += [p['visual']['route'], p['visual']['signature'], p['voice']['caption_style'], p['voice']['cta_style']]
            if any(v is None or v == '' for v in required) or not p['voice']['traits'] or not p['content_pillars'] or not p['visual']['photo_mood']:
                raise StudioError('Brand belum lengkap: identitas, audiens, voice, palet 5 token, route, foto, dan pilar konten wajib dikonfirmasi.')
            if not p['memory']['consent'] or not p['visual']['typography']['license_confirmed']:
                raise StudioError('Consent penyimpanan dan konfirmasi lisensi font wajib disetujui.')
            if hex_contrast(p['visual']['palette']['text'], p['visual']['palette']['background']) < 4.5:
                raise StudioError('Token text/background belum mencapai target internal 4.5:1. Usulkan kombinasi aksesibel; jangan ubah warna diam-diam.')
            for token in (p['visual']['typography'][k] for k in ('display', 'body', 'serif')):
                if token.startswith('asset:'):
                    self.asset_file(brand_id, token[6:], kind='font')
            if p['visual']['logo_asset']:
                self.asset_file(brand_id, p['visual']['logo_asset'], kind='logo')
            if b['status'] == 'approved':
                raise StudioError('Revisi ini sudah disetujui. Perubahan harus menjadi revisi baru.')
            b['approval'] = approval(actor, evidence, b['profile_hash'])
            b['status'], b['updated_at'] = 'approved', now()
            hp = self.brand_dir(brand_id) / 'history' / f"v{b['revision']:04d}-approved.json"
            if hp.exists():
                raise StudioError('History approval sudah ada; tidak akan ditimpa.')
            atomic_json(hp, b)
            atomic_json(self.brand_dir(brand_id) / 'brand.json', b)
            return b

    def _registry(self, brand_id):
        self.get_brand(brand_id)
        p = self.brand_dir(brand_id) / 'assets' / 'index.json'
        return read_json(p) if p.exists() else {}

    def _add_asset(self, brand_id, path, kind, rights, note, identifiable=False, consent=False, origin=None):
        from PIL import Image
        if kind not in ('photo', 'reference', 'logo', 'font'):
            raise StudioError('Jenis aset tidak didukung.')
        if rights not in ('owned', 'licensed', 'permission', 'ai-generated', 'style-only'):
            raise StudioError('Status hak pakai wajib jelas.')
        if rights == 'style-only' and kind != 'reference':
            raise StudioError('Style-only hanya boleh menjadi reference, bukan bahan produksi.')
        if not note.strip():
            raise StudioError('Catatan sumber/lisensi atau provenance wajib diisi.')
        source = Path(path).expanduser().resolve()
        if not source.is_file() or not 0 < source.stat().st_size <= MAX_FILE:
            raise StudioError('Aset harus file lokal dengan ukuran 1 byte–50 MiB.')
        if kind == 'font':
            from fontTools.ttLib import TTFont
            if source.suffix.lower() not in ('.ttf', '.otf'):
                raise StudioError('Font harus TTF/OTF.')
            try:
                f = TTFont(source); f.close()
            except Exception as e:
                raise StudioError('File font tidak valid.') from e
            ext = source.suffix.lower()
        else:
            try:
                with Image.open(source) as image:
                    if image.width * image.height > 40_000_000:
                        raise StudioError('Gambar melebihi 40 megapiksel; resize sebelum import.')
                    ext = { 'JPEG': '.jpg', 'PNG': '.png', 'WEBP': '.webp' }.get(image.format)
                    if not ext:
                        raise StudioError('Gambar harus PNG, JPEG, atau WEBP; SVG mentah tidak dieksekusi.')
                    image.verify()
            except StudioError:
                raise
            except Exception as e:
                raise StudioError('Gambar tidak dapat divalidasi.') from e
        if identifiable and not consent and kind != 'reference':
            raise StudioError('Aset dengan orang yang dapat dikenali memerlukan konfirmasi consent.')
        reg = self._registry(brand_id)
        aid = 'asset-' + uuid.uuid4().hex[:12]
        target = self.brand_dir(brand_id) / 'assets' / (aid + ext)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        meta = {'id': aid, 'kind': kind, 'rights': rights, 'source_note': note,
                'identifiable_people': bool(identifiable), 'identity_consent': bool(consent),
                'origin': origin, 'file': target.relative_to(self.brand_dir(brand_id)).as_posix(),
                'sha256': file_hash(target), 'bytes': target.stat().st_size, 'created_at': now()}
        reg[aid] = meta
        atomic_json(self.brand_dir(brand_id) / 'assets' / 'index.json', reg)
        return meta

    def add_asset(self, brand_id, path, kind, rights, note, identifiable=False, consent=False, origin=None):
        with self.lock(brand_id):
            return self._add_asset(brand_id, path, kind, rights, note, identifiable, consent, origin)

    def asset_file(self, brand_id, asset_id, kind=None, for_upload=False):
        if not re.fullmatch(r'asset-[a-f0-9]{12}', str(asset_id)):
            raise StudioError('Asset ID tidak valid.')
        reg = self._registry(brand_id)
        if asset_id not in reg:
            raise StudioError('Aset tidak ditemukan di brand ini. Aset lintas brand tidak diizinkan otomatis.')
        meta = reg[asset_id]
        if kind and meta['kind'] != kind:
            raise StudioError(f'Aset harus berjenis {kind}.')
        if meta['rights'] == 'style-only' or meta['kind'] == 'reference':
            if kind != 'reference' or for_upload:
                raise StudioError('Referensi gaya tidak boleh dijadikan foto final atau diunggah sebagai bahan edit.')
        if meta['identifiable_people'] and not meta['identity_consent'] and kind != 'reference':
            raise StudioError('Consent identitas belum dikonfirmasi.')
        path = within(self.brand_dir(brand_id) / meta['file'], self.brand_dir(brand_id))
        if not path.is_file() or file_hash(path) != meta['sha256']:
            raise StudioError('Integritas aset gagal. Import ulang sebagai aset baru.')
        return meta, path

    def _verify_snapshot(self, job):
        b = job['brand_snapshot']
        fp = digest(b['profile'])
        if b['id'] != job['brand_id'] or b['status'] != 'approved' or b['profile_hash'] != fp or not b.get('approval') or b['approval']['fingerprint'] != fp:
            raise StudioError('Snapshot brand tidak valid atau belum disetujui.')

    def get_job(self, brand_id, job_id):
        j = read_json(self.job_dir(brand_id, job_id) / 'job.json')
        if j.get('id') != job_id or j.get('brand_id') != brand_id:
            raise StudioError('Identitas job tidak sesuai folder.')
        self._verify_snapshot(j)
        return j

    def _save_job(self, job):
        job['updated_at'] = now()
        atomic_json(self.job_dir(job['brand_id'], job['id']) / 'job.json', job)

    def create_job(self, brand_id, job_id, brief):
        slug(job_id); validate('brief', brief)
        with self.lock(brand_id):
            b = self.get_brand(brand_id)
            if b['status'] != 'approved' or not b.get('approval') or b['approval']['fingerprint'] != b['profile_hash']:
                raise StudioError('Brand harus disetujui sebelum membuat job produksi.')
            p = self.job_dir(brand_id, job_id) / 'job.json'
            if p.exists():
                raise StudioError('Job sudah ada. Gunakan job set atau ID baru.')
            j = {'schema_version': '1.0', 'id': job_id, 'brand_id': brand_id,
                 'brand_snapshot': b, 'revision': 1, 'created_at': now(), 'updated_at': now(),
                 'brief': brief, 'direction': None, 'copy': None, 'approvals': {},
                 'asset_bindings': {}, 'generation_ledger': [], 'style_probe': None, 'render': None, 'qa': None}
            self._save_job(j)
            return j

    def section_hash(self, job, phase):
        if phase not in PHASES:
            raise StudioError('Phase tidak dikenali.')
        data = {'brand': job['brand_snapshot']['profile_hash']}
        for p in PHASES[:PHASES.index(phase) + 1]:
            data[p] = job[p]
        return digest(data)

    def require_approval(self, job, phase):
        self._verify_snapshot(job)
        for p in PHASES[:PHASES.index(phase) + 1]:
            a = job['approvals'].get(p)
            if not a or a['fingerprint'] != self.section_hash(job, p):
                raise StudioError(f'Approval {p} belum ada atau sudah kedaluwarsa. Minta konfirmasi pengguna.')

    def _invalidate_render(self, job, clear_style=True):
        job['render'], job['qa'] = None, None
        job['approvals'].pop('final', None)
        if clear_style:
            job['style_probe'] = None
            job['approvals'].pop('style', None)

    def style_input_hash(self, job, post_id):
        return digest({'copy': self.section_hash(job, 'copy'), 'post_id': post_id,
                       'pilot_asset': job['asset_bindings'].get(post_id)})

    def verify_style_probe(self, job):
        self.require_approval(job, 'copy')
        probe = job.get('style_probe')
        if not probe or probe['input_hash'] != self.style_input_hash(job, probe['post_id']):
            raise StudioError('Buat style probe dari input yang disetujui terlebih dahulu: job render --post p01.')
        directory = within(self.job_dir(job['brand_id'], job['id']) / probe['directory'], self.job_dir(job['brand_id'], job['id']))
        manifest_path = directory / 'manifest.json'
        if not manifest_path.is_file() or file_hash(manifest_path) != probe['manifest_hash']:
            raise StudioError('Manifest style probe berubah. Buat ulang dan minta approval ulang.')
        manifest = read_json(manifest_path)
        if not manifest.get('automatic_checks') or not all(c['pass'] for c in manifest['automatic_checks']):
            raise StudioError('Style probe belum lolos pemeriksaan teknis. Tetap perlu penilaian visual setelah lolos.')
        for entry in manifest['files']:
            path = within(directory / entry['file'], directory)
            if not path.is_file() or file_hash(path) != entry['sha256']:
                raise StudioError('File style probe berubah/hilang. Jangan memakai approval lama.')
        return probe

    def require_style_approval(self, job):
        probe = self.verify_style_probe(job)
        fp = digest({'input': probe['input_hash'], 'manifest': probe['manifest_hash']})
        if job['approvals'].get('style', {}).get('fingerprint') != fp:
            raise StudioError('Style belum disetujui dari gambar aktual. Tampilkan pilot, minta persetujuan, lalu job approve --phase style. Dilarang lanjut batch.')
        return probe

    def set_section(self, brand_id, job_id, section, data, reason):
        if section not in PHASES:
            raise StudioError('Section hanya brief, direction, atau copy.')
        validate(section, data)
        if not reason.strip():
            raise StudioError('Alasan revisi wajib diisi.')
        with self.lock(brand_id):
            j = self.get_job(brand_id, job_id)
            if section == 'brief':
                used = len(j['generation_ledger'])
                reserved = sum(Decimal(str(x['estimated_usd'])) for x in j['generation_ledger'])
                if data['budget']['max_generation_calls'] < used or Decimal(str(data['budget']['max_estimated_usd'])) < reserved:
                    raise StudioError('Budget baru tidak boleh lebih kecil dari percobaan/estimasi yang sudah dicatat.')
            j['revision'] += 1
            atomic_json(self.job_dir(brand_id, job_id) / 'history' / f"before-r{j['revision']:04d}.json", j)
            j[section] = data
            for p in PHASES[PHASES.index(section):]:
                j['approvals'].pop(p, None)
            self._invalidate_render(j)
            j['last_revision_reason'] = reason
            self._save_job(j)
            return j

    def _validate_section_ready(self, j, phase):
        validate(phase, j[phase]); reject_placeholders(j[phase])
        brief = j['brief']
        if phase == 'brief':
            if brief.get('palette_override'):
                palette = dict(j['brand_snapshot']['profile']['visual']['palette'])
                palette.update(brief['palette_override'])
                if hex_contrast(palette['text'], palette['background']) < 4.5:
                    raise StudioError('Override campaign menghasilkan token text/background di bawah target kontras 4.5:1.')
            if brief['deliverable'] == 'single' and brief['count'] != 1:
                raise StudioError('Single post harus count=1.')
            if brief['deliverable'] == 'story' and brief['format'] != 'story-9x16':
                raise StudioError('Deliverable story memerlukan format story-9x16.')
            if brief['format'] == 'portrait-3x4' and brief['publish_method'] != 'manual':
                raise StudioError('Preset 3:4 dibatasi upload manual. Untuk scheduler/API gunakan 4:5 atau verifikasi lalu adaptasikan connector.')
            if brief['schedule']['publish_at'] and not brief['schedule']['timezone']:
                raise StudioError('Jadwal membutuhkan timezone eksplisit.')
        else:
            posts = j[phase]['posts']
            ids = [p['id'] for p in posts]
            expected = [f'p{i:02d}' for i in range(1, brief['count'] + 1)]
            if ids != expected:
                raise StudioError('Post ID harus berurutan p01..pNN dan jumlahnya sama dengan brief.')
            if phase == 'direction':
                for post in posts:
                    crop=post.get('detail_crop')
                    if crop and (crop[0]>=crop[2] or crop[1]>=crop[3]):
                        raise StudioError('detail_crop harus [left,top,right,bottom] yang berurutan pada koordinat 0..1.')
                alternatives = [a['id'] for a in j['direction']['alternatives']]
                if len(set(alternatives)) != len(alternatives) or j['direction']['selected_id'] not in alternatives:
                    raise StudioError('Pilih selected_id dari alternatif yang unik.')
                if brief['asset_mode'] == 'type-only' and any(p['layout'] in ('photo-headline', 'split-editorial', 'editorial-bold-photo', 'editorial-warm-collage', 'editorial-urban-emerald', 'editorial-kinetic-run', 'editorial-studio-ad', 'editorial-swiss-grid') for p in posts):
                    raise StudioError('Brief type-only tidak boleh memakai layout yang membutuhkan foto.')
            if phase == 'copy':
                for p, d in zip(posts, j['direction']['posts']):
                    if p.get('annotation') and d['layout'] != 'editorial-warm-collage':
                        raise StudioError('Annotation field saat ini hanya didukung editorial-warm-collage; jangan menyetujui copy yang tidak dirender.')
                    if any(i >= len(p['headline'].split('\n')) for i in p['emphasis_lines']):
                        raise StudioError('Indeks emphasis_lines melebihi baris headline eksplisit.')
                    if d['layout'] == 'list-card' and not p['list_items']:
                        raise StudioError('Layout list-card memerlukan list_items.')

    def approve_job(self, brand_id, job_id, phase, actor, evidence):
        with self.lock(brand_id):
            j = self.get_job(brand_id, job_id)
            if phase == 'style':
                probe = self.verify_style_probe(j)
                fp = digest({'input': probe['input_hash'], 'manifest': probe['manifest_hash']})
            elif phase == 'final':
                self.require_approval(j, 'copy')
                self.verify_render(j)
                if not self.qa_passed(j):
                    raise StudioError('QA otomatis dan review visual belum lulus.')
                fp = digest({'manifest': j['render']['manifest_hash'], 'qa': j['qa']})
            else:
                if phase not in PHASES:
                    raise StudioError('Phase harus brief, direction, copy, style, atau final.')
                if phase != 'brief':
                    self.require_approval(j, PHASES[PHASES.index(phase) - 1])
                self._validate_section_ready(j, phase)
                fp = self.section_hash(j, phase)
            j['approvals'][phase] = approval(actor, evidence, fp)
            self._save_job(j)
            return j

    def phase(self, job):
        try:
            self.require_approval(job, 'copy')
        except StudioError:
            for phase in reversed(PHASES):
                try:
                    self.require_approval(job, phase)
                    return phase.upper() + '_APPROVED'
                except StudioError:
                    pass
            return 'DRAFT'
        if not job['render']:
            if job.get('style_probe'):
                try:
                    self.verify_style_probe(job)
                except StudioError:
                    return 'STYLE_PROBE_NEEDS_FIX'
                try:
                    self.require_style_approval(job)
                    return 'STYLE_APPROVED'
                except StudioError:
                    return 'STYLE_PROBE_READY'
            return 'COPY_APPROVED'
        if self.qa_passed(job):
            fp = digest({'manifest': job['render']['manifest_hash'], 'qa': job['qa']})
            if job['approvals'].get('final', {}).get('fingerprint') == fp:
                return 'FINAL_APPROVED'
            return 'QA_PASSED'
        return 'RENDERED'

    def attach(self, brand_id, job_id, post_id, asset_id):
        with self.lock(brand_id):
            j = self.get_job(brand_id, job_id)
            self.require_approval(j, 'copy')
            if post_id not in [p['id'] for p in j['copy']['posts']]:
                raise StudioError('Post ID tidak terdapat pada copy yang disetujui.')
            self.asset_file(brand_id, asset_id, kind='photo')
            j['asset_bindings'][post_id] = asset_id
            clear_style = not j.get('style_probe') or j['style_probe']['post_id'] == post_id
            self._invalidate_render(j, clear_style=clear_style)
            self._save_job(j)
            return j

    def reserve_generation(self, brand_id, job_id, estimated_usd, kind, note, confirmed, post_id=None):
        if not confirmed:
            raise StudioError('Minta persetujuan penggunaan tool/biaya lalu tambahkan --confirm-call.')
        try:
            amount = Decimal(str(estimated_usd))
        except Exception as e:
            raise StudioError('Estimasi USD tidak valid.') from e
        if not amount.is_finite() or amount < 0 or (kind == 'openai' and amount <= 0):
            raise StudioError('Estimasi harus non-negatif; API berbayar membutuhkan estimasi positif.')
        if kind not in ('native', 'openai') or not note.strip():
            raise StudioError('Jenis tool dan catatan persetujuan panggilan wajib diisi.')
        with self.lock(brand_id):
            j = self.get_job(brand_id, job_id); self.require_approval(j, 'copy')
            if j['brief']['asset_mode'] not in ('generated', 'mixed'):
                raise StudioError('Brief tidak mengizinkan generasi gambar; ubah asset_mode dengan approval ulang.')
            if j['brief']['count'] > 1:
                ids = [p['id'] for p in j['copy']['posts']]
                if post_id not in ids:
                    raise StudioError('Untuk multi-post, reservation harus menyebut --post agar batch tidak berjalan sebelum style approval.')
                pilot = j['style_probe']['post_id'] if j.get('style_probe') else ids[0]
                if post_id != pilot:
                    self.require_style_approval(j)
            budget, ledger = j['brief']['budget'], j['generation_ledger']
            if len(ledger) >= budget['max_generation_calls']:
                raise StudioError('Batas percobaan gambar sudah tercapai. Gagal/timeout tetap menghabiskan satu percobaan.')
            total = sum(Decimal(str(x['estimated_usd'])) for x in ledger)
            if total + amount > Decimal(str(budget['max_estimated_usd'])):
                raise StudioError('Batas estimasi USD terlampaui. Revisi budget dan minta approval ulang.')
            call = {'id': 'call-' + uuid.uuid4().hex[:12], 'kind': kind, 'estimated_usd': str(amount),
                    'note': note, 'status': 'reserved', 'created_at': now()}
            ledger.append(call)
            self._save_job(j)
            return call

    def finish_generation(self, brand_id, job_id, call_id, success, detail):
        with self.lock(brand_id):
            j = self.get_job(brand_id, job_id)
            call = next((c for c in j['generation_ledger'] if c['id'] == call_id), None)
            if not call:
                raise StudioError('Reservation tidak ditemukan.')
            if call['status'] != 'reserved':
                raise StudioError('Reservation sudah diselesaikan; tidak boleh dipakai ulang.')
            call.update(status='succeeded' if success else 'failed', detail=detail[:500], finished_at=now())
            self._save_job(j)
            return call

    def verify_render(self, job):
        self.require_approval(job, 'copy')
        r = job.get('render')
        if job['brief']['count'] > 1:
            self.require_style_approval(job)
        expected = digest({'copy': self.section_hash(job, 'copy'), 'assets': job['asset_bindings']})
        if not r or r['input_hash'] != expected:
            raise StudioError('Render tidak ada atau tidak cocok dengan input terbaru.')
        directory = within(self.job_dir(job['brand_id'], job['id']) / r['directory'], self.job_dir(job['brand_id'], job['id']))
        mp = directory / 'manifest.json'
        if not mp.is_file() or file_hash(mp) != r['manifest_hash']:
            raise StudioError('Manifest render berubah. Render ulang dan review ulang.')
        manifest = read_json(mp)
        for f in manifest['files']:
            p = within(directory / f['file'], directory)
            if not p.is_file() or file_hash(p) != f['sha256']:
                raise StudioError(f"Output berubah/hilang: {f['file']}. Render ulang.")
        return directory, manifest

    def run_qa(self, brand_id, job_id):
        with self.lock(brand_id):
            j = self.get_job(brand_id, job_id)
            directory, manifest = self.verify_render(j)
            checks = manifest['automatic_checks']
            passed = bool(checks) and all(c['pass'] for c in checks)
            j['qa'] = {'manifest_hash': j['render']['manifest_hash'], 'automatic': {'at': now(), 'passed': passed, 'checks': checks}, 'review': None}
            j['approvals'].pop('final', None)
            self._save_job(j)
            return j['qa']

    def review_qa(self, brand_id, job_id, review, actor, evidence):
        validate('review', review); reject_placeholders(review)
        with self.lock(brand_id):
            j = self.get_job(brand_id, job_id); self.verify_render(j)
            q = j.get('qa')
            if not q or q['manifest_hash'] != j['render']['manifest_hash'] or not q['automatic']['passed']:
                raise StudioError('Jalankan QA otomatis dan perbaiki kegagalan terlebih dahulu.')
            total = sum(Decimal(review['scores'][m]) * Decimal(w) / 5 for m, w in WEIGHTS.items())
            critical = ('spelling_and_copy', 'brand_consistency', 'rights_and_consent', 'alt_text_accuracy', 'verified_claims')
            passed = total >= 85 and min(review['scores'].values()) >= 3 and not review['hard_failures']
            passed = passed and all(v != 'fail' for v in review['checks'].values()) and all(review['checks'][c] == 'pass' for c in critical)
            a = approval(actor, evidence, digest({'manifest': q['manifest_hash'], 'review': review}))
            q['review'] = {'data': review, 'score': float(total), 'passed': bool(passed), 'record': a}
            j['approvals'].pop('final', None)
            self._save_job(j)
            return q

    def qa_passed(self, job):
        q = job.get('qa')
        if not q or not job.get('render') or q['manifest_hash'] != job['render']['manifest_hash']:
            return False
        r = q.get('review')
        if not q.get('automatic', {}).get('passed') or not r or not r.get('passed'):
            return False
        return r['record']['fingerprint'] == digest({'manifest': q['manifest_hash'], 'review': r['data']})

    def export(self, brand_id, job_id):
        import zipfile
        with self.lock(brand_id):
            j = self.get_job(brand_id, job_id)
            directory, manifest = self.verify_render(j)
            fp = digest({'manifest': j['render']['manifest_hash'], 'qa': j['qa']})
            if not self.qa_passed(j) or j['approvals'].get('final', {}).get('fingerprint') != fp:
                raise StudioError('Ekspor final membutuhkan QA lulus dan persetujuan visual aktual dari pengguna.')
            out = self.job_dir(brand_id, job_id) / 'deliveries'
            out.mkdir(exist_ok=True)
            captions = []
            for p in j['copy']['posts']:
                captions.append(f"## {p['id']}\n\n{p['caption']}\n\n**Alt text:** {p['alt_text']}\n")
            (directory / 'captions.md').write_text('\n'.join(captions), encoding='utf-8')
            atomic_json(directory / 'production-snapshot.json', {'brand': j['brand_snapshot'], 'brief': j['brief'], 'direction': j['direction'], 'copy': j['copy'], 'qa': j['qa'], 'approvals': j['approvals']})
            # Only known delivery files are exported; never sweep arbitrary local files.
            names = sorted({f['file'] for f in manifest['files']} | {'manifest.json', 'captions.md', 'production-snapshot.json'})
            atomic_json(directory / 'delivery-manifest.json', {'schema_version': '1.0', 'created_at': now(),
                'files': [{'file': n, 'sha256': file_hash(directory / n)} for n in names]})
            names.append('delivery-manifest.json')
            target = out / f"{brand_id}-{job_id}-{Path(j['render']['directory']).name}-{uuid.uuid4().hex[:6]}.zip"
            with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as z:
                for name in names:
                    z.write(directory / name, name)
            j['last_export'] = {'at': now(), 'file': target.relative_to(self.job_dir(brand_id, job_id)).as_posix(), 'sha256': file_hash(target)}
            self._save_job(j)
            return str(target)
