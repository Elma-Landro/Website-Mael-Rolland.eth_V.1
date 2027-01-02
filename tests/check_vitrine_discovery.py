#!/usr/bin/env python3
"""Offline verification of public and private release discovery plus local HTTP."""
from argparse import ArgumentParser
from functools import partial
from html.parser import HTMLParser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import tempfile
import sys
from unittest.mock import patch
from threading import Thread
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from build_vitrine import build, BASE
from vitrine_discovery import apply_discovery, TEXT_FILES, WIP_PAGES


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.links, self.metas = [], []
        self.media_controls = 0
        self.media_prompts = []
        self.feed(path.read_text())

    def handle_starttag(self, tag, attrib):
        data = dict(attrib)
        if tag in ("a", "link"):
            self.links.append((tag, data))
        if tag == "meta":
            self.metas.append(data)
        if tag == "details" and "data-vitrine-consent" in data:
            self.media_controls += 1
        if tag == "dialog" and data.get("id") == "vitrine-media-dialog":
            self.media_prompts.append(data.get("data-auto-prompt"))

    def meta(self, name):
        return [entry.get("content") for entry in self.metas if entry.get("name") == name]

    def hrefs(self, relation):
        return [data.get("href") for tag, data in self.links if tag == "link" and data.get("rel") == relation]


class QuietServer(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def check_public(root, base):
    assert "Disallow:\n" in (root / "robots.txt").read_text()
    assert f"Sitemap: {base}/sitemap.xml" in (root / "robots.txt").read_text()
    tree = ET.parse(root / "sitemap.xml")
    urls = {e.find("{*}loc").text: e for e in tree.findall("{*}url")}
    for address, entry in urls.items():
        assert address.startswith(base + "/"), address
        path = address.removeprefix(base + "/")
        assert "404" not in path, path
        assert (root / path).is_file(), path
        if path.endswith(".html"):
            page = Page(root / path)
            assert page.hrefs("canonical") == [address], path
            assert page.meta("robots") == ["index, follow"], path
            assert page.hrefs("describedby") == ["llms.txt"], path
        variants = [x.get("href") for x in entry.findall("{*}link")]
        if variants:
            assert address in variants
            for linked in variants:
                assert linked in urls
                assert {x.get("href") for x in urls[linked].findall("{*}link")} == set(variants)
    all_pages = {f.name for f in root.glob("*.html") if not f.name.startswith("404")}
    assert all(base + "/" + page in urls for page in all_pages - WIP_PAGES)
    for name in all_pages & WIP_PAGES:
        assert base + "/" + name not in urls
        page = Page(root / name)
        assert page.meta("robots") == ["noindex, nofollow, noarchive, nosnippet"] and not page.hrefs("canonical")
    llms = (root / "llms.txt").read_text()
    assert llms.startswith("# Maël Rolland")
    internal = [x for x in re.findall(r"\]\(([^)]+)\)", llms)
                if not urlsplit(x).scheme]
    assert all((root / urlsplit(x).path).exists() for x in internal)
    assert len(internal) == len(set(internal))
    assert all(base + "/" + name in urls for name in TEXT_FILES)
    for name in ("index.html", "index-fr.html"):
        page = Page(root / name)
        assert any(link.get("href") == "llms.txt" for _, link in page.links)
        raw = (root / name).read_text()
        person = json.loads(re.search(r'<script[^>]+type="application/ld\+json"[^>]*>(.*?)</script>', raw, re.S).group(1))
        assert person["@id"] == base + "/#mael-rolland"
        assert raw.count('"@type": "Person"') == 1
    reader = Page(root / "lecteur.html")
    assert any(link.get("href") == "assets/MD/lecture.md" for _, link in reader.links)
    return internal, urls


def check_private(root):
    assert (root / "robots.txt").read_text() == "User-agent: *\nDisallow: /\n"
    assert not (root / "llms.txt").exists()
    assert not (root / "sitemap.xml").exists()
    for path in root.rglob("*.html"):
        page = Page(path)
        assert page.meta("robots") == ["noindex, nofollow, noarchive, nosnippet"], path
        assert not page.hrefs("canonical"), path
        assert not page.hrefs("describedby"), path
        for tag, data in page.links:
            assert data.get("href") not in ("llms.txt", "sitemap.xml"), path
    assert "llms.txt" not in (root / "SHA256SUMS").read_text()
    assert "sitemap.xml" not in (root / "SHA256SUMS").read_text()


def local_http(root, internal, urls, canonical):
    # Test nested-path navigation, such as a project website or IPFS gateway.
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / "ipfs"
        path.mkdir()
        (path / "release").symlink_to(root.absolute(), target_is_directory=True)
        with ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietServer, directory=temp)) as server:
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            origin = f"http://127.0.0.1:{server.server_port}/ipfs/release/"
            try:
                for agent in ("OAI-SearchBot", "ChatGPT-User", "GPTBot", "Googlebot"):
                    request = Request(urljoin(origin, "assets/MD/lecture.md"), headers={"User-Agent": agent})
                    with urlopen(request, timeout=5) as response:
                        assert response.status == 200 and b"Ma" in response.read(200)
                links = set(internal) | {url.removeprefix(canonical + "/") for url in urls}
                for target in sorted(links):
                    address = urljoin(origin, target)
                    assert address.startswith(origin), target
                    with urlopen(Request(address, method="HEAD"), timeout=5) as response:
                        assert response.status == 200, address
                for target in ("index.html", "index-fr.html", "llms.txt", "robots.txt", "sitemap.xml"):
                    with urlopen(urljoin(origin, target), timeout=5) as response:
                        assert response.status == 200 and response.read(50)
            finally:
                server.shutdown()
                thread.join()


