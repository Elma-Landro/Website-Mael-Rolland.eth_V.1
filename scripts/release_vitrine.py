#!/usr/bin/env python3
"""Validate built public V2, then optionally export a deterministic local archive.

No network, no source-tree export, no hosting configuration, upload or publication.
Use only the fresh public build of build_vitrine.py; never a private Site export.
"""
from __future__ import annotations

import argparse
import calendar
from datetime import date, datetime
import gzip
from hashlib import sha256
from html.parser import HTMLParser
import io
import json
import os
from pathlib import Path, PurePosixPath
import posixpath
import re
import tarfile
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
DATE = ZoneInfo("Europe/Paris")
# Conservative budget below the documented free-plan numbers. Quota semantics
# (recursive directory, blocks, versions and bandwidth) still need confirmation.
MAX_FILES = 500
MAX_BYTES = 1_000_000_000
PAGES = "404 collaborate contact crisis curriculum cv index observatoire rare-pepe soutenance soutenance-edition talks these legal".split()
ROOT_FILES = {f"{p}{s}.html" for p in PAGES for s in ("", "-fr")} | set("""
    graphe.html lecteur.html plan-du-site.html sitemap.html carnet.html carnet-fr.html
    observatoire-recherche.html graphe-observatoire.html
    observatoire-recherche.css observatoire-recherche.js observatoire-recherche-data.js
    graphe-observatoire.css graphe-observatoire.lecture.js graphe-observatoire-index.js
    style.css profil.css accueil.css rare-pepe.css observatoire.css observatoire.js cv-preview.js
    graphe-index.js graphe.lecture.css graphe.lecture.js carnet.css carnet-theme.js media-consent.js media-consent.css
    favicon_16x16.png favicon_32x32.png LICENSE robots.txt llms.txt sitemap.xml .nojekyll
""".split())
MD = {f"assets/MD/{c}{s}.md" for c in "00_introduction 01_chapitre_I 02_chapitre_II 03_chapitre_III 04_conclusion".split() for s in ("_FR_depot", "_EN")} | {"assets/MD/"+p for p in ("05_glossary_EN.md", "05_glossaire_annexes_FR_depot.md", "06_resume_FR_depot.md", "07_bibliographie_FR_depot.md", "lecture.md", "style.css")}
PDFS = {"assets/pdf/"+p for p in (
    "ROLLAND_Mael_These_Complete.pdf", "ROLLAND_Mael_Beyond_the_Codes_EN.pdf",
    "1_Premières_pages.pdf", "2_Tables_des_matieres.pdf", "3_Precautions_ecriture.pdf",
    "4_Introduction_generale.pdf", "5_Chapitre_1.pdf", "6_Chapitre_2.pdf", "7_Chapitre_3.pdf",
    "8_Conclusion_Generale.pdf", "9_Bibliographie.pdf", "10_Annexes.pdf",
    "CV_Mael_Rolland_CNU05.pdf", "CV_Mael_Rolland_CNU19.pdf", "CV_Mael_Rolland_Synthese.pdf",
    "Exposé_soutenance_RM_2024.pdf", "Rapport-de-soutenance-Maël-Rolland.pdf",
    "attestation-doctorat-rolland-mael.pdf", "master2institution-rolland.pdf",
    "master1institution-rolland.pdf", "licence-economie-rolland.pdf", "licence-aes-rolland.pdf",
)}
IMAGES = {"assets/icons/"+p for p in "Bluesky.png Farcaster.png Github.png Lens.png LinkedIn.png Moon.jpg Sun.jpg X.png bitcoinwiki.jpg builtonethereum.png cvedata.jpg eye-pixel.svg pdf-icon.png thesesfr.png".split()} | {"assets/img/"+p for p in (
    "academic-vs-crypto-meme.png", "avatar-closky-mael-rolland.eth.jpg", "avatar-raredesigner-thedyorlab.eth.jpg",
    "rare-pepe/jmpepekeynes.gif", "rare-pepe/skiingpepe.gif", "rare-pepe/vonpepehayek.gif",
    "soutenance-edition.jpeg", *[f"soutenance-edition{i}.jpeg" for i in range(2, 11)],
)}
SPECIAL = {"assets/Mael_Rolland_CV_Court2026.html", "assets/img/cv-preview/manifest.json", "assets/vendor/SHA256SUMS"}
# Explicit name signatures also catch unexpected references in JS and indexes.
RAW = re.compile(r"grc20-these-mael-rolland-v\d+\.json|(?:entity_section_map|section_entities_map|narrative-anchors|section-headings-map|section_overrides)\.json|graphe-atelier\.html|offline-(?:graph|reader|stories)\.js|CV_Mael_Rolland\.pdf|Plaquette_initiation_cryptoV1\.pdf|atelier-crypto-initiation\.png|(?:workshop|atelier)\.html", re.I)
RAW_FIELDS = re.compile(r'"(?:quoteText|interviewNotes|interviewTranscript|privateNotes)"\s*:', re.I)
SAFE_ID = re.compile(r"[A-Za-z0-9-]{1,70}\Z")
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")

