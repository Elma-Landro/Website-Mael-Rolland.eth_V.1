#!/usr/bin/env python3
"""Conservative, read-only public graph projection, specifically pinned to v116.

No canonical graph attributes/descriptions/quotes are serialized. A term being
attested in the deposited PDF is a publication-scope check, not an evidentiary
check. The old V2 route/pick identifiers are an explicit additional scope
proposal; all types must still meet the allowlist. Public actor names are restricted to the explicit reviewed ledger; interview nodes are never emitted.
The trace is an exclusion ledger, not proof that remaining relations are correct.
"""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
GRAPH = "grc20-these-mael-rolland-v116.json"
ANCHORS = "narrative-anchors.json"
PDF = "assets/pdf/ROLLAND_Mael_These_Complete.pdf"
TRACE = "workshop/decisions/traces/2027-01-02-v116-consultation-exclusions.json"
SUPPLEMENT = "workshop/decisions/traces/2027-01-02-v116-consultation-holds.json"
INDEX = "graphe-index.js"
GRAPH_DIGEST = "9752bcea40ab1c420b2cebd0c1438eede1bfd1fbf9e0633fdb59cccba0011472"
PDF_DIGEST = "563f2c58aec4980983279ab7d37ab2f427c5d3e4abc0d156466a9365a0e46652"
SCOPE = "consultation-projection-v2"
REVIEW = "workshop/decisions/traces/2027-01-02-v116-consultation-public-review.json"
LOCATORS = "workshop/decisions/traces/2027-01-02-v116-consultation-page-locators.json"
# Exact list of scope-eligible, already proposed V2 route/pick/label keys.
# Awemany (Person) intentionally excluded; no other actor/editorial node is
# silently promoted by adding a JS note. Review this list before publication.
CURATED = set("""a078b1b2 d35d720e 2956b3b8 c74c47ca b5d55107 5d620327
db9a125c ed7b68ee a444085b a432cc76 fba623af 6baa8059 a22f20ae
73b638dd 68c65928 5cf3c3e7 a34001a6 d337ebdb 4ceab8fe 92b00fd0
6b444dfd c4eab4f4 e2cdb978 4d915f21 11991548 2f54deb5 ae7be15c
e277c6d6 ccc4ed32 c9c3add8 df405dcd 444d654c 6b64e268 a2c452a7
179eaeed 6c2bbf0e 5b5935bc 89663a26 ac80b824 e22205f3 923f4b0f
9c3c6d95 143db183 73712fc1 896a139f 55b52150 1457c3a1 0c0929e6
cf8cf57a 9e4e4669 de6da7fa""".split())
KINDS = set("""Concept InfrastructureEvent ThesisSection CrisisEvent Capability
StakeholderCategory ActorNonHuman Organization InfrastructureSegment Protocol
Institution TheoreticFramework Method ProtocolChange GovernanceArena ActorGroup
ProtocolProposal CoreConcept CrisisPhase Argument InfrastructureDomain
GovernanceConflict SoftwareClient Chapter NarrativeCluster GovernanceProcess
TechnicalConcept DevelopmentPhase PlatformService MonetaryObject NativeFormula
Marketplace SecondaryConcept StakeholderGroup ConceptTechnical DoctoralThesis
CodeRepository SmartContract ChapterSection AnalyticClaim HardwareDevice
MediaOutlet""".split())

def exact_fold(text):
    folded = unicodedata.normalize("NFKD", text.casefold().replace("œ","oe").replace("æ","ae"))
    return " ".join(re.sub(r"[^a-z0-9]+", " ", "".join(c for c in folded if not unicodedata.combining(c))).split())

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def verified_page_index(root):
    ledger = json.loads((root / LOCATORS).read_text())
    if (ledger.get("schema"),ledger.get("sourceSha256"),ledger.get("sourcePdfSha256")) != ("consultation-page-locators-v2",GRAPH_DIGEST,PDF_DIGEST):
        raise ValueError("Page locator evidence changed")
    pages=ledger["pages"]
    if len(pages)!=128 or any(type(p) is not int or not 1<=p<=382 for p in pages.values()):
        raise ValueError("Expected 128 single-page strict locators")
    return pages


