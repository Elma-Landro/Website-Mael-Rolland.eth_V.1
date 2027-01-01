#!/usr/bin/env python3
"""Assemble the notebook from explicitly selected bilingual mirror sources.

Calendar-month eligibility uses the first publication date in Europe/Paris.
An eligible date is necessary but not a publication decision: mirror_source
must also be explicitly true and all reviewed source files must be present.
No content is fetched, and no deployment is performed by this module.
"""
from calendar import monthrange
from datetime import date, datetime
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET
from zoneinfo import ZoneInfo

from vitrine_discovery import update_head, NS, XHTML

SOURCE = Path(__file__).resolve().parents[1] / 'assets/MD/carnet-source'


def mirror_not_before(published):
    day = date.fromisoformat(published)
    year = day.year + (day.month == 12)
    month = day.month % 12 + 1
    return date(year, month, min(day.day, monthrange(year, month)[1]))


def today_paris():
    return datetime.now(ZoneInfo('Europe/Paris')).date()


def mirror_allowed(record, as_of):
    return (record['kind'] == 'article' and record['mirror_source'] is True
            and as_of >= mirror_not_before(record['published']))


def page_name(slug, lang):
    return f'carnet-{slug}' + ('-fr' if lang == 'fr' else '') + '.html'


def text_name(slug, lang):
    return 'assets/MD/carnet/' + page_name(slug, lang).removesuffix('.html') + '.md'


def date_label(value, fr):
    if fr:
        months = ('janvier février mars avril mai juin juillet août septembre octobre novembre décembre').split()
        return f'{value.day} {months[value.month-1]} {value.year}'
    months = ("January February March April May June July August September October November December").split()
    return f'{value.day} {months[value.month-1]} {value.year}'


def load_catalog(source):
    catalog = json.loads((source / 'catalog.json').read_text())
    if catalog['schema'] != 1:
        raise ValueError('Unknown notebook catalog schema')
    records = catalog['articles']
    seen = set()
    for record in records:
        slug = record['slug']
        if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', slug) or slug in seen:
            raise ValueError(f'Invalid or repeated notebook slug: {slug}')
        seen.add(slug)
        mirror_not_before(record['published'])
        if record['kind'] not in ('article', 'institutional') or type(record['mirror_source']) is not bool:
            raise ValueError(f'Invalid notebook policy: {slug}')
        if record['kind'] == 'institutional' and record['mirror_source']:
            raise ValueError('Institutional announcement must link to the original only')
        for image in record['images']:
            if not re.fullmatch(re.escape(slug) + r'(?:-[a-z0-9-]+)?\.(?:png|webp|jpe?g)', image):
                raise ValueError(f'Unexpected image {image}')
        for lang in ('fr', 'en'):
            entry = record[lang]
            url = urlsplit(entry['original'])
            if url.scheme != 'https' or url.hostname != 'www.samourai.world' or not url.path.startswith('/fr/blog/' if lang == 'fr' else '/blog/'):
                raise ValueError(f'Unexpected original URL {slug}/{lang}')
    return records


def render_card(record, lang, as_of):
    fr = lang == 'fr'
    entry = record[lang]
    local = mirror_allowed(record, as_of)
    url = escape(entry['original'], quote=True)
    href = page_name(record['slug'], lang) if local else url
    cover = '<div class="institutional-art" aria-hidden="true">SC</div>'
    thumbnail = record['slug'] + '-thumb.webp'
    if local and thumbnail in record['images']:
        cover = f'<img src="assets/img/carnet/{thumbnail}" alt="" loading="lazy" decoding="async">'
    if record['kind'] == 'institutional':
        kind = 'Annonce institutionnelle' if fr else 'Institutional announcement'
        note = ''
    else:
        kind = 'Billet de recherche' if fr else 'Research post'
        if as_of < mirror_not_before(record['published']):
            when = date_label(mirror_not_before(record['published']), fr)
            note = (f'<br><span class="mirror-note">Miroir à partir du {when}</span>' if fr else f'<br><span class="mirror-note">Mirror from {when}</span>')
        else:
            note = ''
    primary = (f'<a href="{href}">Lire le billet →</a> · ' if fr else f'<a href="{href}">Read the post →</a> · ') if local else ''
    original_label = ('Original chez Samouraï Coop' if fr else 'Original at Samouraï Coop') if local else ('Lire chez Samouraï Coop →' if fr else 'Read at Samouraï Coop →')
    return (f'<article class="card"><a class="cover" href="{href}" tabindex="-1" aria-hidden="true">{cover}</a>'
            f'<div class="cardtext"><p class="eyebrow">{kind} · <span class="coop-badge">Samouraï Coop</span> · '
            f'<time datetime="{record["published"]}">{escape(entry["date_label"])}</time>{note}</p>'
            f'<h2><a href="{href}">{escape(entry["title"])}</a></h2><p>{escape(entry["summary"])}</p>'
            f'<div class="cardlinks">{primary}<a href="{url}" rel="noopener noreferrer">{original_label}</a></div></div></article>')


