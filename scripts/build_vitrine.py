#!/usr/bin/env python3
"""Build a static public directory only. No deployment, network or payment."""
import argparse
import hashlib
import json
from html.parser import HTMLParser
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree
from vitrine_discovery import apply_discovery, private_site, TEXT_FILES, WIP_PAGES

from build_cv_previews import preview_paths
from vitrine_graph_projection import GRAPH, ANCHORS, INDEX, write_index

ROOT = Path(__file__).resolve().parents[1]
PAGES = ("404 collaborate contact crisis curriculum cv index observatoire "
         "rare-pepe soutenance soutenance-edition talks these").split()
ONE = "graphe lecteur plan-du-site sitemap".split() + sorted(p.removesuffix(".html") for p in WIP_PAGES)
OWNER_GRAPH_FILES = [GRAPH, ANCHORS, "section-headings-map.json", "section_entities_map.json",
                     "section_overrides.json", "story-presets.mjs", "sections.helpers.js"]
FILES = """style.css profil.css accueil.css rare-pepe.css observatoire.css
observatoire.js sitemap.xml cv-preview.js graphe.lecture.css graphe.lecture.js
observatoire-recherche.css observatoire-recherche.js observatoire-recherche-data.js
graphe-observatoire.css graphe-observatoire.lecture.js graphe-observatoire-index.js
favicon_16x16.png favicon_32x32.png assets/Mael_Rolland_CV_Court2026.html
assets/MD/lecture.md assets/MD/05_glossary_EN.md assets/MD/05_glossaire_annexes_FR_depot.md assets/MD/06_resume_FR_depot.md
assets/MD/07_bibliographie_FR_depot.md assets/MD/style.css LICENSE robots.txt llms.txt""".split()
CHAPTERS = "00_introduction 01_chapitre_I 02_chapitre_II 03_chapitre_III 04_conclusion".split()
BASE = "https://elma-landro.github.io/Website-Mael-Rolland.eth_V.1"
FORBIDDEN = ("05_glossary_appendix_en.md", "CV_Mael_Rolland.pdf",
             "Plaquette_initiation_cryptoV1.pdf", "atelier-crypto-initiation.png",
             "atelier.html", "workshop.html")
PDF = "assets/pdf/ROLLAND_Mael_These_Complete.pdf"
# Explicitly reviewed published document names; no arbitrary PDFs from links.
PUBLIC_PDFS = {
    PDF, "assets/pdf/ROLLAND_Mael_Beyond_the_Codes_EN.pdf",
    *["assets/pdf/" + title for title in (
        "1_Premières_pages.pdf", "2_Tables_des_matieres.pdf",
        "3_Precautions_ecriture.pdf", "4_Introduction_generale.pdf",
        "5_Chapitre_1.pdf", "6_Chapitre_2.pdf", "7_Chapitre_3.pdf",
        "8_Conclusion_Generale.pdf", "9_Bibliographie.pdf", "10_Annexes.pdf",
        "CV_Mael_Rolland_CNU05.pdf", "CV_Mael_Rolland_CNU19.pdf",
        "CV_Mael_Rolland_Synthese.pdf", "Exposé_soutenance_RM_2024.pdf",
        "Rapport-de-soutenance-Maël-Rolland.pdf",
        "attestation-doctorat-rolland-mael.pdf", "master2institution-rolland.pdf",
        "master1institution-rolland.pdf", "licence-economie-rolland.pdf",
        "licence-aes-rolland.pdf",
    )],
}

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