def resolve_exclusions(graph, trace, expected=42):
    """Match stable from/predicate/to, not id alone: some trace rows lack id."""
    relnames = {r["id"]:r["name"] for r in graph["relation_types"]}
    by_key = {}
    by_id = {}
    for position, rel in enumerate(graph["relations"]):
        triplet = (rel["from"], relnames[rel["type"]], rel["to"])
        by_key.setdefault(triplet, []).append(position)
        if "id" in rel:
            by_id[rel["id"]] = (position,triplet)
    omitted = set()
    for row in trace["displayReview"]:
        if row.get("reason") == "missing_from":
            rel_id = row["id"]
            found = by_id.get(rel_id)
            if not found or (found[1][0],found[1][2]) != (row["from"],row["to"]):
                raise ValueError("Orphan trace does not match canonical graph")
            chosen = found[0]
        else:
            triplet = (row["from"],row["predicate"],row["to"])
            hit = by_key.get(triplet, [])
            if len(hit) != 1 or ("id" in row and row["id"] != graph["relations"][hit[0]].get("id")):
                raise ValueError("Trace requires unique re-resolution")
            chosen = hit[0]
        if "indexZeroBased" in row and row["indexZeroBased"] != chosen:
            raise ValueError("Pinned review position does not match triplet")
        if chosen in omitted:
            raise ValueError("Repeated excluded trace relation")
        omitted.add(chosen)
    if len(omitted) != expected:
        raise ValueError("Unexpected review trace; refresh with scientific reviewer")
    return omitted

# Unreviewed history, causation, creation, and proof predicates are unsafe as
# public graph assertions. Scope choice, not a verdict on each relation.
STRONG_CAUSAL = set("""inspired by|triggers|triggers escalation of|created|caused crisis|precursor of|fork of|enables|results in|drives demand|creates centralization pressure|modification resolves crisis (BIP)|decision_emerges_from|contributes to|initiated by""".split("|"))
PROOF_LABELS = set("""demonstrates|demonstrated by|refuted by|evidenced by|supports concept|quote supports|supported by quote|supports""".split("|"))
# Only a manually reviewed relation can override family or newly-reviewed-node gating.
ALLOWED_REVIEW_PREDICATES = {"initiated by","participates in","mentions actor","affiliated with",
                             "has governance process","governed object","held in","alternative proposal",
                             "part of","appears in section","has section","chapter of","section of","cited in",
                             "exemplified by","studies case","applied to","has concept","has chapter"}
def publication_predicate(predicate, source_kind, target_kind, triplet, reviewed):
    if triplet in reviewed:
        return predicate
    if predicate in STRONG_CAUSAL or "Person" in (source_kind,target_kind):
        return None
    if "SourceQuote" in (source_kind,target_kind):
        return "documentary marker"
    if predicate in PROOF_LABELS:
        return None
    return predicate

def review_data(graph, ledger, excluded):
    if (ledger.get("schema"),ledger.get("sourceSha256"),ledger.get("sourcePdfSha256")) != ("consultation-public-review-v1",GRAPH_DIGEST,PDF_DIGEST):
        raise ValueError("Public review ledger mismatch")
    entities={e["id"]:e for e in graph["entities"]}
    kinds={t["id"]:t["name"] for t in graph["types"]}
    predicates={t["id"]:t["name"] for t in graph["relation_types"]}
    by_id={r.get("id"):(p,r) for p,r in enumerate(graph["relations"]) if r.get("id")}
    nodes={}
    links={}
    valid_pages=lambda pages: bool(pages) and pages==sorted(set(pages)) and all(type(p) is int and 1<=p<=382 for p in pages)
    for n in ledger["nodes"]:
        if n["id"] in nodes or n["id"] not in entities or not valid_pages(n["pages"]):
            raise ValueError("Public node locator mismatch")
        e=entities[n["id"]]
        if e["name"]!=n["label"] or kinds[e["types"][0]]!=n["kind"] or len(e["types"])!=1:
            raise ValueError("Public node differs from canonical label or type")
        if (not isinstance(n.get("displayLabel",n["label"]),str) or
                "@" in n.get("displayLabel",n["label"]) or
                re.search(r"\b(entretien|interview|verbatim|pseudonyme)\b",exact_fold(n.get("displayLabel",n["label"])))):
            raise ValueError("Unsafe reviewed label")
        if n["kind"]=="Person":
            if n["basis"]!="acteur-public-revu": raise ValueError("Person type must be explicitly reviewed")
        elif n["kind"]=="Reference":
            if n["basis"]!="reference-mention" or n.get("displayLabel"): raise ValueError("Reference mention only")
        elif n["kind"] not in KINDS or n["basis"]!="repere-public-revu":
            raise ValueError("Only positive-scope explicitly reviewed public nodes")
        nodes[n["id"]]=n
    for row in ledger["links"]:
        if "id" in row:
            pos,rel=by_id[row["id"]]
        else:
            pos=row["indexZeroBased"]
            rel=graph["relations"][pos]
            if rel.get("id"): raise ValueError("ID-less reviewed relation unexpectedly has ID")
            matches=[r for r in graph["relations"]
                     if (r["from"],predicates[r["type"]],r["to"])==(row["source"],row["predicate"],row["target"])]
            if len(matches)!=1: raise ValueError("ID-less reviewed triplet not unique")
        key=(row["source"],row["predicate"],row["target"])
        if (rel["from"],predicates[rel["type"]],rel["to"])!=key or key in links or pos in excluded:
            raise ValueError("Reviewed link does not match canonical triplet or is excluded")
        if "Reference" in (kinds[entities[row["source"]]["types"][0]],kinds[entities[row["target"]]["types"][0]]):
            raise ValueError("A bibliographic mention must not imply a relation or attribution")
        if row["predicate"] not in ALLOWED_REVIEW_PREDICATES or not valid_pages(row["pages"]):
            raise ValueError("Unapproved relation family or locator")
        links[key]=row["pages"]
    return nodes,links


