"""Check the December 2026 thesis edition. Optional PDF checks require PyMuPDF."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
MD = ROOT / "assets/MD"
PDF = Path("assets/pdf/ROLLAND_Mael_Beyond_the_Codes_EN.pdf")
CHAPTERS = (
    ("00_introduction_EN.md", 59, 1, 1),
    ("01_chapitre_I_EN.md", 159, 7, 0),
    ("02_chapitre_II_EN.md", 101, 2, 0),
    ("03_chapitre_III_EN.md", 161, 10, 10),
    ("04_conclusion_EN.md", 6, 0, 0),
    ("05_glossary_EN.md", 0, 0, 0),
)


def check(valid, error):
    if not valid:
        raise ValueError(error)


def check_markdown():
    index = (MD / "lecture.md").read_text(encoding="utf-8")
    reader = (ROOT / "lecteur.html").read_text(encoding="utf-8")
    mapping = json.loads((ROOT / "section-headings-map.json").read_text(encoding="utf-8"))["files"]
    check(PDF.as_posix() in reader and PDF.name in index, "Missing PDF link")
    start = 1
    figures = set()
    for file, count, pictures, tables in CHAPTERS:
        check(file in reader and file in index, f"Unlisted chapter {file}")
        text = (MD / file).read_text(encoding="utf-8")
        defs = re.findall(r"^\[\^(\d+)\]:[ \t]+\S", text, flags=re.M)
        calls = re.findall(r"\[\^(\d+)\]", text)
        intended = Counter(str(n) for n in range(start, start + count))
        check(Counter(defs) == intended, f"Footnote definitions in {file}")
        check(Counter(calls) == intended + intended, f"Footnote calls in {file}")
        start += count
        paths = re.findall(r"!\[[^\]]+\]\((\.\./img/these-en/p\d{3}\.png)\)", text)
        check(len(paths) == pictures, f"Figure count in {file}")
        for path in paths:
            check((MD / path).is_file() and text.count(f"]({path})") == 2, f"Figure {path}")
            figures.add(path)
        rows = re.findall(r"^\|(?: --- \|)+$", text, flags=re.M)
        check(len(rows) == tables, f"Table count in {file}")
        levels = [len(tag) for tag in re.findall(r"^(#{1,4}) ", text, flags=re.M)]
        if count:
            check(levels == [h["level"] for h in mapping[file]["headings"]], f"Heading map for {file}")
        else:
            check(levels == [1] + [2] * 69, "Glossary")
    check(start == 487 and len(figures) == 20, "Totals for footnotes and illustrations")


def check_downloads():
    digest = hashlib.sha256((ROOT / PDF).read_bytes()).hexdigest()
    for name in ("these.html", "these-fr.html"):
        html = (ROOT / name).read_text(encoding="utf-8")
        check(html.count(f'href="{PDF.as_posix()}"') == 1, f"Download link in {name}")
        check(re.search(r'id="checksum-english"[^>]*>\s*' + digest + r'\s*<', html), f"Digest in {name}")
        if name == "these.html":
            check('href="lecteur.html?lang=en"' in html, "English reader entry point")


def check_pdf():
    import fitz

    with fitz.open(ROOT / PDF) as doc:
        toc = doc.get_toc()
        check(len(doc) == 455 and len(toc) == 200, "PDF length or outline")
        check(all(1 <= row[2] <= len(doc) for row in toc), "Bookmark target")
        counts = Counter()
        for page in doc:
            for link in page.get_links():
                counts[link["kind"]] += 1
                if link["kind"] == fitz.LINK_GOTO:
                    check(0 <= link["page"] < len(doc), f"PDF target on page {page.number + 1}")
        check(counts == {fitz.LINK_GOTO: 1295, fitz.LINK_URI: 768}, "PDF links")
        check("EDITORIAL NOTE" in doc[331].get_text(), "Editorial note on printed page 331")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true", help="Also open the PDF with PyMuPDF")
    options = parser.parse_args()
    check_markdown()
    check_downloads()
    if options.pdf:
        check_pdf()
    print("English edition OK" + (" (including PDF navigation)" if options.pdf else ""))
