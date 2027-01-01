"""Generate discovery metadata for the exact static release, not its repository."""
from html import escape, unescape
from pathlib import Path
import json
import re
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

ORIGIN = "https://elma-landro.github.io/Website-Mael-Rolland.eth_V.1"
NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
XHTML = "http://www.w3.org/1999/xhtml"

# Each pair represents an actual, separate language-specific HTML page.
PAIRS = [
    ("index.html", "index-fr.html"), ("curriculum.html", "curriculum-fr.html"),
    ("cv.html", "cv-fr.html"), ("these.html", "these-fr.html"),
    ("talks.html", "talks-fr.html"), ("collaborate.html", "collaborate-fr.html"),
    ("workshop.html", "atelier.html"), ("contact.html", "contact-fr.html"),
    ("crisis.html", "crisis-fr.html"), ("observatoire.html", "observatoire-fr.html"),
    ("rare-pepe.html", "rare-pepe-fr.html"), ("soutenance.html", "soutenance-fr.html"),
    ("soutenance-edition.html", "soutenance-edition-fr.html"),
    ("sitemap.html", "plan-du-site.html"), ("legal.html", "legal-fr.html"),
]

# Only published thesis materials; do not enumerate administrative credentials,
# original qualification dossiers, development files, or unpublished research.
TEXT_FILES = [
    "assets/MD/lecture.md",
    "assets/pdf/ROLLAND_Mael_These_Complete.pdf",
    "assets/pdf/ROLLAND_Mael_Beyond_the_Codes_EN.pdf",
    *[f"assets/MD/{chapter}{lang}.md"
      for chapter in ("00_introduction", "01_chapitre_I", "02_chapitre_II",
                      "03_chapitre_III", "04_conclusion")
      for lang in ("", "_EN")],
    "assets/MD/05_glossaire_annexes.md", "assets/MD/05_glossary_EN.md",
    "assets/MD/06_resume.md", "assets/MD/07_bibliographie.md",
]

# Defaults supplement pages with no description; existing copy is retained.
DESCRIPTIONS = {
    "atelier.html": "Atelier d’initiation aux cryptomonnaies et aux usages monétaires.",
    "workshop.html": "Workshop introducing cryptocurrencies and monetary uses.",
    "collaborate-fr.html": "Collaborations scientifiques et recherches appliquées de Maël Rolland.",
    "collaborate.html": "Maël Rolland’s research collaborations and applied research.",
    "contact-fr.html": "Coordonnées professionnelles et liens de Maël Rolland.",
    "contact.html": "Maël Rolland’s professional contact information and links.",
    "curriculum-fr.html": "Parcours académique de Maël Rolland : CV, enseignement et recherches.",
    "curriculum.html": "Academic profile, CVs, teaching and research of Maël Rolland.",
    "graphe.html": "Graphe de recherche GRC-20 lié à la thèse Au-delà des codes. Les données de recherche sont à confronter à la thèse.",
    "lecteur.html": "Lecteur bilingue de la thèse Au-delà des codes, en français et anglais. Le français déposé fait foi pour les citations.",
    "soutenance-edition-fr.html": "Édition spéciale de la thèse de Maël Rolland.",
    "soutenance-edition.html": "Special edition of Maël Rolland’s doctoral dissertation.",
    "soutenance-fr.html": "Soutenance du doctorat de Maël Rolland, EHESS, 13 décembre 2024.",
    "soutenance.html": "Maël Rolland’s doctoral defense, EHESS, 13 December 2024.",
    "talks-fr.html": "Publications, communications scientifiques, conférences et interventions de Maël Rolland.",
    "talks.html": "Maël Rolland’s publications, academic talks, conferences and media appearances.",
    "these-fr.html": "Thèse de Maël Rolland : Au-delà des codes, gouvernance des cryptomonnaies Bitcoin et Ethereum dévoilée par leurs crises.",
    "these.html": "Maël Rolland’s dissertation on the governance of Bitcoin and Ethereum through their crises.",
    "legal-fr.html": "Informations légales et politique de confidentialité.",
    "legal.html": "Legal information and privacy policy.",
}