class ReleaseError(ValueError):
    pass

def need(ok, explanation):
    if not ok:
        raise ReleaseError(explanation)

def sha(path):
    h = sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024*1024), b""):
            h.update(chunk)
    return h.hexdigest()

def month_after(day):
    y, m = (day.year+1, 1) if day.month == 12 else (day.year, day.month+1)
    return date(y, m, min(day.day, calendar.monthrange(y, m)[1]))

def mirror_policy(catalog, today):
    data = json.loads(catalog.read_text(encoding="utf-8"))
    need(data.get("schema") == 1 and isinstance(data.get("articles"), list), "Carnet catalog scheme absent or unsupported")
    result = {}
    for article in data["articles"]:
        key = article.get("slug", "")
        need(isinstance(key, str) and SLUG.fullmatch(key) and key not in result, "Invalid or repeated Carnet slug")
        kind = article.get("kind")
        need(kind in ("article", "institutional") and type(article.get("mirror_source")) is bool, f"Invalid Carnet source status: {key}")
        first = date.fromisoformat(article["published"])
        # The known Bauwens boundary is a separate assertion, not a mutable date in an index.
        if key == "bauwens":
            need(first == date(2026, 12, 4), "Unexpected original publication date for Bauwens")
        result[key] = kind == "article" and article["mirror_source"] and today >= month_after(first)
    need("bauwens" in result and len(result) >= 7, "Incomplete Carnet original-publication registry")
    return result

def inventory(folder):
    need(folder.is_dir() and not folder.is_symlink() and folder.resolve() == folder.absolute(), "Use a real build directory, not a symlink")
    found = {}
    for path in folder.rglob("*"):
        name = path.relative_to(folder).as_posix()
        need(not path.is_symlink(), f"Symlink in candidate: {name}")
        need(not any(part.startswith('.') for part in PurePosixPath(name).parts) or name == '.nojekyll', f"Hidden source/configuration file or directory: {name}")
        need(path.is_dir() or path.is_file(), f"Nonregular file in candidate: {name}")
        if not path.is_dir():
            need(path.stat().st_nlink == 1, f"Hardlinked file in candidate: {name}")
            found[name] = path
    need("SHA256SUMS" in found, "Fresh build manifest SHA256SUMS missing")
    return found

def checksum_manifest(files):
    rows = {}
    for line in files["SHA256SUMS"].read_text(encoding="utf-8").splitlines():
        match = re.fullmatch(r"([0-9a-f]{64})  (.+)", line)
        need(match, "Malformed root SHA256SUMS")
        digest, name = match.groups()
        need(name not in rows and name != "SHA256SUMS", f"Repeated or self-referencing manifest entry: {name}")
        rows[name] = digest
    need(set(rows) == set(files) - {"SHA256SUMS"}, f"Manifest inventory mismatch: {sorted(set(rows) ^ (set(files)-{'SHA256SUMS'}))}")
    for name in sorted(rows):
        need(sha(files[name]) == rows[name], f"Checksum mismatch: {name}")
    return rows

