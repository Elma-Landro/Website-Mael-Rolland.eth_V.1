#!/usr/bin/env python3
"""Verify the deposited-reader manifest and the exact assets in each build."""
from hashlib import sha256
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
meta = json.loads((ROOT / 'docs/release/fr-depot-manifest.json').read_text())
expected = {meta['source_pdf']: meta['source_sha256'], **{'assets/MD/'+f: h for f,h in meta['files'].items()}}
expected.update({x['file']: x['sha256'] for x in meta['facsimiles']})
for base in [ROOT, *(Path(x) for x in sys.argv[1:])]:
    for rel, digest in expected.items():
        content = (base / rel).read_bytes()
        assert sha256(content).hexdigest() == digest, f'{base}: {rel} differs from manifest'
    if base != ROOT:
        for rel in meta['files']:
            if rel.endswith('_FR_depot.md'):
                old = 'assets/MD/' + rel.replace('_FR_depot.md', '.md')
                assert not (base / old).exists(), f'Historical working manuscript in build: {old}'
    print(f'{base}: {len(expected)} verified assets')
