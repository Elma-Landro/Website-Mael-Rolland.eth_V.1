#!/usr/bin/env python3
"""Check actual notebook package and first-publication rule at day boundaries."""
from argparse import ArgumentParser
from datetime import date
from pathlib import Path
import json
import re
import shutil
import sys
import tempfile
from xml.etree import ElementTree as ET

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from build_carnet import SOURCE, apply_carnet, mirror_not_before, load_catalog, mirror_allowed, today_paris
from build_vitrine import BASE


def asserts_withheld(root, slug):
    assert not list(root.glob(f'carnet-{slug}*.html'))
    assert not list(root.glob(f'assets/MD/carnet/carnet-{slug}*.md'))
    assert not list(root.glob(f'assets/img/carnet/{slug}*'))
    for fname in ('sitemap.xml','llms.txt','SHA256SUMS'):
        f=root/fname
        if f.exists(): assert f'carnet-{slug}' not in f.read_text(), f
    for name in ('carnet.html','carnet-fr.html'):
        raw=(root/name).read_text()
        assert f'href="carnet-{slug}' not in raw
        assert f'assets/img/carnet/{slug}' not in raw


def verify_package(root, private=False):
    records=load_catalog(SOURCE)
    pages=set(root.glob('carnet*.html'))
    assert {root/'carnet.html', root/'carnet-fr.html'}<=pages
    assert not (root/'assets/MD/carnet-source').exists()
    for item in records:
        slug=item['slug']
        if not mirror_allowed(item,today_paris()):
            asserts_withheld(root,slug)
        for lang,suffix in [('fr','-fr'),('en','')]:
            index=(root/f'carnet{suffix}.html').read_text()
            assert item[lang]['original'] in index
            assert 'Samouraï Coop' in index
            assert f'about/mael-rolland/' in index
    for page in pages:
        raw=page.read_text()
        assert 'src="carnet-theme.js"' in raw
        assert 'legal' in raw
        if private:
            assert 'noindex, nofollow, noarchive, nosnippet' in raw
            assert 'rel="canonical"' not in raw
        else:
            assert 'name="robots" content="index, follow"' in raw
            assert len(re.findall(r'rel="alternate" hreflang=',raw))==2
    for suffix in ('','-fr'):
        for page in ('index','talks'):
            assert f'href="carnet{suffix}.html"' in (root/f'{page}{suffix}.html').read_text()
    expected_images={image for item in records if mirror_allowed(item,today_paris()) for image in item['images']}
    assert {f.name for f in (root/'assets/img/carnet').glob('*')}==expected_images
    if 'paris8.png' not in expected_images and (root/'carnet-paris8-fr.html').exists():
        assert 'droits de reproduction à confirmer' in (root/'carnet-paris8-fr.html').read_text()


def mock_site(root):
    root.mkdir()
    for suffix in ('','-fr'):
        home=f'<html><head></head><body><div class="tooltip-container">\n                    <a href="talks{suffix}.html" class="pixel-button button-talks">Publications</a></div></body></html>'
        (root/f'index{suffix}.html').write_text(home)
        (root/f'talks{suffix}.html').write_text('<html><head></head><body><section class="content-section"></section></body></html>')
        (root/f'legal{suffix}.html').write_text('<html><head></head><body></body></html>')
    for name in ('plan-du-site.html','sitemap.html'):
        (root/name).write_text('<html><head></head><body><main></main></body></html>')
    (root/'favicon_32x32.png').touch()
    (root/'sitemap.xml').write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"/>')
    (root/'llms.txt').write_text('# Maël Rolland\n')


def boundary(private_fixture):
    assert mirror_not_before('2026-12-04')==date(2027,1,4)
    assert mirror_not_before('2026-01-31')==date(2026,2,28)
    assert mirror_not_before('2028-01-31')==date(2028,2,29)
    with tempfile.TemporaryDirectory() as work:
        temp=Path(work)
        source=temp/'source';shutil.copytree(SOURCE,source)
        catalog=json.loads((source/'catalog.json').read_text())
        bau=next(item for item in catalog['articles'] if item['slug']=='bauwens')
        # Date alone must not publish a non-selected source.
        bau['mirror_source']=False
        (source/'catalog.json').write_text(json.dumps(catalog,ensure_ascii=False))
        candidate=temp/'no-selection';mock_site(candidate)
        apply_carnet(candidate,set(),set(),BASE,False,source=source,as_of=date(2027,1,4))
        asserts_withheld(candidate,'bauwens')
        bau['mirror_source']=True
        bau['images']=['bauwens.jpg','bauwens-thumb.webp']
        (source/'catalog.json').write_text(json.dumps(catalog,ensure_ascii=False))
        for lang,suffix in [('fr','-fr'),('en','')]:
            fname=f'carnet-bauwens{suffix}'
            if private_fixture:
                shutil.copyfile(private_fixture/f'{fname}.html',source/f'{fname}.html')
                shutil.copyfile(private_fixture/f'assets/MD/carnet/{fname}.md',source/f'{fname}.md')
            else:
                url=bau[lang]['original']
                (source/f'{fname}.html').write_text(f'<html><head></head><body><a href="{url}">Original</a><p class="mirror-note" data-mirror-not-before="2027-01-04">Fixture only</p><p>TEST-MIRROR-BODY</p></body></html>')
                (source/f'{fname}.md').write_text('TEST-MIRROR-BODY')
        for image in bau['images']:
            path=source/'images'/image
            if private_fixture: shutil.copyfile(private_fixture/'assets/img/carnet'/image,path)
            else: path.write_bytes(b'TEST-IMAGE-BYTES')
        before=temp/'before';mock_site(before)
        apply_carnet(before,set(),set(),BASE,False,source=source,as_of=date(2027,1,3))
        asserts_withheld(before,'bauwens')
        # Confirm actual selected fixture bytes are absent, even if an attacker guesses filenames.
        for fixture in (source/'carnet-bauwens.html',source/'images/bauwens.jpg'):
            unwanted=fixture.read_bytes()
            assert all(p.read_bytes()!=unwanted for p in before.rglob('*') if p.is_file())
        after=temp/'after';mock_site(after)
        apply_carnet(after,set(),set(),BASE,False,source=source,as_of=date(2027,1,4))
        for suffix in ('','-fr'):
            name=f'carnet-bauwens{suffix}'
            assert (after/f'{name}.html').exists()
            assert (after/f'assets/MD/carnet/{name}.md').read_bytes()==(source/f'{name}.md').read_bytes()
            assert f'{BASE}/{name}.html' in (after/'sitemap.xml').read_text()
            assert f'({name}.html)' in (after/'llms.txt').read_text()
        assert (after/'assets/img/carnet/bauwens.jpg').read_bytes()==(source/'images/bauwens.jpg').read_bytes()
        asserts_withheld(after,'institutional')
        # All fixture outputs are temporary and never uploaded/published.


if __name__=='__main__':
    parser=ArgumentParser();parser.add_argument('public',type=Path);parser.add_argument('private',type=Path);parser.add_argument('--private-fixture-dir',type=Path)
    a=parser.parse_args();verify_package(a.public);verify_package(a.private,True);boundary(a.private_fixture_dir)
    print('Carnet OK: original attribution, first-publication month gate, no premature local body/image/discovery, private noindex, no unconfirmed historic artwork.')