def notebook_slug(name, policy):
    for slug in sorted(policy, key=len, reverse=True):
        if name in {f"carnet-{slug}.html", f"carnet-{slug}-fr.html", f"assets/MD/carnet/carnet-{slug}.md", f"assets/MD/carnet/carnet-{slug}-fr.md"} or re.fullmatch(r"assets/img/carnet/"+re.escape(slug)+r"(?:-[\w-]+)?\.(?:png|jpe?g|webp|svg)", name, re.I):
            return slug
    return None

def validate_file_names(files, policy, source, catalog_records=None):
    registry={item["slug"]:item for item in (catalog_records or [])}
    notebook_source=source/"assets/MD/carnet-source"
    expected_notebook_images={"assets/img/carnet/"+image for slug,item in registry.items() if policy[slug] for image in item.get("images",[])}
    vendor = {"assets/vendor/"+line.split(maxsplit=1)[1] for line in (source/"assets/vendor/SHA256SUMS").read_text().splitlines()}
    for name in files:
        if name == "SHA256SUMS":
            continue
        need(not RAW.search(name), f"Forbidden raw or obsolete file: {name}")
        slug = notebook_slug(name, policy)
        if slug:
            need(policy[slug], f"Carnet mirror unavailable/not authorized on this date: {slug}")
            if catalog_records is not None:
                if name.startswith("assets/img/carnet/"):
                    need(name in expected_notebook_images, f"Unreviewed notebook image: {name}")
                    original=notebook_source/"images"/Path(name).name
                    need(original.is_file() and sha(files[name])==sha(original), f"Notebook image differs from selected source: {name}")
                elif name.endswith(".md"):
                    original=notebook_source/Path(name).name
                    need(original.is_file() and sha(files[name])==sha(original), f"Notebook text differs from selected source: {name}")
                elif name.endswith(".html"):
                    raw=files[name].read_text(encoding="utf-8")
                    threshold=month_after(date.fromisoformat(registry[slug]["published"])).isoformat()
                    need(f'data-mirror-not-before="{threshold}"' in raw, f"Missing or inconsistent article threshold: {name}")
        else:
            allowed = name in ROOT_FILES | MD | PDFS | IMAGES | SPECIAL | vendor or re.fullmatch(r"assets/img/(?:these-en|these-fr)/p\d{3}\.png", name) or re.fullmatch(r"assets/img/cv-preview/(?:cnu05-[1-8]|cnu19-[1-8]|synthese-[12])\.webp", name)
            need(allowed, f"Unreviewed file (not part of public V2 allowlist): {name}")
        if name in PDFS or name in MD or name in vendor or name in SPECIAL - {"assets/Mael_Rolland_CV_Court2026.html"}:
            need((source/name).is_file() and sha(files[name]) == sha(source/name), f"Public document differs from reviewed source: {name}")
    if catalog_records is not None:
        need(expected_notebook_images=={n for n in files if n.startswith("assets/img/carnet/")}, "Notebook image inventory differs from selected originals")
    for slug, permitted in policy.items():
        required = {f"carnet-{slug}.html", f"carnet-{slug}-fr.html", f"assets/MD/carnet/carnet-{slug}.md", f"assets/MD/carnet/carnet-{slug}-fr.md"}
        need((required <= files.keys()) if permitted else not(required & files.keys()), f"Incomplete or unavailable mirror pair: {slug}")
    need({"index.html","index-fr.html","legal.html","legal-fr.html","lecteur.html","graphe.html","graphe-index.js","carnet.html","carnet-fr.html","robots.txt","llms.txt","sitemap.xml","observatoire-recherche.html","observatoire-recherche-data.js","graphe-observatoire.html","graphe-observatoire-index.js"} <= files.keys(), "Public V2 entry points or discovery missing")
    need(sha(files["assets/pdf/ROLLAND_Mael_These_Complete.pdf"]) == "563f2c58aec4980983279ab7d37ab2f427c5d3e4abc0d156466a9365a0e46652", "Deposited French thesis checksum changed")

