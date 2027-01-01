#!/usr/bin/env python3
"""Render page previews from the three already-public, redacted CV PDFs."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets/img/cv-preview"
SOURCES = {"synthese": ("CV_Mael_Rolland_Synthese.pdf", 2),
           "cnu05": ("CV_Mael_Rolland_CNU05.pdf", 8),
           "cnu19": ("CV_Mael_Rolland_CNU19.pdf", 8)}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def preview_paths():
    """Lightweight check for stale or missing previews in the release build."""
    manifest = json.loads((OUT / "manifest.json").read_text())
    if set(manifest) != set(SOURCES):
        raise ValueError("Unexpected CV preview editions")
    paths = [OUT / "manifest.json"]
    for edition, (filename, count) in SOURCES.items():
        expected = [f"{edition}-{page}.webp" for page in range(1, count + 1)]
        record = manifest[edition]
        if (record["pdf_filename"] != filename or record["sha256"] != digest(ROOT / "assets/pdf" / filename)
                or set(record["images"]) != set(expected)):
            raise ValueError(f"Stale CV preview: {edition}; regenerate with scripts/build_cv_previews.py")
        for name in expected:
            path = OUT / name
            if digest(path) != record["images"][name]:
                raise ValueError(f"Changed CV preview: {name}")
            paths.append(path)
    return [p.relative_to(ROOT).as_posix() for p in paths]


def render():
    # Build runtime uses only the standard library. Regeneration needs these two packages.
    import fitz
    from PIL import Image
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for edition, (filename, count) in SOURCES.items():
        source = ROOT / "assets/pdf" / filename
        with fitz.open(source) as document:
            if len(document) != count:
                raise ValueError(f"{filename}: expected {count} pages; update the reader and manifest")
            record = {"pdf_filename": filename, "sha256": digest(source), "images": {}}
            for number, page in enumerate(document, start=1):
                pix = page.get_pixmap(dpi=150, alpha=False)
                image = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
                name = f"{edition}-{number}.webp"
                image.save(OUT / name, format="WEBP", quality=90, method=6)
                record["images"][name] = digest(OUT / name)
            manifest[edition] = record
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"{len(preview_paths())-1} CV preview pages generated")


if __name__ == "__main__":
    render()
