"""Browser acceptance of the built package; media requests are intercepted.

Usage: python tests/test_vitrine_media_browser.py /path/to/built-package
Requires Playwright and an existing Chromium installation. No external
network requests, email submissions, or media downloads.
"""
import argparse
import mimetypes
from pathlib import Path
from urllib.parse import urlsplit, unquote
from playwright.sync_api import sync_playwright, expect

PREFIX = "/ipfs/release/"
BASE = "https://vitrine.test" + PREFIX
HOSTS = ("www.youtube-nocookie.com", "tube.futuretic.fr", "arweave.net")
GATE = "[data-vitrine-consent]"
MOUNTED = ".vitrine-media-mounted > *"
DIALOG = "#vitrine-media-dialog"


def browser_page(context, root, requests, errors):
    page = context.new_page()
    page.on("pageerror", lambda exc: errors.append(str(exc)))

    def route_request(route):
        uri = urlsplit(route.request.url)
        if uri.netloc != "vitrine.test":
            # Never connect to the external provider during an automated test.
            requests.append(route.request.url)
            route.fulfill(status=200, content_type="text/html", body="<p>Stub provider</p>")
            return
        if not uri.path.startswith(PREFIX):
            route.abort()
            return
        path = (root / unquote(uri.path.removeprefix(PREFIX))).resolve()
        if root not in path.parents or not path.is_file():
            route.abort()
            return
        route.fulfill(path=path, content_type=mimetypes.guess_type(path)[0] or "application/octet-stream")

    page.route("**/*", route_request)
    return page


def no_external(page, requests):
    page.wait_for_timeout(160)
    assert not requests, requests


def check_inert(page):
    assert page.locator(MOUNTED).count() == 0
    assert page.locator(f"{GATE} iframe, {GATE} video").count() == 0


def theme_values(page):
    return page.locator("body").evaluate(
        "el => [getComputedStyle(el).backgroundColor, getComputedStyle(el).backgroundImage]"
    )


def no_overflow(page):
    assert page.evaluate(
        "document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1"
    ), page.url


def click_global(page, name):
    page.locator(f"[data-media-global-{name}]").click()
    expect(page.locator(DIALOG)).not_to_be_visible()


def check_equal_actions(page):
    allow = page.locator("[data-media-global-allow]")
    decline = page.locator("[data-media-global-decline]")
    style = """el => {
        const c = getComputedStyle(el); const r = el.getBoundingClientRect();
        return [c.backgroundColor,c.color,c.borderColor,c.fontSize,Math.round(r.width),Math.round(r.height)]
    }"""
    assert allow.evaluate(style) == decline.evaluate(style)
    assert allow.bounding_box()["height"] >= 44


def test_individual(context, root, requests, errors):
    page = browser_page(context, root, requests, errors)
    page.goto(BASE + "index-fr.html")
    expect(page.locator(DIALOG)).to_be_visible()
    expect(page.locator(DIALOG + " h2")).to_have_text("Vidéos externes")
    check_equal_actions(page)
    no_overflow(page)
    no_external(page, requests)
    click_global(page, "decline")
    no_external(page, requests)
    theme_light = theme_values(page)
    for filename, provider in (("talks-fr.html", "youtube-nocookie.com"),
                               ("talks.html", "tube.futuretic.fr"),
                               ("these-fr.html", "youtube-nocookie.com"),
                               ("soutenance-edition-fr.html", "arweave.net")):
        requests.clear()
        page.goto(BASE + filename)
        expect(page.locator(DIALOG)).not_to_be_visible()
        check_inert(page)
        no_external(page, requests)
        chosen = next((candidate for candidate in page.locator(GATE).all()
                       if provider in candidate.inner_html()), None)
        assert chosen is not None, filename
        title = chosen.locator("summary")
        title.click()
        no_external(page, requests)
        chosen.locator("[data-media-decline]").click()
        assert not chosen.evaluate("(box)=>box.open")
        title.click()
        chosen.locator("[data-media-load]").click()
        page.wait_for_timeout(250)
        if provider != "arweave.net":
            assert any(provider in item for item in requests), (filename, requests)
        assert page.locator(MOUNTED).count() == 1
        assert chosen.locator("[data-media-stop]").is_visible()
        chosen.evaluate("(box)=>{box.open=false;box.open=true;}")
        page.wait_for_timeout(100)
        check_inert(page)
        assert chosen.locator("[data-media-load]").is_visible()
        chosen.locator("[data-media-load]").click()
        chosen.locator("[data-media-stop]").click()
        check_inert(page)
        chosen.locator("[data-media-load]").click()
        title.click()
        check_inert(page)
        print(filename, "PASS refusal + individual permission + close/reopen + withdraw")
    requests.clear()
    # The legal pages must use the exact same body colours as the main entry,
    # including a persisted user-controlled dark mode rather than OS-only CSS.
    page.goto(BASE + "legal-fr.html")
    assert theme_values(page) == theme_light
    no_overflow(page)
    assert page.locator("a[href^=mailto]").first.is_visible()
    assert page.locator("[data-media-manage]").is_visible()
    page.locator(".legal-theme-toggle").click()
    theme_dark = theme_values(page)
    assert theme_dark[0] == "rgb(0, 0, 0)"
    page.goto(BASE + "legal.html")
    assert theme_values(page) == theme_dark
    no_overflow(page)
    page.goto(BASE + "index.html")
    assert theme_values(page) == theme_dark
    page.goto(BASE + "legal.html")
    page.locator(".legal-theme-toggle").click()
    assert theme_values(page) == theme_light
    for filename in ("contact-fr.html", "contact.html"):
        page.goto(BASE + filename)
        assert page.locator("a[href^=mailto]").first.is_visible()
        assert page.locator("form").count() == 0
    no_external(page, requests)
    assert not errors, errors
    page.close()


