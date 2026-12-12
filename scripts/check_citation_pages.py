#!/usr/bin/env python3
"""Check display-only page offsets for the graph and reader against the deposit.

Run with Python 3 and Poppler's pdftotext -layout. The source graph, its
anchors, and the PDF stay unchanged. Equality ignores case, accents, punctuation
and spaces. This locates an excerpt, not the truth of a claim or its attribution.
"""

import hashlib
import json
import re
import subprocess
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / 'assets/pdf/ROLLAND_Mael_These_Complete.pdf'
PDF_SHA256 = '563f2c58aec4980983279ab7d37ab2f427c5d3e4abc0d156466a9365a0e46652'
GRAPH = ROOT / 'grc20-these-mael-rolland-v115.json'
DISPLAY = ROOT / 'graphe.citations.js'


def normalize(text):
    text = text.lower().replace('œ', 'oe').replace('æ', 'ae')
    return re.sub('[^a-z0-9]', '', unicodedata.normalize('NFKD', text))


def locate():
    assert hashlib.sha256(PDF.read_bytes()).hexdigest() == PDF_SHA256
    result = subprocess.check_output(['pdftotext', '-layout', '-enc', 'UTF-8', str(PDF), '-'])
    raw = result.decode().split('\f')
    assert len(raw) == 456 and not raw[-1]
    pages = [normalize(re.sub(r'—\s*\d+\s*—\s*$', '', p)) for p in raw]
    graph = json.loads(GRAPH.read_text(encoding='utf-8'))
    quote_type = next(t['id'] for t in graph['types'] if t['name'] == 'SourceQuote')
    found = {}
    for entity in graph['entities']:
        if quote_type not in entity["types"]:
            continue
        attrs = entity.get('attributes', {})
        page = re.search(r'\d+', str(attrs.get('page', {}).get('value', '')))
        if not page:
            continue
        text = normalize(attrs.get('quoteText', {}).get('value', ''))
        if not text:
            continue
        hits = [n for n, body in enumerate(pages[:-1])
                if text[:25] in body and text in body + pages[n+1]]
        declared = int(page.group())
        if declared in hits:
            n = declared
        elif len(hits) == 1:
            n = hits[0]
        else:
            continue
        assert re.search(r'—\s*' + str(n) + r'\s*—\s*$', raw[n])
        found[entity['id']] = n
    return dict(sorted(found.items()))


if __name__ == '__main__':
    expected = locate()
    source = DISPLAY.read_text(encoding='utf-8')
    pages = json.loads(re.search(r'const pages = (\{.*?\});', source, re.S)[1])
    assert pages == expected, 'Unexpected matches. Inspect locate() before updating the display index.'
    print(f'{len(pages)} source passages located. Printed page n is PDF view n + 1.')
