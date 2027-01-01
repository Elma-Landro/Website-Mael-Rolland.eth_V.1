"""Browser acceptance of the built package; media requests are intercepted.

Usage: python tests/test_vitrine_media_browser.py /path/to/built-package
Requires Playwright and an existing Chromium installation. No external
network requests, email submissions, or media downloads.
"""
import argparse
import mimetypes
from pathlib import Path
from urllib.parse import urlsplit, unquote
from playwright.sync_api import sync_playwright

def run(root, executable):
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=executable, args=["--no-sandbox"])
        page = browser.new_page(viewport={"width":390,"height":844})
        errors, requests = [], []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        def route_request(route):
            uri = urlsplit(route.request.url)
            if uri.netloc != "vitrine.test":
                requests.append(route.request.url)
                route.fulfill(status=200, content_type="text/html", body="<p>Stub provider</p>")
                return
            path = (root / unquote(uri.path.lstrip("/"))).resolve()
            if root not in path.parents or not path.is_file():
                route.abort()
                return
            route.fulfill(path=path, content_type=mimetypes.guess_type(path)[0] or "application/octet-stream")
        page.route("**/*",route_request)
        for filename, provider in (("talks-fr.html","youtube-nocookie.com"),
                                   ("talks.html","tube.futuretic.fr"),
                                   ("these-fr.html","youtube-nocookie.com"),
                                   ("soutenance-edition-fr.html","arweave.net")):
            requests.clear()
            page.goto("https://vitrine.test/"+filename)
            page.wait_for_timeout(200)
            assert not requests, (filename,requests)
            gate=page.locator("[data-vitrine-consent]").all()
            chosen=None
            for candidate in gate:
                if provider in candidate.inner_html():
                    chosen=candidate
                    break
            assert chosen is not None, filename
            title=chosen.locator("summary")
            title.click()
            page.wait_for_timeout(100)
            assert not requests, filename
            chosen.locator("[data-media-decline]").click()
            assert not chosen.evaluate("(box)=>box.open")
            title.click()
            chosen.locator("[data-media-load]").click()
            page.wait_for_timeout(250)
            if provider!="arweave.net":
                assert any(provider in item for item in requests), (filename,requests)
            assert chosen.locator(".vitrine-media-mounted").evaluate("(el)=>el.children.length")>0
            chosen.evaluate("(box)=>{box.open=false;box.open=true;}")
            page.wait_for_timeout(100)
            assert chosen.locator(".vitrine-media-mounted").evaluate("(el)=>el.children.length")==0
            assert chosen.locator("[data-media-load]").is_visible()
            chosen.locator("[data-media-load]").click()
            chosen.locator("[data-media-stop]").click()
            assert chosen.locator(".vitrine-media-mounted").evaluate("(el)=>el.children.length")==0
            chosen.locator("[data-media-load]").click()
            title.click()
            assert chosen.locator(".vitrine-media-mounted").evaluate("(el)=>el.children.length")==0
            print(filename, "PASS")
        for filename in ("legal-fr.html","legal.html","contact-fr.html","contact.html"):
            page.goto("https://vitrine.test/"+filename)
            if filename.startswith("legal"):
                assert page.locator("a[href^=mailto]").first.is_visible()
            else:
                assert page.locator("a[href^=mailto]").first.is_visible()
                assert page.locator("form").count() == 0
        assert not errors, errors
        browser.close()
        print("PASS: no page errors, no network to providers before consent, withdrawal and immediate reopen")

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("package",type=Path)
    cli.add_argument("--chromium",default=None)
    args=cli.parse_args()
    run(args.package.resolve(),args.chromium)
