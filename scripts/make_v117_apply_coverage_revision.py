#!/usr/bin/env python3
"""Replay the source-checked chapter coverage revision v116 -> v117.

The frozen ledger lists exact entity fields and relation triplets selected by
the review. It does not infer a fact from a heading, compute new citations, or
modify v116. Old fields are checked by hashes (not copied: historical corpus
descriptions can contain personal data). Standard library only, no network.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys
from make_v116_apply_documentary_revision import compact, integrity, require, serialize, sha256, triplet

REPO = Path(__file__).resolve().parents[1]
SOURCE = REPO / "grc20-these-mael-rolland-v116.json"
TARGET = REPO / "grc20-these-mael-rolland-v117.json"
LEDGER = REPO / "docs/audits/data/grc20-v117-coverage-delta.json"
SOURCE_SHA = "9752bcea40ab1c420b2cebd0c1438eede1bfd1fbf9e0633fdb59cccba0011472"
PDF_SHA = "563f2c58aec4980983279ab7d37ab2f427c5d3e4abc0d156466a9365a0e46652"
LEDGER_SHA = "84553161d9010c83147cb3bb3a746fbffd827b3af3a8b7e9042cb780686d9f58"
HEX_ID = re.compile(r"[a-f0-9]{32}\Z")

def field_container(entity, field):
    parts = field.split(".")
    require(parts[0] in {"name", "description", "attributes", "types"} and
            len(parts) <= 2 and (len(parts) == 1 or parts[0] == "attributes"),
            f"unsupported node field {field}")
    return (entity, parts[0]) if len(parts) == 1 else (entity["attributes"], parts[1])

def field_digest(container, key):
    return sha256(compact({"present":key in container, "value":container.get(key)}))

def relation_id(a, t, b):
    return hashlib.sha256(("v117|relation|"+a+"|"+t+"|"+b).encode()).hexdigest()[:32]

def apply_revision(source_bytes, ledger_bytes, *, verify_target=True):
    require(sha256(source_bytes) == SOURCE_SHA, "unexpected v116 bytes")
    if verify_target:
        require(sha256(ledger_bytes) == LEDGER_SHA, "unexpected coverage ledger bytes")
    graph = json.loads(source_bytes)
    ledger = json.loads(ledger_bytes)
    require(serialize(graph) == source_bytes, "unexpected source JSON format")
    require(ledger["source_sha256"] == SOURCE_SHA and ledger["pdf_sha256"] == PDF_SHA
            and ledger["format"] == "grc20-v117-coverage-delta-v1", "unexpected ledger format")
    require(graph["space"]["version"] == "v116", "wrong source graph")
    before = integrity(graph, 2297, 20204)
    immutable = {k:sha256(compact(graph[k])) for k in ("types","relation_types","ops")}
    by_id = {n["id"]:n for n in graph["entities"]}
    type_ids = {t["id"] for t in graph["types"]}
    rel_types = {t["id"] for t in graph["relation_types"]}
    def evidence(row):
        pages = row["printed_pages"]
        require(type(pages) is list and pages and sorted(set(pages)) == pages
                and all(type(p) is int and 1 <= p <= 454 for p in pages), "invalid printed pages")
        require(isinstance(row["reason"], str) and row["reason"].strip(), "missing evidence reason")
    updated = set()
    for change in ledger["node_updates"]:
        evidence(change)
        ident, field = change["id"], change["field"]
        require(ident in by_id and (ident,field) not in updated, "duplicate or unknown entity field")
        require(not any(i==ident and (field.startswith(f+".") or f.startswith(field+".")) for i,f in updated), "overlapping field changes")
        obj,key=field_container(by_id[ident],field)
        require(field_digest(obj,key)==change["before_sha256"],"field precondition failed")
        require(key not in obj or compact(obj[key])!=compact(change["value"]), "unchanged field")
        obj[key]=change["value"]
        updated.add((ident,field))
    for row in ledger["new_nodes"]:
        evidence(row)
        new=row["entity"]
        require(set(new)=={"id","name","types","description","attributes"} and HEX_ID.fullmatch(new["id"])
                and new["id"] not in by_id and isinstance(new["name"],str) and new["name"].strip()
                and isinstance(new["types"],list) and new["types"] and set(new["types"])<=type_ids
                and isinstance(new["attributes"],dict), "invalid or duplicate added entity")
        graph["entities"].append(new)
        by_id[new["id"]]=new
    positions={}
    for i,r in enumerate(graph["relations"]):
        positions.setdefault(triplet(r),[]).append(i)
    remove=set()
    for row in ledger["remove_relations"]:
        evidence(row)
        key=(row["from"],row["type"],row["to"])
        hit=positions.get(key,[])
        require(len(hit)==1 and hit[0] not in remove and sha256(compact(graph["relations"][hit[0]]))==row["before_sha256"],"relation removal precondition failed")
        remove.add(hit[0])
    graph["relations"]=[r for i,r in enumerate(graph["relations"]) if i not in remove]
    live={triplet(r) for r in graph["relations"]}
    known_ids={r["id"] for r in graph["relations"] if "id" in r}
    for row in ledger["add_relations"]:
        evidence(row)
        a,t,b=row["from"],row["type"],row["to"]
        require(a in by_id and b in by_id and t in rel_types and a!=b and (a,t,b) not in live,f"invalid or duplicate relation {a}|{t}|{b}")
        rid=relation_id(a,t,b)
        require(rid not in known_ids,"relation identifier collision")
        graph["relations"].append({"id":rid,"type":t,"from":a,"to":b,"attributes":[]})
        live.add((a,t,b));known_ids.add(rid)
    graph["space"]["version"]="v117"
    graph["space"]["note"]="Révision de couverture v117 : extraction, ancrages et relations documentées dans les sections sous-représentées ; thèse déposée inchangée. Voir le journal de révision."
    graph["space"]["entity_count"]=len(graph["entities"])
    graph["space"]["relation_count"]=len(graph["relations"])
    after=integrity(graph, 2297+len(ledger["new_nodes"]),20204-len(remove)+len(ledger["add_relations"]))
    require(after["ids"][:2297]==before["ids"],"historical ID/order changed")
    require(not (after["dangling"]-before["dangling"]), "new dangling relation")
    require(set(after["ids"]) <= {i for r in graph["relations"] for i in (r["from"],r["to"])}, "new isolated entity")
    require(not (after["duplicates"]-before["duplicates"]), "new duplicate triplet")
    require(not (after["homonyms"]-before["homonyms"]), "new exact same-type homonym")
    require(all(sha256(compact(graph[k]))==v for k,v in immutable.items()),"historical types or operations changed")
    out=serialize(graph)
    if verify_target:
        require(sha256(out)==ledger["target_sha256"],"v117 target hash mismatch")
    return out

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run",action="store_true")
    parser.add_argument("--output",type=Path,default=TARGET)
    args=parser.parse_args()
    base=SOURCE.read_bytes()
    ledger=LEDGER.read_bytes()
    out=apply_revision(base, ledger)
    graph=json.loads(out)
    print(f"v117: {graph['space']['entity_count']} entities, {graph['space']['relation_count']} relations; SHA-256 {sha256(out)}")
    if args.dry_run:
        print("Dry run: no files written.")
    else:
        dst=args.output.resolve()
        require(dst!=SOURCE.resolve(),"refusing source overwrite")
        if dst.exists():
            require(dst.is_file() and dst.read_bytes()==out,"refusing to overwrite different file")
            print("Target already identical.")
        else:
            with dst.open("xb") as f: f.write(out)
    require(SOURCE.read_bytes()==base,"source mutated")
    return 0

if __name__=="__main__":
    try: sys.exit(main())
    except (OSError,ValueError,KeyError,TypeError) as e:
        print("ECHEC :",e,file=sys.stderr);sys.exit(1)