def private_site(base, requested):
    host = urlsplit(base).hostname or ""
    # Fail closed for the current review host, even if a flag is forgotten.
    return requested or host == "chatgpt.site" or host.endswith(".chatgpt.site")


def public_pages(pages):
    return set(pages) - {"404.html", "404-fr.html"}


def alternate_pages(page, pages):
    for en, fr in PAIRS:
        if page in (en, fr) and {en, fr} <= set(pages):
            variants = [("en", en), ("fr", fr)]
            if page in ("index.html", "index-fr.html"):
                variants.append(("x-default", en))
            return variants
    return []


def sitemap_text(base, pages, extra=()):
    ET.register_namespace("", NS)
    ET.register_namespace("xhtml", XHTML)
    root = ET.Element(f"{{{NS}}}urlset")
    for page in sorted(public_pages(pages) | set(extra)):
        url = ET.SubElement(root, f"{{{NS}}}url")
        ET.SubElement(url, f"{{{NS}}}loc").text = base + "/" + page
        for language, target in alternate_pages(page, pages):
            ET.SubElement(url, f"{{{XHTML}}}link", rel="alternate",
                          hreflang=language, href=base + "/" + target)
    ET.indent(root, space="  ")
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root, encoding="unicode") + "\n"


def attrs(tag):
    return dict((key.lower(), unescape(value or bare)) for key, value, bare in
                re.findall(r'([\w:-]+)\s*=\s*(?:"([^"]*)"|([^\s>]+))', tag))


def strip_meta(head, names):
    # Match the naming attribute of HTML metadata rather than treating an
    # arbitrary HTML attribute as a graph field.
    def clean(m):
        named = re.search(r'\b(?:name|property)\s*=\s*(?:"([^"]+)"|\x27([^\x27]+)\x27|([^\s>]+))', m.group(), re.I)
        return "" if named and next(x for x in named.groups() if x).lower() in names else m.group()
    return re.sub(r"<meta\b[^>]*>\s*(?:</meta>)?", clean, head, flags=re.I)


def strip_links(head, private):
    def clean(m):
        at = attrs(m.group())
        relation = at.get("rel", "").lower()
        if relation == "canonical" or (relation == "alternate" and "hreflang" in at):
            return ""
        if private and relation in ("describedby", "sitemap"):
            return ""
        return m.group()
    return re.sub(r"<link\b[^>]*>\s*(?:</meta>)?", clean, head, flags=re.I)


def update_head(html, page, pages, base, private):
    parts = re.split(r"</head>", html, maxsplit=1, flags=re.I)
    if len(parts) != 2:
        raise ValueError(f"No HTML head: {page}")
    head, body = parts
    head = strip_links(head, private)
    head = strip_meta(head, {"robots", "googlebot", "bingbot"})
    # Use the existing explicit public metadata when present; don't claim
    # private preview URLs as canonical or advertise them in share metadata.
    if private or page.startswith("404"):
        head = strip_meta(head, {"og:url", "og:image", "twitter:url", "twitter:image"})
        head = re.sub(r"<script\b[^>]*type=[\x22\x27]application/ld\+json[\x22\x27][^>]*>.*?</script>",
                      "", head, flags=re.I | re.S)
        head += '\n  <meta name="robots" content="noindex, nofollow, noarchive, nosnippet">\n'
    else:
        head += '\n  <meta name="robots" content="index, follow">\n'
        url = escape(base + "/" + page, quote=True)
        head += f'  <link rel="canonical" href="{url}">\n'
        for language, target in alternate_pages(page, pages):
            head += f'  <link rel="alternate" hreflang="{language}" href="{escape(base + "/" + target, quote=True)}">\n'
        # Standard link relation for llms.txt discovery. Existing links on
        # home pages are kept; add it elsewhere on actual public pages.
        if not re.search(r'<link\b[^>]*rel="describedby"', head, re.I):
            head += '  <link rel="describedby" href="llms.txt" type="text/plain">\n'
        if page in DESCRIPTIONS and not re.search(r"<meta\b[^>]*\bname\s*=\s*(?:\x22description\x22|\x27description\x27|description(?=\s|>))", head, re.I):
            head += f'  <meta name=description content="{escape(DESCRIPTIONS[page], quote=True)}">\n'
        head = strip_meta(head, {"og:url", "twitter:url"})
        head += f'  <meta property="og:url" content="{url}">\n  <meta name="twitter:url" content="{url}">\n'
    if private:
        # Keep HTML links useful, but do not expose public discovery indexes
        # through private previews. Authentication is still the actual barrier.
        body = re.sub(r'<a\b[^>]*href="(?:llms\.txt|sitemap\.xml)"[^>]*>.*?</a>', "", body, flags=re.I | re.S)
    return head + "</head>" + body