def add_nav(target):
    for suffix in ('', '-fr'):
        fr = bool(suffix)
        label = 'Carnet de recherche' if fr else 'Research notebook'
        description = 'Billets et entretiens chez Samouraï Coop' if fr else 'Research posts and interviews at Samouraï Coop'
        home = target / f'index{suffix}.html'
        raw = home.read_text()
        anchor = f'<a href="talks{suffix}.html" class="pixel-button button-talks">Publications</a>'
        marker = '<div class="tooltip-container">\n                    ' + anchor
        if raw.count(marker) != 1:
            raise ValueError('Check home navigation')
        entry = (f'<div class="tooltip-container">\n                    <a href="carnet{suffix}.html" class="pixel-button">{label}</a>\n'
                 f'                    <div class="tooltip-text">{description}</div>\n'
                 '                </div>\n                ')
        home.write_text(raw.replace(marker, entry + marker, 1))
        talks = target / f'talks{suffix}.html'
        raw = talks.read_text()
        marker = '<section class="content-section">'
        if marker not in raw:
            raise ValueError('Check publication navigation')
        talks.write_text(raw.replace(marker, f'<p style="text-align:center"><a class="pixel-button" href="carnet{suffix}.html">{label} →</a></p>\n        ' + marker, 1))
        site_map = target / ('plan-du-site.html' if fr else 'sitemap.html')
        raw = site_map.read_text()
        # Generate a distinct notebook link, not a duplicate manuscript entry.
        site_map.write_text(raw.replace('</main>', f'<p><a href="carnet{suffix}.html">{label} · Samouraï Coop</a></p></main>', 1) if '</main>' in raw else raw.replace('</body>', f'<p><a href="carnet{suffix}.html">{label} · Samouraï Coop</a></p></body>', 1))