class Assets(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.ids = set(), set()

    def handle_starttag(self, tag, attrs):
        at = dict(attrs)
        if at.get("id"):
            self.ids.add(at["id"])
        for attr in ("src", "href", "poster"):
            if not at.get(attr):
                continue
            url = urlsplit(at[attr])
            if not url.scheme and not url.netloc:
                self.links.add((unquote(url.path), unquote(url.fragment)))

def rendered_source(filename, owner_graph):
    source = (ROOT / filename).read_text()
    if filename == "graphe.html":
        marker = "<!-- owner-graph-link -->"
        if source.count(marker) != 1 or source.count("<!-- index-graphe -->") != 1:
            raise ValueError("Check graph build markers")
        source = source.replace(marker, '<a id="advanced" href="graphe-atelier.html">Atelier avancé · revue privée</a>' if owner_graph else '')
    if filename == "lecteur.html":
        marker = "const OWNER_GRAPH = false; /* explicit owner review build only */"
        if source.count(marker) != 1:
            raise ValueError("Check explicit reader graph gate")
        if owner_graph:
            source = source.replace(marker,"const OWNER_GRAPH = true; /* explicit owner review build only */")
        else:
            for script in ("graphe.citations.js", "sections.helpers.js", "assets/vendor/cytoscape.min.js"):
                source = re.sub(r'<script src="'+re.escape(script)+r'"[^>]*></script>\s*', "", source)
            # Do not advertise physical private filenames even in dormant
            # code of the exported public reader. The executable gate controls
            # all access; the removed files are an independent byte boundary.
            for path in OWNER_GRAPH_FILES:
                source = source.replace(path, "private-data-absent")
    return source

def contains_retired(source):
    return any(re.search(r"(?<![\w-])" + re.escape(name) + r"(?![\w-])", source) for name in FORBIDDEN)

def offline_reader(target, paths, owner_graph):
    """Provide local GETs on file:// without a server or private-data fallback."""
    chapters = {name for name in paths if name.startswith('assets/MD/') and name.endswith('.md')}
    shared = {GRAPH, ANCHORS} if owner_graph else set()
    datasets = [("reader", chapters | ({n for n in OWNER_GRAPH_FILES if n.endswith(".json")} - shared if owner_graph else set()))]
    if owner_graph:
        datasets.append(("graph", shared))
    for kind, data in datasets:
        path = f"offline-{kind}.js"
        text = {n:(target/n).read_text() for n in sorted(data)}
        (target/path).write_text("Object.assign(window.vitrineData, " + json.dumps(text,ensure_ascii=False) + ");")
        paths.add(path)
    if owner_graph:
        stories=(target / "story-presets.mjs").read_text()
        if not stories.startswith('export const STORY_PRESETS ='):
            raise ValueError("Check offline story module")
        (target/"offline-stories.js").write_text(stories.replace("export const STORY_PRESETS =", "window.vitrineStories =",1))
        paths.add("offline-stories.js")
        helper=target/"graphe.story-helpers.js"
        helper.write_text(helper.read_text().replace("const mod = await import(importPath);",
            "if (window.vitrineStories) return window.vitrineStories; const mod = await import(importPath);"))
    for name in (["graphe-atelier.html","lecteur.html"] if owner_graph else ["lecteur.html"]):
        page = target/name
        text = page.read_text().replace(' crossorigin="anonymous"','')
        init = """<script>
window.vitrineData = Object.create(null);
if (location.protocol === 'file:') {
  const request = window.fetch.bind(window);
  const root = new URL('.', location.href).href;
  window.fetch = (input, options) => {
    if (typeof input === 'string' && (!options?.method || options.method === 'GET')) {
      const url = new URL(input, location.href);
      url.hash = url.search = '';
      if (url.href.startsWith(root)) {
        const name = decodeURIComponent(url.href.slice(root.length));
        if (Object.hasOwn(window.vitrineData, name)) {
          return Promise.resolve(new Response(window.vitrineData[name], {
            headers:{'Content-Type': name.endsWith('.json') ? 'application/json' : 'text/markdown; charset=utf-8'}
          }));
        }
      }
    }
    return request(input, options);
  };
}
</script>
"""
        if owner_graph:
            init += '<script src="offline-graph.js"></script>'
        init += '<script src="offline-'+('reader' if name == 'lecteur.html' else 'stories')+'.js"></script>'
        page.write_text(text.replace('<script src=',init+'<script src=',1))

def build(target, base, compress, offline, private_preview=False, preview_url=None, owner_graph=False):
    if target.exists():
        raise SystemExit("Choose a new output directory. Nothing overwritten.")
    if not re.fullmatch(r"https://[a-zA-Z0-9._/-]+", base):
        raise SystemExit("Use an HTTPS site URL without query or fragment.")
    if compress and not shutil.which("magick"):
        raise SystemExit("Install ImageMagick or omit --small-icons.")
    # A separate review-host URL always denotes a private build, even
    # when the canonical public base remains unchanged.
    if preview_url and not urlsplit(preview_url).hostname:
        raise SystemExit("Use a complete preview URL.")
    private_preview = private_site(base, private_preview or bool(preview_url))
    if owner_graph and not private_preview:
        raise SystemExit('Owner graph requires an explicit private review build; no public export.')
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=f".{target.name}-", dir=target.parent) as temp:
        staged = Path(temp) / "release"
        assemble(staged, base, compress, offline, private_preview, owner_graph)
        if target.exists():
            raise SystemExit("Choose a new output directory. Nothing overwritten.")
        staged.rename(target)
    print(f"Completed package: {target}")