def apply_discovery(target, pages, paths, base, private):
    """Update release HTML and indexes after all public/conditional pages exist."""
    extra = {path for path in TEXT_FILES if (target / path).is_file()}
    if extra != set(TEXT_FILES):
        raise ValueError("Missing thesis source from discovery manifest")
    if private:
        for path in sorted(target.rglob("*.html")):
            page = path.relative_to(target).as_posix()
            path.write_text(update_head(path.read_text(), page, pages, ORIGIN, True))
        (target / "robots.txt").write_text("User-agent: *\nDisallow: /\n")
        for filename in ("llms.txt", "sitemap.xml"):
            (target / filename).unlink(missing_ok=True)
            paths.discard(filename)
        paths.add("robots.txt")
        return

    for page in sorted(pages):
        path = target / page
        path.write_text(update_head(path.read_text(), page, pages, base, False))

    # French and English home pages share the same Person identity; avoid
    # private/candidate aliases and preserve the existing public profile data.
    home = target / "index.html"
    pattern = r'(<script\b[^>]*type="application/ld\+json"[^>]*>)(.*?)(</script>)'
    match = re.search(pattern, home.read_text(), re.S)
    if match:
        person = json.loads(match.group(2))
        person["@id"] = base + "/#mael-rolland"
        person.update(url=base + "/index.html")
        home.write_text(home.read_text().replace(match.group(2), "\n" + json.dumps(person, ensure_ascii=False, indent=2) + "\n"))
        fr = target / "index-fr.html"
        person.update(jobTitle="Chercheur en économie politique des cryptomonnaies",
                      description="Chercheur associé au CEMS (EHESS) étudiant les monnaies numériques, les infrastructures, les institutions et la gouvernance polycentrique.")
        snippet = '<script type="application/ld+json">\n' + json.dumps(person, ensure_ascii=False, indent=2) + '\n</script>\n'
        def prior_person(match):
            data = json.loads(match.group(2))
            return "" if isinstance(data, dict) and data.get("@type") == "Person" else match.group(0)
        french = re.sub(pattern, prior_person, fr.read_text(), flags=re.S)
        fr.write_text(french.replace("</head>", snippet + "</head>", 1))

    (target / "sitemap.xml").write_text(sitemap_text(base, pages, extra))
    (target / "robots.txt").write_text(
        "# Applies only when served at the origin's /robots.txt.\nUser-agent: *\nDisallow:\n\n"
        "Sitemap: " + base + "/sitemap.xml\n")
    llms = target / "llms.txt"
    if {"legal.html", "legal-fr.html"} <= set(pages):
        legal_lines = ("- [Mentions légales FR](legal-fr.html): informations légales et confidentialité.",
                       "- [Legal information EN](legal.html): legal information and privacy.")
        original = llms.read_text()
        missing = [line for line in legal_lines if line not in original.splitlines()]
        if missing:
            llms.write_text(original.rstrip() + "\n\n" + "\n".join(missing) + "\n")
    paths.update({"sitemap.xml", "robots.txt", "llms.txt"})
