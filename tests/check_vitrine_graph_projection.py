#!/usr/bin/env python3
"""Check the actual exported bytes and every graph edge, not just UI hiding."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from vitrine_graph_projection import (GRAPH, GRAPH_DIGEST, ANCHORS, SCOPE, INDEX,
    KINDS, STRONG_CAUSAL, PROOF_LABELS, publication_predicate, load_inputs, project, resolve_exclusions, sha, review_data, exact_fold, CURATED)
from build_vitrine import OWNER_GRAPH_FILES

def unpack(directory):
    raw = (directory/INDEX).read_text()
    assert raw.startswith("window.grapheIndex = ") and raw.rstrip().endswith(";")
    return json.loads(raw[len("window.grapheIndex = "):].rstrip()[:-1])

def check_manifest(directory):
    actual = {f.relative_to(directory).as_posix() for f in directory.rglob("*") if f.is_file()}
    manifest = set()
    for line in (directory/"SHA256SUMS").read_text().splitlines():
        digest,path = line.split(maxsplit=1)
        assert path not in manifest and sha(directory/path)==digest, path
        manifest.add(path)
    assert actual == manifest | {"SHA256SUMS"}, actual ^ (manifest | {"SHA256SUMS"})

def check_public(directory,data):
    check_manifest(directory)
    absent = set(OWNER_GRAPH_FILES) | {"graphe-atelier.html","offline-graph.js","offline-stories.js","graphe.citations.js"}
    for rel in absent:
        assert not (directory/rel).exists(), rel
    # Block any additional advanced scripts or raw graph copies (not just one path).
    assert {f.name for f in directory.glob("graphe.*.js")} == {"graphe.lecture.js"}
    assert not list(directory.rglob("grc20-these-*.json"))
    for rel in ("graphe.html","lecteur.html","these.html"):
        text=(directory/rel).read_text()
        assert not any(name in text for name in absent), rel
    if (directory/"llms.txt").exists():
        llms = (directory/"llms.txt").read_text()
        assert not any(name in llms for name in absent)
    reader=(directory/"lecteur.html").read_text()
    assert "const OWNER_GRAPH = false;" in reader
    assert "if (!OWNER_GRAPH) return;" in reader
    assert "if (!OWNER_GRAPH || typeof cytoscape" in reader
    assert 'id="graph-readonly-link" href="graphe.html"' in reader
    if (directory/"offline-reader.js").exists():
        payload=(directory/"offline-reader.js").read_text()
        items=json.loads(payload.removeprefix("Object.assign(window.vitrineData, ").removesuffix(");"))
        assert items and all(path.startswith("assets/MD/") and path.endswith(".md") for path in items)
    # Byte schema and equality against fail-closed projector.
    asset=unpack(directory)
    assert asset==data
    assert set(asset)=={"version","projectionFormat","nodes","links","anchors","reviewOmitted","supplementOmitted","policyOmitted","collapsedRelations","reviewedLinks"}
    for e in asset["nodes"]:
        assert len(e)==6
        ident,kind,label,basis,extra,printed=e
        assert set(extra)<=KINDS
        assert kind in KINDS or kind in {"SourceQuote","Person","Reference"}
        if kind=="SourceQuote":
            assert basis=="page-localisee" and label=="Repère PDF · p. "+str(printed)
            assert type(printed) is int and 1<=printed<=454 and not extra
        elif basis in {"acteur-public-revu","repere-public-revu","reference-mention"}:
            assert type(printed) is int and 1<=printed<=382 and not extra
            assert (kind=="Person")==(basis=="acteur-public-revu")
            assert (kind=="Reference")==(basis=="reference-mention")
        else:
            assert printed is None and basis in {"piste-v2","terme-localise"}
        assert isinstance(label,str)
    assert "graphe-atelier.html" not in (directory/"graphe.lecture.js").read_text()
    graph_asset=(directory/INDEX).read_bytes()
    # Canonical graph attributes, descriptions, transcripts could never enter
    # the projection even if a future UI attempted to read them.
    for token in ('"quoteText":','"description":','"attributes":','"speaker":','"evidenceStatus":'):
        assert token.encode() not in graph_asset, token
    print(directory.name, len(asset["nodes"]), len(asset["links"]), len(asset["anchors"]),
          len(graph_asset), "bytes · no raw graph sidecars in package")

def check_owner(directory,data):
    check_manifest(directory)
    assert sha(directory/GRAPH)==GRAPH_DIGEST
    assert (directory/"graphe-atelier.html").is_file()
    assert all((directory/f).is_file() for f in OWNER_GRAPH_FILES)
    assert "const OWNER_GRAPH = true;" in (directory/"lecteur.html").read_text()
    assert 'id="advanced" href="graphe-atelier.html"' in (directory/"graphe.html").read_text()
    assert not (directory/"sitemap.xml").exists() and not (directory/"llms.txt").exists()
    assert "Disallow: /" in (directory/"robots.txt").read_text()
    assert unpack(directory)==data
    if (directory/"offline-reader.js").exists():
        assert (directory/"offline-graph.js").exists()
        assert (directory/"offline-stories.js").exists()
    print(directory.name,"owner review only: graph hash intact, no discovery indexes")

def audit(data, inputs):
    graph, anchors, located, trace, supplement, text, ledger = inputs
    kinds = {t["id"]:t["name"] for t in graph["types"]}
    relnames = {t["id"]:t["name"] for t in graph["relation_types"]}
    by_id={e["id"]:e for e in graph["entities"]}
    assert data["projectionFormat"]==SCOPE
    dec_excluded=resolve_exclusions(graph,trace)
    jan_excluded=resolve_exclusions(graph,supplement,expected=563)
    excluded=dec_excluded|jan_excluded
    assert len(excluded)==605
    allowed_ids={e[0] for e in data["nodes"]}
    raw=Counter(kinds[e["types"][0]] for e in graph["entities"])
    retained=Counter(e[1] for e in data["nodes"])
    by_types=Counter()
    for e in graph["entities"]:
        if e["id"] not in allowed_ids:
            by_types[kinds[e["types"][0]]] += 1
    node_indices={n[0]:i for i,n in enumerate(data["nodes"])}
    reviewed_nodes, reviewed=review_data(graph,ledger,excluded)
    body=" "+exact_fold(text)+" "
    restricted=set()
    for eid,n in reviewed_nodes.items():
        e=by_id[eid]
        ks=[kinds[t] for t in e["types"]]
        folded=exact_fold(e["name"])
        before=set(ks)<=KINDS and (eid[:8] in CURATED or
            (ks[0]!="NativeFormula" and len(folded)>=3 and (" "+folded+" ") in body))
        if not before or n.get("displayLabel"):restricted.add(eid)
    expected=set()
    for pos,r in enumerate(graph["relations"]):
        if pos in excluded or r["from"] not in allowed_ids or r["to"] not in allowed_ids:
            continue
        i,j=node_indices[r["from"]],node_indices[r["to"]]
        pred=relnames[r["type"]]
        triplet=(r["from"],pred,r["to"])
        if (r["from"] in restricted or r["to"] in restricted) and triplet not in reviewed:
            continue
        emitted=publication_predicate(pred,data["nodes"][i][1],data["nodes"][j][1],triplet,reviewed)
        if emitted is None:continue
        if emitted=="documentary marker":i,j=sorted([i,j])
        expected.add((i,j,emitted))
    packaged={tuple(row) for row in data["links"]}
    assert expected==packaged and len(packaged)==len(data["links"])
    reviewed_packaged={tuple(row[:3]):row[3] for row in data["reviewedLinks"]}
    assert len(reviewed_packaged)==len(data["reviewedLinks"])==len(reviewed)==66
    assert reviewed_packaged=={(node_indices[a],node_indices[b],p):pages for (a,p,b),pages in reviewed.items()}
    for i,j,p in packaged:
        if p in STRONG_CAUSAL|PROOF_LABELS or "Person" in (data["nodes"][i][1],data["nodes"][j][1]):
            assert (i,j,p) in reviewed_packaged
        assert "Reference" not in (data["nodes"][i][1],data["nodes"][j][1])
    assert all(p=="documentary marker" or
        "SourceQuote" not in (data["nodes"][i][1],data["nodes"][j][1]) for i,j,p in packaged)
    for pos in excluded:
        r=graph["relations"][pos]
        if r["from"] in allowed_ids and r["to"] in allowed_ids:
            assert (node_indices[r["from"]],node_indices[r["to"]],relnames[r["type"]]) not in packaged
    # Concept target II.3 is not a section until that mapping is reviewed.
    assert not any(pred=="appears in section" and data["nodes"][j][0]=="d622d318825741cda43212d7831a88c7"
                   for _,j,pred in packaged)
    assert all(e[0] in by_id for e in data["nodes"])
    for e in data["nodes"]:
        if e[1]=="SourceQuote":
            assert located[e[0]]==e[5]
        elif e[0] in reviewed_nodes:
            reviewed_n=reviewed_nodes[e[0]]
            assert e[2]==reviewed_n.get("displayLabel",reviewed_n["label"])
            assert e[5]==reviewed_n["pages"][0]
        else:
            assert e[2]==by_id[e[0]]["name"]
    assert len(dec_excluded)==data["reviewOmitted"]==42
    assert len(jan_excluded)==data["supplementOmitted"]==563
    assert data["policyOmitted"]==658 and data["collapsedRelations"]==29
    assert len(data["nodes"])==547 and len(data["links"])==2534 and len(data["anchors"])==23
    assert retained["Person"]==16 and retained["Reference"]==32 and retained["SourceQuote"]==120
    actor="2cc2e87266524c59bfd887bd0280661a"
    person=data["nodes"][node_indices[actor]]
    assert person[1:] == ["Person","Awemany","acteur-public-revu",[],224]
    actor_links=[(data["nodes"][i][2],data["nodes"][j][2],p)
        for i,j,p in data["links"] if node_indices[actor] in (i,j)]
    predicates={p for _,_,p in actor_links}
    assert predicates=={"initiated by","participates in"}
    print("RAW: ", sum(raw.values()),"entities,",len(graph["relations"]),"relations,",len(anchors["anchors"]),"anchors")
    print("Projection:",sum(retained.values()),"entities;",sum(by_types.values()),"omitted;",
          len(data["links"]),"relations;", len(graph["relations"])-len(data["links"]),"omitted")
    print("Exclusions by type:",json.dumps(by_types.most_common(),ensure_ascii=False))
    print("Reviewed public links:",len(reviewed_packaged), "; Awemany historical role links:",len(actor_links),sorted(predicates))

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--public", type=Path, action="append",default=[])
    cli.add_argument("--owner",type=Path,action="append",default=[])
    args=cli.parse_args()
    inputs=load_inputs()
    data=project(*inputs)
    audit(data,inputs)
    for path in args.public:check_public(path,data)
    for path in args.owner:check_owner(path,data)