def project(graph, anchors, located, trace, supplement, deposited_text, ledger):
    if graph["space"]["version"] != "v116" or trace.get("sourceSha256") != GRAPH_DIGEST:
        raise ValueError("A different canonical graph requires scope review")
    kinds = {t["id"]:t["name"] for t in graph["types"]}
    relnames = {t["id"]:t["name"] for t in graph["relation_types"]}
    entities = {e["id"]:e for e in graph["entities"]}
    if supplement.get("sourceSha256") != GRAPH_DIGEST or supplement.get("sourcePdfSha256") != PDF_DIGEST:
        raise ValueError("Supplemental review ledger must match graph and PDF")
    previous_excluded = resolve_exclusions(graph, trace)
    newly_excluded = resolve_exclusions(graph, supplement, expected=563)
    if previous_excluded & newly_excluded:
        raise ValueError("Duplicate relation between exclusion ledgers")
    excluded = previous_excluded | newly_excluded
    body = " " + exact_fold(deposited_text) + " "
    nodes, positions = [], {}
    checked_curated = set()
    reviewed_nodes, reviewed = review_data(graph,ledger,excluded)
    restricted_review_ids=set()
    pages=[" "+exact_fold(page)+" " for page in deposited_text.split("\f")]
    for e in graph["entities"]:
        key = e["id"][:8]
        kinds_of_e = [kinds[t] for t in e["types"]]
        label = e["name"]
        if e["id"] in reviewed_nodes:
            n=reviewed_nodes[e["id"]]
            if n["kind"]=="Reference" and not all((" "+exact_fold(label)+" ") in pages[p] for p in n["pages"]):
                raise ValueError("Reference label no longer matches the specified deposited page")
            # Keep prior public-scope links (still provisional) where the
            # entity already passed the previous independent positive gate.
            label_fold=exact_fold(label)
            eligible_before=set(kinds_of_e)<=KINDS and (key in CURATED or
                (kinds_of_e[0]!="NativeFormula" and len(label_fold)>=3 and (" "+label_fold+" ") in body))
            if key in CURATED: checked_curated.add(key)
            if not eligible_before or n.get("displayLabel"): restricted_review_ids.add(e["id"])
            positions[e["id"]] = len(nodes)
            nodes.append([e["id"],n["kind"],n.get("displayLabel",label),n["basis"],[],n["pages"][0]])
            continue
        if not isinstance(label,str) or not set(kinds_of_e) <= KINDS:
            continue
        label_fold = exact_fold(label)
        # Exclude contact identifiers and explicit interview labels also from
        # otherwise eligible type categories. All non-allowlisted types fail closed.
        if ("@" in label or re.search(r"(?:\+33\s?|\b0)[1-9](?:[ .-]?\d{2}){4}\b",label)
            or re.search(r"\b(entretien|interview|verbatim|pseudonyme)\b",label_fold)):
            continue
        if key in CURATED:
            checked_curated.add(key)
            basis = "piste-v2"
        elif (kinds_of_e[0] != "NativeFormula" and len(label_fold) >= 3
              and (" " + label_fold + " ") in body):
            basis = "terme-localise"
        else:
            continue
        positions[e["id"]] = len(nodes)
        nodes.append([e["id"],kinds_of_e[0],label,basis,kinds_of_e[1:],None])
    if checked_curated != CURATED:
        raise ValueError("Previously proposed V2 entry no longer passes scope gate")

    # Generic location markers only, and only if a relation to a visible node
    # survives the review trace. No quote title, transcription, speaker or
    # source metadata from the canonical graph is emitted.
    candidates = set()
    for position, rel in enumerate(graph["relations"]):
        if position in excluded:
            continue
        left,right = rel["from"],rel["to"]
        if relnames[rel["type"]] in STRONG_CAUSAL:
            continue
        if left in positions and left not in restricted_review_ids and right in located:
            candidates.add(right)
        if right in positions and right not in restricted_review_ids and left in located:
            candidates.add(left)
    for quote_id in sorted(candidates):
        if quote_id not in entities or quote_id in positions:
            continue
        types = {kinds[t] for t in entities[quote_id]["types"]}
        printed = located[quote_id]
        if types != {"SourceQuote"} or type(printed) is not int or not 1 <= printed <= 454:
            continue
        positions[quote_id] = len(nodes)
        nodes.append([quote_id,"SourceQuote","Repère PDF · p. "+str(printed),"page-localisee",[],printed])

    links, seen_markers = [], set()
    reviewed_links = []
    withheld_policy, collapsed = 0, 0
    for position, rel in enumerate(graph["relations"]):
        if position in excluded or rel["from"] not in positions or rel["to"] not in positions:
            continue
        i,j = positions[rel["from"]],positions[rel["to"]]
        raw_predicate = relnames[rel["type"]]
        triplet = (rel["from"],raw_predicate,rel["to"])
        # Reviewed new endpoints expose only explicitly reviewed relationships.
        # Existing exact public names can keep their previous provisional links.
        if (rel["from"] in restricted_review_ids or rel["to"] in restricted_review_ids) and triplet not in reviewed:
            withheld_policy += 1
            continue
        emitted = publication_predicate(raw_predicate,nodes[i][1],nodes[j][1],triplet,reviewed)
        if emitted is None:
            withheld_policy += 1
            continue
        if emitted == "documentary marker":
            i,j = sorted([i,j])
            if (i,j) in seen_markers:
                collapsed += 1
                continue
            seen_markers.add((i,j))
        # Non-marker predicates remain provisional labels, not validated
        # directions of causality. Exact duplicate scope links are now deduped.
        links.append([i,j,emitted])
        if triplet in reviewed:
            reviewed_links.append([i,j,emitted,reviewed[triplet]])
    before = len(links)
    links = [list(row) for row in dict.fromkeys(tuple(row) for row in links)]
    collapsed += before-len(links)
    if len(reviewed_links)!=len(reviewed):
        raise ValueError("Reviewed relation endpoint is outside the public projection")
    kept_anchors = []
    for marker in anchors["anchors"]:
        a,b = marker["primaryEntityId"], marker["sourceQuoteId"]
        if a in positions and b in positions and nodes[positions[b]][1] == "SourceQuote":
            kept_anchors.append([marker["id"],a,b])
    return {"projectionFormat":SCOPE,"version":"v116","nodes":nodes,"links":links,
            "anchors":kept_anchors,"reviewedLinks":reviewed_links,"reviewOmitted":len(previous_excluded),
            "supplementOmitted":len(newly_excluded),"policyOmitted":withheld_policy,
            "collapsedRelations":collapsed}

def load_inputs(root=ROOT, located=None):
    if sha(root/GRAPH) != GRAPH_DIGEST or sha(root/PDF) != PDF_DIGEST:
        raise ValueError("Canonical graph or deposited thesis changed; scope review required")
    if located is None:
        located = verified_page_index(root)
    graph = json.loads((root/GRAPH).read_text())
    anchors = json.loads((root/ANCHORS).read_text())
    trace = json.loads((root/TRACE).read_text())
    supplement = json.loads((root/SUPPLEMENT).read_text())
    thesis = subprocess.check_output(["pdftotext","-layout",str(root/PDF),"-"],encoding="utf-8")
    ledger=json.loads((root/REVIEW).read_text())
    return graph,anchors,located,trace,supplement,thesis,ledger

def write_index(target, root=ROOT):
    data = project(*load_inputs(root))
    # JSON inside an external JS asset (works on file:// as well).
    payload = json.dumps(data,ensure_ascii=False,separators=(",",":"))
    (target/INDEX).write_text("window.grapheIndex = "+payload+";\n")
    return data