def test_global(context, root, requests, errors):
    page = browser_page(context, root, requests, errors)
    page.goto(BASE + "talks.html")
    expect(page.locator(DIALOG)).to_be_visible()
    expect(page.locator(DIALOG + " h2")).to_have_text("External videos")
    check_equal_actions(page)
    check_inert(page)
    no_external(page, requests)
    # A dismissal is never a grant and is remembered to avoid recurring nags.
    page.keyboard.press("Escape")
    expect(page.locator(DIALOG)).not_to_be_visible()
    check_inert(page)
    no_external(page, requests)
    page.goto(BASE + "index.html")
    expect(page.locator(DIALOG)).not_to_be_visible()
    page.locator("[data-media-manage]").click()
    expect(page.locator(DIALOG)).to_be_visible()
    click_global(page, "allow")
    no_external(page, requests)
    # No videos on the home page: the stored choice takes effect when the
    # visitor reaches an actual video page, in either language.
    page.goto(BASE + "talks-fr.html")
    expect(page.locator(DIALOG)).not_to_be_visible()
    assert page.locator(GATE).count() == 24
    assert page.locator(GATE + "[open]").count() == 24
    assert page.locator(MOUNTED).count() == 24
    page.wait_for_timeout(400)
    assert requests and all(urlsplit(url).hostname in HOSTS for url in requests)
    assert page.locator(f'{MOUNTED}[autoplay]').count() == 0
    chosen = page.locator(GATE).first
    chosen.locator("[data-media-stop]").click()
    assert page.locator(MOUNTED).count() == 23
    chosen.locator("[data-media-load]").click()
    assert page.locator(MOUNTED).count() == 24
    # Consent in one tab and revocation in another must not strand a player.
    second = browser_page(context, root, requests, errors)
    second.goto(BASE + "legal.html")
    assert second.locator("[data-media-withdraw]").is_visible()
    second.locator("[data-media-withdraw]").click()
    expect(page.locator(MOUNTED)).to_have_count(0)
    check_inert(page)
    requests.clear()
    page.goto(BASE + "talks.html")
    expect(page.locator(DIALOG)).not_to_be_visible()
    check_inert(page)
    no_external(page, requests)
    page.locator("[data-media-manage]").click()
    click_global(page, "allow")
    assert page.locator(MOUNTED).count() == 24
    page.locator("[data-media-withdraw]").click()
    check_inert(page)
    page.goto(BASE + "these-fr.html")
    check_inert(page)
    expect(page.locator(DIALOG)).not_to_be_visible()
    requests.clear()
    no_external(page, requests)
    assert not errors, errors
    second.close()
    page.close()


def test_expiry(context, root, requests, errors):
    page = browser_page(context, root, requests, errors)
    page.goto(BASE + "index.html")
    click_global(page, "allow")
    # Stale permissions must never trigger automatic provider loads.
    page.evaluate("""() => {
        const key = Object.keys(localStorage).find(k=>k.startsWith('mael-rolland:vitrine-media:'));
        localStorage.setItem(key, JSON.stringify({mode:'allow',until:Date.now()-1}));
    }""")
    page.goto(BASE + "talks.html")
    expect(page.locator(DIALOG)).to_be_visible()
    check_inert(page)
    no_external(page, requests)
    page.locator("[data-media-dialog-close]").click()
    expect(page.locator(DIALOG)).not_to_be_visible()
    page.goto(BASE + "these.html")
    expect(page.locator(DIALOG)).not_to_be_visible()
    check_inert(page)
    no_external(page, requests)
    assert not errors, errors
    page.close()


def run(root, executable):
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=executable, args=["--no-sandbox"])
        for viewport in ({"width":390,"height":844}, {"width":1365,"height":900}):
            for case in (test_individual, test_global, test_expiry):
                context = browser.new_context(viewport=viewport)
                requests, errors = [], []
                case(context, root, requests, errors)
                context.close()
                print(viewport, case.__name__, "PASS")
        browser.close()
        print("PASS: real mobile/desktop browser, no page errors, no network to providers before consent, global and per-player permission, expiry, withdrawal across tabs, matched legal themes")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("package", type=Path)
    cli.add_argument("--chromium", default=None)
    args = cli.parse_args()
    run(args.package.resolve(), args.chromium)
