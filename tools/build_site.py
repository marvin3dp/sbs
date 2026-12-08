#!/usr/bin/env python3
"""Build an allowlisted, bilingual GitHub Pages artifact. Standard library only.

No source directories, tests, vaults, uploads, credentials, or runtime state are
copied to the website. Prepared media is hash-checked before any output is made.
"""
from pathlib import Path
import argparse
import hashlib
import json
import shutil
import sys
import tempfile
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_guide as guide

ROOT = Path(__file__).resolve().parents[1]


def validated_public_assets():
    manifest = json.loads((ROOT / 'assets/web/manifest.json').read_text())
    expected = {'assets/brand/' + name for name in ['favicon.svg', 'sbs-lockup-light.svg', 'sbs-lockup-dark.svg']}
    expected |= {'assets/web/fonts/' + name for name in ['Anton-Regular.woff2', 'Geist-Variable.woff2', 'InstrumentSerif-Italic.woff2']}
    expected |= {'assets/readme/study-index.jpg'}
    expected |= {'assets/readme/cover-' + locale + '-' + theme + '.jpg' for locale in ['en-US', 'id-ID'] for theme in ['light', 'dark']}
    expected |= {'assets/social/og-' + locale + '.jpg' for locale in ['en-US', 'id-ID']}
    expected |= {'assets/web/prints/' + family + '-' + str(i).zfill(2) + '-' + str(size) + '.jpg' for family in ['bold', 'warm'] for i in range(1, 6) for size in [320, 640]}
    if manifest.get('version') != 1:
        raise ValueError('Unknown public media manifest version')
    seen = set()
    for item in manifest['files']:
        relative = item['path']
        if relative not in expected or relative.startswith('/') or '..' in Path(relative).parts or relative in seen:
            raise ValueError('Unsafe or duplicate public asset path')
        path = ROOT / relative
        try:
            path.resolve().relative_to((ROOT / 'assets').resolve())
        except ValueError as exc:
            raise ValueError('Public asset escapes assets directory') from exc
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != item['sha256']:
            raise ValueError('Prepared public asset changed: ' + relative)
        seen.add(relative)
    if seen != expected:
        raise ValueError('Missing prepared public assets')
    return manifest


def build_site(output=None):
    output = Path(output) if output is not None else ROOT / '_site'
    if output.is_symlink() or output.resolve() in [ROOT.resolve(), ROOT.parent.resolve(), Path('/').resolve()]:
        raise ValueError('Refusing unsafe publication destination')
    marker = '.sbs-generated-site'
    if output.exists() and not output.is_dir():
        raise ValueError('Publication destination must be a directory')
    if output.exists() and any(output.iterdir()) and not (output / marker).is_file():
        raise ValueError('Refusing to replace a non-generated directory')
    media_manifest = validated_public_assets()
    config, _, _ = guide.load_publication()
    works = guide.archive_data()
    with tempfile.TemporaryDirectory(prefix='.sbs-site-build-', dir=ROOT) as tmp:
        stage = Path(tmp)
        (stage / 'id').mkdir()
        (stage / 'index.html').write_text(guide.render_page('en-US', 'web'))
        (stage / 'id/index.html').write_text(guide.render_page('id-ID', 'web'))
        (stage / 'MULAI-DI-SINI.html').write_text(guide.render_page('id-ID', 'portable'))
        for item in media_manifest['files']:
            source = ROOT / item['path']
            relative = Path(item['path'])
            if relative.parts[1] in ['brand', 'social']:
                target = stage / relative
            elif relative.parts[:3] == ('assets', 'web', 'prints'):
                target = stage / 'assets/prints' / relative.name
            else:
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
        (stage / 'assets/fonts').mkdir()
        for name in ['Anton-Regular.woff2', 'Geist-Variable.woff2', 'InstrumentSerif-Italic.woff2']:
            shutil.copyfile(ROOT / 'assets/web/fonts' / name, stage / 'assets/fonts' / name)
        for name in ['anton-OFL.txt', 'geist-OFL.txt', 'instrumentserif-OFL.txt']:
            shutil.copyfile(guide.SKILL / 'assets/fonts' / name, stage / 'assets/fonts' / name)
        for work in works:
            shutil.copyfile(guide.checked_asset(work['poster']), stage / 'assets/prints' / (work['id'] + '-1080.jpg'))
        urls = [config['base_url'], config['base_url'] + 'id/']
        (stage / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join('  <url><loc>' + escape(url) + '</loc><lastmod>' + config['release_date'] + '</lastmod></url>\n' for url in urls) + '</urlset>\n')
        (stage / 'robots.txt').write_text('# For a GitHub project site, the origin-root robots.txt remains authoritative.\nUser-agent: *\nAllow: /\n\nSitemap: ' + config['base_url'] + 'sitemap.xml\n')
        base = config['base_url']
        (stage / '404.html').write_text('''<!doctype html><html lang="en-US"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,follow"><title>Page not found — SBS</title><style>*{box-sizing:border-box}body{margin:0;background:#F4F3EC;color:#10110F;font-family:system-ui,sans-serif;padding:8vw;min-height:100dvh;display:grid;align-content:center}b{font-size:24px}h1{font-size:clamp(72px,20vw,240px);line-height:1;margin:32px 0}p{max-width:560px;line-height:1.7}nav{display:flex;flex-wrap:wrap;gap:24px;margin-top:24px}a{color:inherit;text-underline-offset:6px;padding:12px 0}</style><b>SBS / SOCIAL BRAND STUDIO</b><h1>404.</h1><p>This print is not in the archive. Start again with the studio.</p><p lang="id-ID">Halaman ini belum ada di arsip. Kembali ke studio untuk memulai.</p><nav aria-label="Return to the studio"><a lang="en-US" href="''' + base + '''">English</a><a lang="id-ID" href="''' + base + '''id/">Bahasa Indonesia</a></nav></html>''')
        (stage / '.nojekyll').write_text('')
        (stage / marker).write_text('SBS generated Pages artifact. No private or source directories.\n')
        files = {p.relative_to(stage).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(stage.rglob('*')) if p.is_file()}
        (stage / 'build-manifest.json').write_text(json.dumps({'landing_version': config['landing_version'], 'locales': ['en-US', 'id-ID'], 'files': files}, indent=2) + '\n')
        if output.exists():
            shutil.rmtree(output)
        output.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(stage, output)
    print('GitHub Pages artifact:', output, '/', len(files) + 1, 'files / English + Bahasa Indonesia')
    for path in ['index.html', 'id/index.html', 'MULAI-DI-SINI.html']:
        print(path, (output / path).stat().st_size, 'bytes')
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / '_site')
    args = parser.parse_args()
    build_site(args.output)


if __name__ == '__main__':
    main()