def assemble(target, base, compress, offline, private_preview, owner_graph=False):
    paths = set(FILES)
    paths.update(preview_paths())
    pages = {f"{p}{suffix}.html" for p in PAGES for suffix in ("", "-fr")}
    pages.update(f"{p}.html" for p in ONE)
    paths.update(pages)
    paths.update(f"assets/MD/{c}{suffix}.md" for c in CHAPTERS for suffix in ("_FR_depot","_EN"))
    if owner_graph:
        pages.add("graphe-atelier.html")
        paths.add("graphe-atelier.html")
        paths.update(OWNER_GRAPH_FILES)
        paths.update(p.name for p in ROOT.glob("graphe.*.js"))
    vendor = ROOT / "assets/vendor"
    for line in (vendor / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        if sha(vendor / name) != digest:
            raise ValueError(f"Bad vendor file: {name}")
        paths.add((vendor / name).relative_to(ROOT).as_posix())
    paths.add("assets/vendor/SHA256SUMS")
    docs = {}
    for filename in sorted(pages):
        source = rendered_source(filename, owner_graph)
        if contains_retired(source):
            raise ValueError(f"Stale link in {filename}")
        doc = Assets()
        doc.feed(source)
        docs[filename] = doc
        for path, _ in doc.links:
            if path.startswith(("assets/icons/", "assets/img/", "assets/pdf/")):
                paths.add(path)
    paths.add(PDF)
    # The reader loads its illustration links from Markdown, outside Assets.
    for chapter in CHAPTERS:
        md = (ROOT / f"assets/MD/{chapter}_EN.md").read_text()
        paths.update("assets/" + m for m in re.findall(r"\(\.\./(img/these-en/p[0-9]{3}\.png)\)", md))
    if sum(name.startswith("assets/img/these-en/") for name in paths) != 20:
        raise ValueError("Check the 14 English figures and six timelines")
    # French facsimiles are from the immutable French PDF, not the translations.
    old_reader = {f"assets/MD/{c}.md" for c in CHAPTERS}
    old_reader.update(f"assets/MD/{name}.md" for name in ("05_glossaire_annexes", "06_resume", "07_bibliographie"))
    if paths & old_reader:
        raise ValueError("Old French working corpus is excluded from publication")
    for chapter in CHAPTERS:
        md = (ROOT / f"assets/MD/{chapter}_FR_depot.md").read_text()
        paths.update("assets/" + m for m in re.findall(r"\(\.\./(img/these-fr/p[0-9]{3}\.png)\)", md))
    if sum(name.startswith("assets/img/these-fr/") for name in paths) != 35:
        raise ValueError("Check 20 French illustrations, 11 tables and four encadrés")
    for name in ("Moon.jpg", "Sun.jpg", "bitcoinwiki.jpg", "cvedata.jpg"):
        paths.add(f"assets/icons/{name}")
    for filename, doc in docs.items():
        for path, fragment in doc.links:
            dest = path or filename
            if dest not in paths:
                raise ValueError(f"Unresolved link: {filename} -> {dest}")
            if dest in docs and fragment and fragment not in docs[dest].ids:
                raise ValueError(f"Unknown anchor: {filename} -> {dest}#{fragment}")
    for name in paths:
        if name.lower().endswith(".pdf") and name not in PUBLIC_PDFS:
            raise ValueError(f"Unreviewed PDF: {name}")
        f = ROOT / name
        if not f.is_file() or f.resolve()!=f or f.name.startswith(".") or f.name in FORBIDDEN:
            raise ValueError(f"Invalid file: {name}")
    if sha(ROOT/PDF) != '563f2c58aec4980983279ab7d37ab2f427c5d3e4abc0d156466a9365a0e46652':
        raise ValueError("Check official thesis PDF")
    sitemap = ElementTree.parse(ROOT / "sitemap.xml")
    urls = {e.text.removeprefix(BASE+"/") for e in sitemap.findall("{*}url/{*}loc")}
    expected = (pages - ({"404.html","404-fr.html","graphe-atelier.html"} | WIP_PAGES)) | set(TEXT_FILES)
    if urls != expected:
        raise ValueError(f"Review sitemap: {urls ^ expected}")
    # Public document hashes must agree with the files actually linked.
    for name in ("curriculum", "cv", "these", "soutenance"):
        for suffix in ("", "-fr"):
            page = (ROOT / f"{name}{suffix}.html").read_text()
            for chunk in page.split('href="assets/pdf/')[1:]:
                path = "assets/pdf/" + unquote(chunk.split('"')[0].split('#')[0])
                found = re.search(r'\b[a-f0-9]{64}\b',chunk)
                if not found or found[0] != sha(ROOT/path):
                    raise ValueError(f"Check PDF digest: {name}{suffix}, {path}")
    target.mkdir(parents=True)
    (target / ".nojekyll").touch()
    for path in sorted(paths):
        source, dest = ROOT / path, target / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        if path in pages or path=="sitemap.xml":
            text = rendered_source(path, owner_graph) if path in pages else source.read_text()
            if path == "graphe.html":
                text = text.replace("<!-- index-graphe -->", f'<script src="{INDEX}" defer></script>')
            dest.write_text(text.replace(BASE, BASE if private_preview else base))
        elif compress and path.startswith("assets/icons/") and source.suffix.lower() in {".png",".jpg"}:
            subprocess.run(["magick",str(source),"-thumbnail","192x192>","-strip",str(dest)],check=True)
            if dest.stat().st_size>source.stat().st_size:
                shutil.copyfile(source,dest)
        else:
            shutil.copyfile(source,dest)
    write_index(target, ROOT)
    from observatoire_research_gate import validate_research
    validate_research(target, ROOT)
    paths.add(INDEX)
    from vitrine_legal import apply_legal
    apply_legal(target, pages, paths)
    apply_discovery(target, pages, paths, base, private_preview)
    if offline:
        offline_reader(target, paths, owner_graph)
    from build_carnet import apply_carnet
    apply_carnet(target, pages, paths, base, private_preview)
    # Notebook HTML is generated after the common legal/discovery pass. Add
    # the same preference controls, without duplicating its existing footer.
    from vitrine_legal import preferences, dialog, CSS, JS
    for name in sorted(p for p in pages if p.startswith("carnet") and p.endswith(".html")):
        f = target / name
        raw = f.read_text()
        fr = name.endswith("-fr.html")
        if '</footer>' not in raw or '</head>' not in raw or '</body>' not in raw:
            raise ValueError(f"Review notebook consent integration: {name}")
        raw = raw.replace('</footer>', '<div class="vitrine-legal-credit">'+preferences(fr)+'</div></footer>', 1)
        raw = raw.replace('</head>', CSS+'</head>', 1).replace('</body>', dialog(fr,False)+JS+'</body>', 1)
        f.write_text(raw)
    (target / "SHA256SUMS").write_text("".join(
        f"{sha(target / name)}  {name}\n" for name in sorted(paths | {".nojekyll"})))
    total = sum((target / name).stat().st_size for name in paths)
    print(f"{len(pages)} pages, {len(paths)+2} files, {total:,} bytes in {target}")

if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    cli.add_argument("--base-url",default=BASE)
    cli.add_argument("--small-icons",action="store_true",help="Resize UI icons in the output only (ImageMagick)")
    cli.add_argument("--offline",action="store_true",help="Include the file:// preview data adapter")
    cli.add_argument("--private-preview", action="store_true",
                     help="Exclude machine indexes and set noindex + robots disallow for private review")
    cli.add_argument("--preview-url", help="Actual review hosting URL; automatically enables private preview")
    cli.add_argument("--owner-graph",action="store_true",help="Include raw research graph and advanced workshop for an authenticated owner-only review. Local package only; no auth provided by this flag.")
    args=cli.parse_args()
    build(args.output.resolve(),args.base_url.rstrip("/"),args.small_icons,args.offline,args.private_preview,args.preview_url,args.owner_graph)
