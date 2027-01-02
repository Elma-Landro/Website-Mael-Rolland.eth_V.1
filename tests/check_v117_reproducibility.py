#!/usr/bin/env python3
"""Replay v117 and independently check all recorded textual anchors against deposited pages."""
from pathlib import Path
import csv, json, re, subprocess, sys, unicodedata, unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from make_v117_apply_coverage_revision import apply_revision, SOURCE, TARGET, LEDGER, sha256, SOURCE_SHA, PDF_SHA
import vitrine_graph_projection as projection

def fold(text):
    text=unicodedata.normalize("NFKD",text.casefold().replace("œ","oe").replace("æ","ae"))
    return ' '.join(re.sub('[^a-z0-9]+',' ',''.join(c for c in text if not unicodedata.combining(c))).split())

def fragments(evidence):
    if isinstance(evidence,list):return [z for r in evidence for z in fragments(r)]
    if isinstance(evidence,dict):return fragments(evidence.get('quote',evidence.get('text',evidence.get('excerpt',evidence.get('evidence','')))))
    assert isinstance(evidence,str), 'invalid evidence string'
    return [fold(x.strip(' «»"“”')) for x in re.split(r'\[\s*\.{3}\s*\]|\[\s*…\s*\]|\.{3}|…',evidence) if len(fold(x))>=5]

class Coverage(unittest.TestCase):
    def test_exact_replay(self):
        before=SOURCE.read_bytes();self.assertEqual(sha256(before),SOURCE_SHA)
        out=apply_revision(before,LEDGER.read_bytes())
        self.assertEqual(out,TARGET.read_bytes())
        self.assertEqual(SOURCE.read_bytes(),before)
        graph=json.loads(out)
        self.assertEqual((len(graph['entities']),len(graph['relations'])),(2324,20408))
        with self.assertRaisesRegex(ValueError,'unexpected v116 bytes'):
            apply_revision(before+b' ',LEDGER.read_bytes())
        with self.assertRaisesRegex(ValueError,'unexpected coverage ledger bytes'):
            apply_revision(before,LEDGER.read_bytes()+b' ')

    def test_page_evidence(self):
        pdf=ROOT/'assets/pdf/ROLLAND_Mael_These_Complete.pdf'
        self.assertEqual(sha256(pdf.read_bytes()),PDF_SHA)
        strings=[]
        for flags in (['-layout'],[]):
            strings.append([fold(p) for p in subprocess.check_output(['pdftotext',*flags,str(pdf),'-'],text=True).split('\f')])
        ledger=json.loads(LEDGER.read_bytes())
        rows=[r for k in ('node_updates','new_nodes','add_relations','remove_relations') for r in ledger[k]]
        more=json.loads((ROOT/'docs/audits/data/grc20-v117-public-coverage-evidence.json').read_text())
        self.assertEqual(len({(r['from'],r['type'],r['to']) for r in more}),272)
        for row in rows+more:
            pages=row['printed_pages']; parts=fragments(row['evidence'])
            self.assertTrue(parts)
            self.assertTrue(all(1<=n<=454 for n in pages))
            page_text=[' '.join(pdf[n] for n in pages) for pdf in strings]
            for part in parts:self.assertTrue(any(part in p for p in page_text),('evidence outside page',pages,part[:80]))
        # No contact-shaped material added to the audit/proof records.
        contact=re.compile(r'(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b|(?:\+33\s?|\b0)[1-9](?:[ .-]?\d{2}){4}\b')
        self.assertIsNone(contact.search(json.dumps(rows+more,ensure_ascii=False)))

    def test_projection_and_catalogue(self):
        packed=projection.project(*projection.load_inputs())
        self.assertEqual((len(packed['nodes']),len(packed['links']),len(packed['reviewedLinks'])),(657,2775,338))
        policy=json.loads((ROOT/projection.POLICY).read_text())
        evidence=json.loads((ROOT/'docs/audits/data/grc20-v117-public-coverage-evidence.json').read_text())
        all_pages={}
        for r in evidence:
            key=(r['from'],r['type'],r['to'])
            all_pages.setdefault(key,set()).update(r['printed_pages'])
        self.assertEqual({tuple(r['triplet']):set(r['pages']) for r in policy['approvedLinks']},all_pages)
        def read(version):
            with (ROOT/f'docs/research/catalogue-evenements/catalogue-evenements-{version}.csv').open(encoding='utf-8-sig',newline='') as f:return {r['id']:r for r in csv.DictReader(f,delimiter=';')}
        a,b=read('v3-5'),read('v3-6')
        self.assertEqual(a.keys(),b.keys())
        self.assertEqual([k for k in a if a[k]!=b[k]],['G112'])
        self.assertEqual(a['G112']['gid'],b['G112']['gid'])
        self.assertEqual(b['G112']['date'],'2014-01-08')
        self.assertIn('42 %',b['G112']['intitule'])
        self.assertEqual({k:v for k,v in a.items() if v['repere_documentaire']=='oui'},{k:v for k,v in b.items() if v['repere_documentaire']=='oui'})

if __name__=='__main__':unittest.main(verbosity=2)