def projection(path):
    source = path.read_text(encoding="utf-8")
    match = re.fullmatch(r"window\.grapheIndex = (\{.*\});\s*", source, re.S)
    need(match, "Projection must be data-only JSON assignment")
    data = json.loads(match[1])
    required = {"projectionFormat","version","nodes","links","anchors","reviewOmitted","supplementOmitted","policyOmitted","collapsedRelations"}
    need(required <= data.keys() and set(data) <= required | {"reviewedLinks"}, "Unexpected projection keys; review before adding data")
    need(data["projectionFormat"] in ("consultation-projection-v1", "consultation-projection-v2"), "Unknown projection format")
    need((data["projectionFormat"] == "consultation-projection-v2") == ("reviewedLinks" in data), "Reviewed links must accompany v2, and only v2")
    need(isinstance(data["version"], str) and re.fullmatch(r"v\d+",data["version"]), "Unknown source graph version")
    nodes = data["nodes"]
    need(isinstance(nodes,list) and 0 < len(nodes) < 2293, "Projection missing or unexpectedly equals/exceeds raw graph")
    seen = set()
    person_indices, reference_indices = set(), set()
    for i, n in enumerate(nodes):
        need(isinstance(n,list) and len(n)==6, "Unexpected node payload")
        key, kind, label, basis, secondary, page = n
        need(isinstance(key,str) and SAFE_ID.fullmatch(key) and key not in seen, "Bad or duplicate public node identifier")
        seen.add(key)
        need(all(isinstance(s,str) and 0 < len(s) <= 180 for s in (kind,label,basis)), "Unexpected node text length/type")
        need(not any(token in kind.casefold() for token in ("interview","primarysource")), "Raw source/interview-like node")
        need("@" not in label and not re.search(r"(?:\+33\s?|\b0)[1-9](?:[ .-]?\d{2}){4}\b",label), "Unexpected contact identifier in projection")
        if kind in {"Person","Reference"}:
            need(data["projectionFormat"]=="consultation-projection-v2" and basis==("acteur-public-revu" if kind=="Person" else "reference-mention") and type(page) is int and not secondary, "Actor or bibliography label must be explicitly reviewed and page-located")
            (person_indices if kind=="Person" else reference_indices).add(i)
        need(isinstance(secondary,list) and all(isinstance(s,str) and len(s)<=60 for s in secondary), "Unexpected secondary kinds")
        need(page is None or type(page) is int and 1 <= page <= 500, "Invalid documentary page")
        if kind == "SourceQuote":
            need(type(page) is int and label == f"Repère PDF · p. {page}", "Quote marker contains non-generic text")
    link_keys = set()
    for edge in data["links"]:
        need(isinstance(edge,list) and len(edge)==3, "Unexpected edge payload")
        need(all(type(i) is int and 0<=i<len(nodes) for i in edge[:2]) and isinstance(edge[2],str) and 0<len(edge[2])<=100, "Bad projection edge")
        need(not any(i in reference_indices for i in edge[:2]), "Bibliographic mention cannot imply a relation")
        link_keys.add(tuple(edge))
    reviewed_keys=set()
    for row in data.get("reviewedLinks",[]):
        need(isinstance(row,list) and len(row)==4 and tuple(row[:3]) in link_keys and tuple(row[:3]) not in reviewed_keys, "Reviewed evidence must identify one visible relation")
        pages=row[3]
        need(isinstance(pages,list) and bool(pages) and all(type(p) is int and 1<=p<=382 for p in pages) and pages==sorted(set(pages)), "Reviewed evidence must give printed page(s) only")
        reviewed_keys.add(tuple(row[:3]))
    need(all(edge in reviewed_keys for edge in link_keys if edge[0] in person_indices or edge[1] in person_indices), "An actor relation lacks explicitly reviewed page evidence")
    for anchor in data["anchors"]:
        need(isinstance(anchor,list) and len(anchor)==3 and all(isinstance(v,str) and SAFE_ID.fullmatch(v) for v in anchor), "Bad projection anchor payload")
    return {"nodes":len(nodes),"links":len(data["links"]),"reviewed_links":len(reviewed_keys)}

