#!/usr/bin/env python3
"""Verify frozen v116 scope + explicit v117 additions and built package bytes."""
import argparse,json,re,sys
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from vitrine_graph_projection import *
from build_vitrine import OWNER_GRAPH_FILES

def unpack(directory):
    raw=(directory/INDEX).read_text()
    assert raw.startswith("window.grapheIndex = ") and raw.rstrip().endswith(";")
    return json.loads(raw[len("window.grapheIndex = "):].rstrip()[:-1])
def check_manifest(directory):
    actual={f.relative_to(directory).as_posix() for f in directory.rglob('*') if f.is_file()};manifest=set()
    for line in (directory/'SHA256SUMS').read_text().splitlines():
        digest,path=line.split(maxsplit=1);assert path not in manifest and sha(directory/path)==digest,path;manifest.add(path)
    assert actual==manifest|{'SHA256SUMS'}
def check(directory,data,owner=False):
    check_manifest(directory)
    assert unpack(directory)==data
    if owner:
        assert sha(directory/GRAPH)==GRAPH_DIGEST and (directory/'graphe-atelier.html').is_file()
        assert all((directory/f).is_file() for f in OWNER_GRAPH_FILES)
        assert "const OWNER_GRAPH = true;" in (directory/'lecteur.html').read_text()
        assert 'id="advanced" href="graphe-atelier.html"' in (directory/'graphe.html').read_text()
        assert not (directory/'sitemap.xml').exists() and not (directory/'llms.txt').exists()
        assert 'Disallow: /' in (directory/'robots.txt').read_text()
    else:
        absent=set(OWNER_GRAPH_FILES)|{'graphe-atelier.html','offline-graph.js','offline-stories.js','graphe.citations.js'}
        assert not any((directory/path).exists() for path in absent)
        assert not list(directory.rglob('grc20-these-*.json'))
        assert {f.name for f in directory.glob('graphe.*.js')}=={'graphe.lecture.js'}
        assert not (directory/POLICY).exists()
        for rel in ('graphe.html','lecteur.html','these.html'):
            s=(directory/rel).read_text();assert not any(f in s for f in absent)
        reader=(directory/'lecteur.html').read_text()
        assert "const OWNER_GRAPH = false;" in reader and "if (!OWNER_GRAPH) return;" in reader and "if (!OWNER_GRAPH || typeof cytoscape" in reader
        assert 'id="graph-readonly-link" href="graphe.html"' in reader
        if (directory/'llms.txt').exists():assert not any(f in (directory/'llms.txt').read_text() for f in absent)
        if (directory/'offline-reader.js').exists():
            s=(directory/'offline-reader.js').read_text();items=json.loads(s.removeprefix('Object.assign(window.vitrineData, ').removesuffix(');'))
            assert items and all(k.startswith('assets/MD/') and k.endswith('.md') for k in items)
        graph_asset=(directory/INDEX).read_bytes()
        for token in ('"quoteText":','"description":','"attributes":','"speaker":','"evidenceStatus":'):
            assert token.encode() not in graph_asset,token
    print(directory.name,len(data['nodes']),len(data['links']),len(data['reviewedLinks']),'approved/public projection. Raw only in owner:',owner)

def audit(data,inputs):
    graph,anchors,policy=inputs
    nodes=data['nodes'];baseline=policy['baseline'];oldn={n[0]:n for n in baseline['nodes']};active={n[0]:n for n in nodes}
    positives={n['id']:n for n in policy['approvedNodes']}
    assert set(active)==set(oldn)|set(positives)
    assert len(nodes)==len(active)==len({n[0][:8] for n in nodes})
    assert data['projectionFormat']==SCOPE and data['version']=='v117'
    assert set(data)=={'version','projectionFormat','nodes','links','anchors','reviewOmitted','supplementOmitted','policyOmitted','collapsedRelations','reviewedLinks'}
    for n in nodes:
        ident,kind,label,basis,extra,page=n
        if kind=='SourceQuote':assert basis=='page-localisee' and label==f'Repère PDF · p. {page}' and type(page) is int and 1<=page<=454 and not extra
        if ident in positives:
            p=positives[ident];assert basis=='repere-public-revu' and kind in PROMOTABLE and label==p.get('displayLabel',p['signature'][0]) and page==p['pages'][0] and not extra
        else: assert n==oldn[ident]
    canon=Counter((r['from'],r['type'],r['to']) for r in graph['relations'])
    preds={r['id']:r['name'] for r in graph['relation_types']}
    withdrawn={tuple(r) for r in policy['withdrawLinks']}
    expected_old={tuple(r['edge']) for r in policy['baselineTriplets'] if canon[tuple(r['triplet'])] and tuple(r['triplet']) not in withdrawn}
    expected_new={(r['triplet'][0],preds[r['triplet'][1]],r['triplet'][2]):r['pages'] for r in policy['approvedLinks']}
    actual={(nodes[i][0],p,nodes[j][0]) for i,j,p in data['links']}
    assert actual==expected_old|set(expected_new) and len(actual)==len(data['links'])
    old_reviewed={(baseline['nodes'][r[0]][0],r[2],baseline['nodes'][r[1]][0]):r[3] for r in baseline['reviewedLinks']}
    actual_reviewed={(nodes[i][0],p,nodes[j][0]):pg for i,j,p,pg in data['reviewedLinks']}
    expected_reviewed={k:p for k,p in old_reviewed.items() if k in actual}
    for k,p in expected_new.items():expected_reviewed[k]=sorted(set(expected_reviewed.get(k,[])+p))
    assert actual_reviewed==expected_reviewed
    for i,j,p in data['links']:
        assert 0<=i<len(nodes) and 0<=j<len(nodes)
        assert 'Reference' not in (nodes[i][1],nodes[j][1])
        if 'Person' in (nodes[i][1],nodes[j][1]):assert (nodes[i][0],p,nodes[j][0]) in actual_reviewed
        if 'SourceQuote' in (nodes[i][1],nodes[j][1]):assert p=='documentary marker'
    assert [n for n in nodes if n[1] in ('Person','Reference','SourceQuote')]==[n for n in baseline['nodes'] if n[1] in ('Person','Reference','SourceQuote')]
    awemany='2cc2e87266524c59bfd887bd0280661a'
    assert active[awemany]==oldn[awemany]
    assert {p for a,p,b in actual if awemany in (a,b)}=={'initiated by','participates in'}
    assert not any(p=='appears in section' and b=='d622d318825741cda43212d7831a88c7' for a,p,b in actual)
    assert all(a in baseline['anchors'] for a in data['anchors'])
    print('Exact public delta:',len(set(active)-set(oldn)),'nodes; explicit',len(expected_new),'reviewed links. No automatic additions.')

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--public',type=Path,action='append',default=[])
    cli.add_argument('--owner',type=Path,action='append',default=[])
    args=cli.parse_args();inputs=load_inputs();data=project(*inputs);audit(data,inputs)
    for p in args.public:check(p,data)
    for p in args.owner:check(p,data,True)
