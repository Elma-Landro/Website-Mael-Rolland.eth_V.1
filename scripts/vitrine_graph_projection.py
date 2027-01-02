#!/usr/bin/env python3
"""Frozen v116 public scope plus explicit, page-reviewed v117 promotions only.

The raw graph and policy never ship. A familiar label or exact textual match
alone is insufficient to publish any new node or edge.
"""
from pathlib import Path
from collections import Counter
import hashlib, json, re

ROOT = Path(__file__).resolve().parents[1]
GRAPH = "grc20-these-mael-rolland-v117.json"
ANCHORS = "narrative-anchors.json"
INDEX = "graphe-index.js"
PDF = "assets/pdf/ROLLAND_Mael_These_Complete.pdf"
GRAPH_DIGEST = "ed8fcf7057774b5a22be8683964e91c93031512c3f54665b2fc06d41430b2ab2"
PDF_DIGEST = "563f2c58aec4980983279ab7d37ab2f427c5d3e4abc0d156466a9365a0e46652"
POLICY = "workshop/decisions/traces/2027-01-02-v117-coverage-projection.json"
POLICY_DIGEST = "d909170fe419886eb5e9c648d0556a0113b40f6583e2d725f3a958a72ec475fa"
SCOPE = "consultation-projection-v2"
# New visible concepts/structures only; private sources/people/quotations,
# bibliography and events require separate author-approved release passes.
PROMOTABLE = frozenset("""Concept ThesisSection Capability StakeholderCategory
ActorNonHuman InfrastructureSegment Protocol Institution TheoreticFramework
Method ProtocolChange GovernanceArena ActorGroup ProtocolProposal CoreConcept
CrisisPhase Argument InfrastructureDomain GovernanceConflict SoftwareClient
Chapter NarrativeCluster GovernanceProcess TechnicalConcept DevelopmentPhase
PlatformService MonetaryObject Marketplace SecondaryConcept StakeholderGroup
ConceptTechnical DoctoralThesis CodeRepository SmartContract ChapterSection
AnalyticClaim HardwareDevice MediaOutlet Organization""".split())
PUBLIC_CONTEXT = PROMOTABLE | {"InfrastructureEvent","CrisisEvent","NativeFormula"}
RELATIONS = frozenset("""appears in section|has section|section of|has chapter|
chapter of|part of|has concept|studies case|applied to|exemplified by|
has governance process|governed object|held in|alternative proposal|repositoryFor|uses method|component of|instanceOfCategory""".replace("\n","").split("|"))
SAFE_ID = re.compile(r"[a-f0-9]{32}\Z")
CONTACT = re.compile(r"@|(?:\+33\s?|\b0)[1-9](?:[ .-]?\d{2}){4}\b|\b(?:entretien|interview|verbatim|pseudonyme)\b",re.I)

def need(x,msg):
    if not x: raise ValueError(msg)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def safe_label(x):
    return isinstance(x,str) and 0<len(x)<=180 and not CONTACT.search(x) and not re.search(r"[<>\x00-\x1f]",x)

def valid_pages(p):
    return isinstance(p,list) and bool(p) and p==sorted(set(p)) and all(type(i) is int and 1<=i<=382 for i in p)

def load_inputs(root=ROOT):
    need(sha(root/GRAPH)==GRAPH_DIGEST and sha(root/PDF)==PDF_DIGEST,"Canonical graph/PDF changed; review required")
    need(sha(root/POLICY)==POLICY_DIGEST,"Coverage projection policy changed; review required")
    return json.loads((root/GRAPH).read_text()),json.loads((root/ANCHORS).read_text()),json.loads((root/POLICY).read_text())