class PageLinks(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links=[]; self.templates=0; self.consent=0; self.details=[]; self.active=[]; self.canonical=[]; self.noindex=False; self.csp=[]
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag=="details":
            self.details.append("data-vitrine-consent" in a)
            self.consent += self.details[-1]
        if tag=="template": self.templates+=1
        if tag=="meta" and (a.get("http-equiv") or "").lower()=="content-security-policy": self.csp.append(a.get("content") or "")
        if tag=="meta" and (a.get("name") or "").lower()=="robots" and "noindex" in (a.get("content") or "").lower(): self.noindex=True
        if tag=="link" and a.get("rel")=="canonical": self.canonical.append(a.get("href"))
        if a.get("srcset"):
            for item in a["srcset"].split(","):
                value=item.strip().split()[0] if item.strip() else ""
                if value:
                    self.links.append(value)
                    u=urlsplit(value)
                    if (u.netloc or u.scheme in {"http","https"}) and not (self.templates and self.consent and tag=="source"):
                        self.active.append((tag,"srcset",value))
        for attr in ("src","href","poster","action","data"):
            value=a.get(attr)
            if not value: continue
            self.links.append(value)
            split=urlsplit(value)
            remote=bool(split.netloc or split.scheme in {"http","https"})
            load = attr in {"src","poster","data"} or attr=="href" and tag=="link" and a.get("rel") in {"stylesheet","preload","prefetch","preconnect","dns-prefetch","modulepreload","icon"} or attr=="action"
            if remote and load and not (self.templates and self.consent and tag in {"iframe","video","source"}): self.active.append((tag,attr,value))
    def handle_endtag(self,tag):
        if tag=="template": self.templates=max(0,self.templates-1)
        if tag=="details" and self.details: self.consent-=self.details.pop()

def validate_links(files, base):
    prefix=base.rstrip('/')+'/'
    need(urlsplit(base).scheme=="https" and urlsplit(base).netloc and not urlsplit(base).query and not urlsplit(base).fragment and not (urlsplit(base).hostname or '').endswith('chatgpt.site'), "Provide the intended public HTTPS base, not a preview URL")
    for name,path in sorted(files.items()):
        if name == "SHA256SUMS" or name.startswith("assets/vendor/") or path.suffix.lower() not in {".html",".md",".js",".mjs",".css",".json",".xml",".txt"}: continue
        content=path.read_text(encoding="utf-8")
        need(not RAW.search(content) and not RAW_FIELDS.search(content), f"Raw, sensitive-shape or obsolete reference in {name}")
        need("https://formsubmit.co/" not in content, f"Unapproved external form in {name}")
        urls=[]
        if path.suffix==".html":
            page=PageLinks(); page.feed(content)
            need(not page.active, f"External load before consent in {name}: {[(x[0],x[1]) for x in page.active]}")
            if '/' not in name and not name.startswith('404'):
                if name in {"observatoire-recherche.html", "graphe-observatoire.html"}:
                    need(page.noindex and not page.canonical, f"Research WIP must be excluded from indexing: {name}")
                    # Defense in depth: no inline scripts, arbitrary remote resources,
                    # forms, embeds, or base rebinding. Graph geometry uses local inline styles.
                    expected_csp = "default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; font-src 'self'; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'none'; form-action 'none'"
                    need(page.csp == [expected_csp], f"Missing or relaxed research CSP: {name}")
                else:
                    need(not page.noindex or name.startswith('carnet-'), f"Private-preview metadata in {name}")
                    need(page.canonical == [prefix+name] or name.startswith('carnet-') and len(page.canonical)==1, f"Missing or incorrect canonical in {name}")
            urls=page.links
        elif path.suffix==".css":
            urls=[v.strip().strip("\"'") for v in re.findall(r"url\(([^)]+)\)",content,re.I)]
            urls+=re.findall(r"@import\s+[\"']([^\"']+)[\"']",content,re.I)
            need(not any((urlsplit(v).netloc or urlsplit(v).scheme in {"http","https"}) for v in urls), f"Remote CSS load: {name}")
        elif name=="llms.txt": urls=re.findall(r"\]\(([^)\s]+)\)",content)
        elif name=="sitemap.xml":
            doc=ET.fromstring(content)
            urls=[e.text for e in doc.findall("{*}url/{*}loc")]+[e.attrib["href"] for e in doc.findall("{*}url/{*}link")]
            need(all(u and u.startswith(prefix) for u in urls), "Sitemap references a different base URL")
        for url in urls:
            if not url: continue
            parsed=urlsplit(url)
            if url.startswith(prefix):
                value=unquote(urlsplit(url[len(prefix):]).path)
                dest=value or "index.html"
            elif parsed.scheme or parsed.netloc: continue
            else:
                value=unquote(parsed.path)
                if not value: continue
                need(not value.startswith('/'), f"Origin-root path breaks IPFS directory gateways: {name}")
                dest=posixpath.normpath(posixpath.join(posixpath.dirname(name),value))
            need(dest in files, f"Missing local target: {name} -> {dest}")
    need(re.search(r"(?im)^\s*Disallow:\s*/\s*$",files["robots.txt"].read_text()) is None, "Robots policy is for private preview")

def gate(folder, source, base, today=None):
    today = today or datetime.now(DATE).date()
    files=inventory(folder)
    need(len(files)<=MAX_FILES, f"File count exceeds provisional Kura ceiling ({MAX_FILES})")
    size=sum(p.stat().st_size for p in files.values())
    need(size<=MAX_BYTES, f"Payload exceeds provisional Kura ceiling ({MAX_BYTES} bytes)")
    rows=checksum_manifest(files)
    for name in files:
        need(not RAW.search(name), f"Forbidden raw or obsolete file: {name}")
    catalog=source/"assets/MD/carnet-source/catalog.json"
    policy=mirror_policy(catalog,today)
    records=json.loads(catalog.read_text(encoding="utf-8"))["articles"]
    validate_file_names(files,policy,source,records)
    counts=projection(files["graphe-index.js"])
    from observatoire_research_gate import validate_research
    counts["observatoire_documentaire"] = validate_research(folder, source)
    validate_links(files,base)
    return {"date_paris":today.isoformat(),"files":len(files),"bytes":size,"sha256_manifest":sha(files["SHA256SUMS"]),"projection":counts,"mirror_slugs":[s for s,p in policy.items() if p]}, files, rows

def archive(target, files, rows):
    need(not target.exists(), "Archive target already exists; choose a fresh name")
    # Open exclusive, deterministic gzip headers, tar metadata and sorted paths.
    # Recheck bytes while writing to detect concurrent build changes.
    created=False
    manifest_digest=sha(files["SHA256SUMS"])
    try:
        with target.open("xb") as raw:
            created=True
            with gzip.GzipFile(filename="",mode="wb",fileobj=raw,mtime=0) as compressed:
                with tarfile.open(fileobj=compressed,mode="w",format=tarfile.PAX_FORMAT) as tar:
                    for name,path in sorted(files.items()):
                        payload=path.read_bytes()
                        need(sha256(payload).hexdigest()==(rows[name] if name in rows else manifest_digest), f"Candidate changed during export: {name}")
                        info=tarfile.TarInfo(name); info.size=len(payload); info.mode=0o644; info.mtime=0
                        tar.addfile(info,io.BytesIO(payload))
    except BaseException:
        if created: target.unlink(missing_ok=True)
        raise
    return sha(target)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("build",type=Path,help="Fresh built public directory")
    p.add_argument("--base-url",required=True,help="Intended public canonical HTTPS base")
    p.add_argument("--archive",type=Path,help="Optional new .tar.gz outside the checkout/build; never uploaded")
    args=p.parse_args()
    try:
        folder=Path(os.path.abspath(args.build))
        need(not folder.is_relative_to(ROOT/".git"), "Invalid source tree path")
        report,files,rows=gate(folder,ROOT,args.base_url.rstrip('/'))
        if args.archive:
            dest=Path(os.path.abspath(args.archive))
            need(dest.name.endswith('.tar.gz') and not dest.is_relative_to(folder) and not dest.is_relative_to(ROOT), "Archive must be a new .tar.gz outside build and source checkout")
            report["archive_sha256"]=archive(dest,files,rows)
        print(json.dumps(report,ensure_ascii=False,indent=2))
        print("PASS technical candidate only; editorial/legal/hosting review and explicit release approval remain.")
    except (ReleaseError,OSError,ValueError,KeyError,TypeError) as e:
        p.exit(2,f"BLOCKED: {e}\n")

if __name__ == "__main__": main()
