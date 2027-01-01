#!/usr/bin/env python3
"""Check actual notebook package and first-publication rule at day boundaries."""
from argparse import ArgumentParser
from datetime import date
from pathlib import Path
import json
import hashlib
import html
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


# Normalized scholarly body and ordered hyperlink fingerprints from #141.
# The baseline removes only the 66 erroneous formatting asterisks and the
# staging-only reproduction-rights fragment in illustration link labels.
# These fixtures protect quotations, headings, note text and link targets.
MIRROR_BODY_FINGERPRINTS = {
    'carnet-communs-fr.html': (
        '31f97f6a016b613af202e244c0c31831e0253cba00f70118d9684dcbe80d0635',
        '13d0e7d381978a84254a4d8e802ee996fe43e5319cb97799b503d69b57f34a67',
    ),
    'carnet-communs.html': (
        '45bd0f7fb6be89893e571e7ce784ba07e18fd457790cdb2eb5a3114d844e4c66',
        'b4328c89d62b95821a3466b0259d75fa788ad124377d447382379901006ffae0',
    ),
    'carnet-glossaire-fr.html': (
        '0767d188ded8189d1b606ca0fec9c65f9a5c4ed23c5c69e358c177810c57077a',
        '1c48f0b389b1531241d9c34a66bfefb45b9e776d59606aacd59557c78d1a7960',
    ),
    'carnet-glossaire.html': (
        '9a01f57060933acf8b52edd868f35f2086cbdbc95aa2c8414faff50672ae056c',
        'b0cc013c1925641a0623941c45d9d94b03c5acb1b7852a2b3806f8b072fd7f90',
    ),
    'carnet-paris8-fr.html': (
        '79246c3b2ca6b7114d66dbe3cf1301ba4a171619aae89a6544e001961e6b1323',
        '1354bf272505f8927e3b70b4992497a66f0f5da61b3a0b1a69c030e02ffe6cd3',
    ),
    'carnet-paris8.html': (
        '6119d0d768b8b46bcdf58fafa52e033a4c85540c463743272c17d453841a7735',
        '7ff2f0aa689e9bb96265c7c620eaa20605fa6322ead49082751116c05a70b29a',
    ),
    'carnet-phil-h-fr.html': (
        '17aef8bffe7570363ba067a8ad4b16d3d83daf64a328ac7df1193456766788e2',
        '5933b30fcca3953fba2508b600b71a2521ba95f4a70f3fe9e3c2478e324f2959',
    ),
    'carnet-phil-h.html': (
        '4280a33139e9c5fe74a890f8a65ff2ba1592365e6c1a79e259d7122b354fcb36',
        'd8ee1a7594f1e1eedcdae22960ebae2180dfbeac32feafedec1979f53789e905',
    ),
    'carnet-presentation-fr.html': (
        'ff752e6174fb089daa50920fb118a02366dac56a9df7e0aab3bbe92256fcb081',
        'a6bc3f959838af57704474374c40ed614fe505cd55ea7a9bb29a563f938e2324',
    ),
    'carnet-presentation.html': (
        '155e5bca744d7a0662d6158203b9cf207b6c9aeaea754abb37e7e238891ac106',
        'cfa0c0f69822391dc61be4d637003d96d1e2a8724b4bce4a03de067bda1c6635',
    ),
}

def verify_mirror_rendering(root):
    for name,(expected_text,expected_links) in MIRROR_BODY_FINGERPRINTS.items():
        raw=(root/name).read_text()
        body=raw.split('<article class="prose">',1)[1].split('</article>',1)[0]
        text=' '.join(html.unescape(re.sub(r'<[^>]+>','',body)).split())
        links='\n'.join(re.findall('href="([^"]+)"',body))
        assert hashlib.sha256(text.encode()).hexdigest()==expected_text, name
        assert hashlib.sha256(links.encode()).hexdigest()==expected_links, name
        assert '*' not in text, name
        markdown=(root/'assets/MD/carnet'/name.replace('.html','.md')).read_text()
        for data in (raw,markdown):
            assert not re.search(r'(?:crédits? à confirmer|droits de reproduction à confirmer|credits? to be confirmed|reproduction rights to be confirmed)',data,re.I), name
    cap=re.search(r'<figcaption>(.*?)</figcaption>',(root/'carnet-communs.html').read_text(),re.S)
    assert cap and '*' not in cap[1] and cap[1].count('<em>')==2

def verify_package(root, private=False):
    verify_mirror_rendering(root)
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
        assert 'voir la publication originale chez Samouraï Coop' in (root/'carnet-paris8-fr.html').read_text()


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