def check_regressions():
    # Simulate interruption after staging starts, without touching an existing
    # package or relying on a particular OS error.
    with tempfile.TemporaryDirectory() as temp:
        target = Path(temp) / "release"
        def fail(staged, *_):
            staged.mkdir()
            (staged / "partial").touch()
            raise OSError("test failure")
        with patch("build_vitrine.assemble", side_effect=fail):
            try:
                build(target, BASE, False, False)
            except OSError:
                pass
            else:
                raise AssertionError("Expected simulated failure")
        assert not target.exists() and not list(Path(temp).iterdir())
        def succeed(staged, base, compress, offline, private, owner):
            assert private and not owner
            staged.mkdir()
            (staged / "complete").touch()
        with patch("build_vitrine.assemble", side_effect=succeed):
            build(target, BASE, False, False, preview_url="https://review.chatgpt.site")
        assert (target / "complete").exists()

    # Repeat discovery with legal pages present and ensure index/structured
    # data have exactly one copy, even when rerunning within an assembly.
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        for name in TEXT_FILES:
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()
        pages = {"index.html", "index-fr.html", "legal.html", "legal-fr.html"}
        for name in pages:
            html = '<html><head></head><body></body></html>'
            if name == "index.html":
                html = html.replace("</head>", '<script type="application/ld+json">{"@type":"Person"}</script></head>')
            (root / name).write_text(html)
        (root / "llms.txt").write_text("# Maël Rolland\n")
        for _ in range(2):
            apply_discovery(root, pages, set(), BASE, False)
        assert (root / "llms.txt").read_text().count("](legal.html)") == 1
        assert (root / "llms.txt").read_text().count("](legal-fr.html)") == 1
        assert (root / "index-fr.html").read_text().count('"@type": "Person"') == 1


def check_contact_and_retired_material(root):
    retired = ("atelier.html", "workshop.html", "Plaquette_initiation_cryptoV1.pdf",
               "atelier-crypto-initiation.png", "CV_Mael_Rolland.pdf")
    for path in root.rglob("*"):
        assert path.name not in retired, path
        if path.suffix in (".html", ".xml") or path.name == "llms.txt":
            raw = path.read_text()
            assert not any(re.search(r"(?<![\w-])" + re.escape(item) + r"(?![\w-])", raw) for item in retired), path
            assert "formsubmit.co" not in raw.casefold(), path
    for target in ("contact.html", "contact-fr.html"):
        raw = (root / target).read_text()
        assert 'href="mailto:' in raw and "<form" not in raw.casefold(), target


def check_contextual_media_prompt(root):
    prompted = set()
    for path in root.glob("*.html"):
        page = Page(path)
        # Auto-prompt iff real protected external players exist in the page;
        # links alone, a local PDF iframe and the footer settings do not count.
        assert page.media_prompts == ["true" if page.media_controls else "false"], path
        if page.media_controls:
            prompted.add(path.name)
    assert not prompted.intersection({"index.html", "index-fr.html", "legal.html", "legal-fr.html"}), prompted
    assert {"talks.html", "talks-fr.html", "these.html", "these-fr.html"} <= prompted, prompted
    print(f"Contextual media prompt: {', '.join(sorted(prompted))}; other pages do not auto-prompt")


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("public", type=Path)
    cli.add_argument("private", type=Path)
    cli.add_argument("--base-url", default="https://elma-landro.github.io/Website-Mael-Rolland.eth_V.1")
    cli.add_argument("--http", action="store_true", help="Also test nested-path local HTTP")
    args = cli.parse_args()
    check_regressions()
    internal, urls = check_public(args.public, args.base_url.rstrip("/"))
    check_private(args.private)
    check_contact_and_retired_material(args.public)
    check_contact_and_retired_material(args.private)
    check_contextual_media_prompt(args.public)
    check_contextual_media_prompt(args.private)
    if args.http:
        local_http(args.public, internal, urls, args.base_url.rstrip("/"))
    print(f"Discovery OK: {len(urls)} public URLs, {len(internal)} local llms links; private indexes absent")