class LocalAssets(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
    def handle_starttag(self, tag, attrib):
        at = dict(attrib)
        if tag in ('iframe','object','embed','video','audio','source') or any(k.lower().startswith('on') for k in at):
            raise ValueError('Unreviewed active notebook content')
        if tag == 'script' and at.get('src') != 'carnet-theme.js':
            raise ValueError('Unreviewed notebook script')
        for k in ('src','href','poster','srcset'):
            val = at.get(k)
            if not val:
                continue
            url = urlsplit(val)
            if url.scheme or url.netloc:
                if tag == 'link' and k == 'href' and at.get('rel') in ('canonical','alternate') and url.scheme == 'https':
                    continue
                if tag != 'a' or k != 'href' or url.scheme not in ('https','http','mailto'):
                    raise ValueError(f'Unexpected external notebook resource: {tag} {k} {val}')
            elif url.path:
                name = unquote(url.path)
                if name.startswith('/') or '..' in Path(name).parts:
                    raise ValueError('Unexpected notebook path')
                self.links.append(name)


def add_discovery(target, new_pairs, markdown, pages, base, private):
    for en, fr in new_pairs:
        for name in (en, fr):
            path = target / name
            raw = update_head(path.read_text(), name, pages, base, private)
            if not private:
                alts = ''.join(f'<link rel="alternate" hreflang="{lang}" href="{escape(base + "/" + dest, quote=True)}">\n' for lang,dest in (('en',en),('fr',fr)))
                raw = raw.replace('</head>', alts + '</head>', 1)
            path.write_text(raw)
    if private:
        if (target/'sitemap.xml').exists() or (target/'llms.txt').exists():
            raise ValueError('Unexpected private discovery indexes')
        return
    ET.register_namespace('', NS)
    ET.register_namespace('xhtml', XHTML)
    path = target / 'sitemap.xml'
    tree = ET.parse(path)
    root = tree.getroot()
    for en, fr in new_pairs:
        for page in (en, fr):
            item = ET.SubElement(root, f'{{{NS}}}url')
            ET.SubElement(item, f'{{{NS}}}loc').text = base+'/'+page
            for lang,dest in (('en',en),('fr',fr)):
                ET.SubElement(item, f'{{{XHTML}}}link', rel='alternate', hreflang=lang, href=base+'/'+dest)
    for name in sorted(markdown):
        ET.SubElement(ET.SubElement(root, f'{{{NS}}}url'), f'{{{NS}}}loc').text = base+'/'+name
    ET.indent(root, space='  ')
    path.write_text('<?xml version="1.0" encoding="UTF-8"?>\n'+ET.tostring(root, encoding='unicode')+'\n')
    llms = target/'llms.txt'
    lines = ['## Carnet de recherche / Research notebook — Samouraï Coop',
             '- [Carnet de recherche FR](carnet-fr.html): billets publiés en premier lieu par Samouraï Coop.',
             '- [Research notebook EN](carnet.html): first published by Samouraï Coop.']
    for en,fr in new_pairs[1:]:
        lines.extend([f'- [Bilingual mirror EN]({en})', f'- [Miroir bilingue FR]({fr})'])
    for name in sorted(markdown):
        lines.append(f'- [Markdown {Path(name).stem}]({name})')
    llms.write_text(llms.read_text().rstrip()+'\n\n'+'\n'.join(lines)+'\n')


def apply_carnet(target, pages, paths, base, private, *, source=SOURCE, as_of=None):
    """Run after main discovery and before the release checksum. No override in CLI."""
    as_of = today_paris() if as_of is None else as_of
    records = load_catalog(source)
    new_pairs = [('carnet.html','carnet-fr.html')]
    markdown = set()
    payload = {}
    for lang in ('en','fr'):
        suffix = '-fr' if lang == 'fr' else ''
        template = (source / f'index{suffix}.html').read_text()
        if template.count('{{CARDS}}') != 1:
            raise ValueError('Invalid notebook template')
        payload[f'carnet{suffix}.html'] = template.replace('{{CARDS}}', ''.join(render_card(r,lang,as_of) for r in records))
    for record in records:
        if not mirror_allowed(record, as_of):
            continue
        slug = record['slug']
        pair = tuple(page_name(slug,lang) for lang in ('en','fr'))
        new_pairs.append(pair)
        for lang,name in zip(('en','fr'),pair):
            raw = (source/name).read_text()
            threshold = mirror_not_before(record['published']).isoformat()
            # Assert source attribution/date rather than quietly relabel an unrelated text.
            if escape(record[lang]['original'],quote=True) not in raw or f'data-mirror-not-before="{threshold}"' not in raw:
                raise ValueError(f'Notebook source date/provenance mismatch: {name}')
            note = 'Édition miroir : un mois après la première publication.' if lang=='fr' else 'Mirror edition: one month after first publication.'
            raw, count = re.subn(r'(<p class="mirror-note" data-mirror-not-before="[^\"]+">).*?</p>', lambda m:m[1]+note+'</p>', raw, flags=re.S)
            if count != 1:
                raise ValueError(f'Missing mirror label: {name}')
            payload[name] = raw
            md = text_name(slug,lang)
            markdown.add(md)
            payload[md] = (source / Path(md).name).read_bytes()
        for image in record['images']:
            payload['assets/img/carnet/'+image] = (source/'images'/image).read_bytes()
    for name in ('carnet.css','carnet-theme.js'):
        payload[name] = (source/name).read_bytes()
    for name,content in payload.items():
        dest = target / name
        if dest.exists():
            raise ValueError(f'Unexpected notebook overwrite: {name}')
        dest.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content,str): dest.write_text(content)
        else: dest.write_bytes(content)
    new_pages = {name for pair in new_pairs for name in pair}
    pages.update(new_pages)
    paths.update(payload)
    add_nav(target)
    add_discovery(target,new_pairs,markdown,pages,base,private)
    for name in new_pages:
        parser = LocalAssets()
        parser.feed((target/name).read_text())
        for local in parser.links:
            if not (target/local).is_file():
                raise ValueError(f'Broken notebook link: {name} -> {local}')
    print(f'Carnet: {len(new_pages)} pages, {len(markdown)} Markdown, {len(records)-len(markdown)//2} external-only cards per language')