def project(graph,anchors,policy):
    need(graph['space']['version']=='v117' and policy['schema']=='coverage-public-projection-v117' and policy['sourceSha256']==GRAPH_DIGEST and policy['sourcePdfSha256']==PDF_DIGEST,"v117 policy mismatch")
    entities={e['id']:e for e in graph['entities']}
    types={x['id']:x['name'] for x in graph['types']}
    pred={x['id']:x['name'] for x in graph['relation_types']}
    triplets=Counter((r['from'],r['type'],r['to']) for r in graph['relations'])
    baseline=policy['baseline']
    base_nodes={row[0]:row for row in baseline['nodes']}
    old_sig=policy['baselineSignatures']
    need(set(base_nodes)==set(old_sig),"Baseline signatures incomplete")
    approved_nodes={row['id']:row for row in policy['approvedNodes']}
    need(len(approved_nodes)==len(policy['approvedNodes']),"Repeated positive node")
    approved_links={tuple(row['triplet']):row['pages'] for row in policy['approvedLinks']}
    need(len(approved_links)==len(policy['approvedLinks']),"Repeated positive relation")
    withdrawn={tuple(row) for row in policy['withdrawLinks']}
    old_reviewed={(baseline['nodes'][r[0]][0],r[2],baseline['nodes'][r[1]][0]):r[3] for r in baseline['reviewedLinks']}
    node_rows=[]; positions={}
    for eid in list(base_nodes)+[x for x in approved_nodes if x not in base_nodes]:
        need(eid in entities and SAFE_ID.fullmatch(eid),"Visible entity is missing/invalid")
        e=entities[eid]; kind=[types[t] for t in e['types']]
        need(kind,"Missing entity type")
        old=base_nodes.get(eid); approved=approved_nodes.get(eid)
        signature=[e['name'],kind]
        if approved:
            need(approved['signature']==signature and len(kind)==1 and kind[0] in PROMOTABLE and safe_label(approved.get('displayLabel',e['name'])) and valid_pages(approved['pages']),"Unsafe or stale positive node")
            row=[eid,kind[0],approved.get('displayLabel',e['name']),'repere-public-revu',[],approved['pages'][0]]
        else:
            need(old is not None and old_sig[eid]==signature,"Historical visible label/type changed without positive review")
            row=old
        positions[eid]=len(node_rows); node_rows.append(row)
    need(len(set(positions))==len(node_rows) and len({n[0][:8] for n in node_rows})==len(node_rows),"Visible IDs/prefixes ambiguous")
    # Old canonical triplets proven to have contributed to actual v116 edges,
    # including the raw origin(s) of generic documentary markers.
    edges={}; reviewed={}; old_keys=set()
    for entry in policy['baselineTriplets']:
        a,r,b=key=tuple(entry['triplet'])
        if key in withdrawn or not triplets[key]:continue
        need(a in positions and b in positions and r in pred,"Stale historical endpoint/type")
        visible=entry['edge']
        need(visible[0] in positions and visible[2] in positions,"Stale historical visible edge")
        i,j=positions[visible[0]],positions[visible[2]]
        k=(i,j,visible[1]);edges[k]=None;old_keys.add(key)
        if tuple(visible) in old_reviewed: reviewed[k]=old_reviewed[tuple(visible)]
    # A formerly reviewed link may only disappear through explicit withdrawal.
    for a,p,b in old_reviewed:
        k=(positions[a],positions[b],p)
        if k not in reviewed:
            origins=[tuple(x['triplet']) for x in policy['baselineTriplets'] if x['edge']==[a,p,b]]
            need(origins and all(t in withdrawn for t in origins),"Historical reviewed link disappeared without explicit withdrawal")
    for key,pages in approved_links.items():
        a,r,b=key
        need(key not in withdrawn and triplets[key]==1 and a in positions and b in positions and a!=b and pred.get(r) in RELATIONS and valid_pages(pages),"Unsafe/stale/non-unique positive relation")
        need(all(node_rows[positions[x]][1] in PUBLIC_CONTEXT for x in (a,b)),"New review cannot promote person, citation, or private source")
        k=(positions[a],positions[b],pred[r]);edges[k]=None;reviewed[k]=sorted(set(reviewed.get(k,[])+pages))
    introduced=set(positions)-set(base_nodes)
    need(all(any(positions[x] in (i,j) for i,j,p in reviewed) for x in introduced),"New visible isolated node; link to verified context required")
    # Keep only old navigable quotation markers. No new quotation identity/text.
    current_anchors={a['id']:(a['primaryEntityId'],a['sourceQuoteId']) for a in anchors['anchors']}
    kept=[a for a in baseline['anchors'] if a[1] in positions and a[2] in positions and current_anchors.get(a[0])==tuple(a[1:])]
    # Counters distinguish old trace reviews and prior projection omission:
    # each v117 non-visible raw edge is omitted by positive-scope policy.
    excluded={tuple(t) for t in policy['excludedTriplets']}
    need(not (excluded & (old_keys|set(approved_links))), 'A historically excluded edge cannot be re-promoted in coverage')
    approved_scope=old_keys|set(approved_links)
    policy_omitted=sum(1 for r in graph['relations'] if r['from'] in positions and r['to'] in positions and (r['from'],r['type'],r['to']) not in approved_scope|excluded)
    collapsed=sum(triplets[key] for key in approved_scope)-len(edges)
    return {'version':'v117','projectionFormat':SCOPE,'nodes':node_rows,'links':[list(e) for e in edges],
            'anchors':kept,'reviewedLinks':[list(e)+[reviewed[e]] for e in edges if e in reviewed],
            'reviewOmitted':policy['traceCounts'][0],'supplementOmitted':policy['traceCounts'][1],
            'policyOmitted':policy_omitted,'collapsedRelations':collapsed}

def write_index(target,root=ROOT):
    data=project(*load_inputs(root));target=Path(target)
    (target/INDEX).write_text("window.grapheIndex = "+json.dumps(data,ensure_ascii=False,separators=(',',':'))+";\n")
    return data
