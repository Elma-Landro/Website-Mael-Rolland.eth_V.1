"""Tests for context-based media protection, independent of site deployment."""
import unittest
from html.parser import HTMLParser
from vitrine_legal import decorate, legal_page, footer

class MediaParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.inert = 0
        self.external = []
        self.live_sources = []
        self.gates = 0

    def handle_starttag(self, tag, attrs):
        at = dict(attrs)
        if tag == 'template':
            self.inert += 1
        if tag == 'details' and 'data-vitrine-consent' in at:
            self.gates += 1
        if at.get('src', '').startswith('https://'):
            self.external.append(at['src'])
            if self.inert == 0:
                self.live_sources.append(at['src'])

    def handle_endtag(self, tag):
        if tag == 'template':
            self.inert -= 1

class LegalTest(unittest.TestCase):
    def test_global_dialog_and_theme(self):
        for fr in (True, False):
            source = '<html><head></head><body><footer></footer></body></html>'
            regular = decorate(source, fr)
            media = decorate(source.replace("</body>", '<details><summary>Video</summary><template><iframe src="https://www.youtube-nocookie.com/embed/example"></iframe></template></details></body>'), fr)
            for attr in ('data-media-global-allow', 'data-media-global-decline',
                         'data-media-dialog-close', 'data-media-manage', 'data-media-withdraw'):
                self.assertIn(attr, regular)
                self.assertIn(attr, media)
            self.assertIn('data-auto-prompt="true"', media)
            self.assertIn('data-auto-prompt="false"', regular)
            p = legal_page(fr)
            self.assertIn('href="style.css"', p)
            self.assertIn("localStorage.getItem('theme')", p)
            self.assertIn('180 jours' if fr else '180 days', p)

    def test_remote_resource_hints(self):
        source = ('<html><head><link rel="dns-prefetch" href="//github.com">'
                  '<link rel="preconnect" href="https://example.org">'
                  '<link rel="canonical" href="https://example.org/page">'
                  '<link rel="preload" href="style.css"></head><body></body></html>')
        decorated = decorate(source, False)
        self.assertNotIn('rel="dns-prefetch"', decorated)
        self.assertNotIn('rel="preconnect"', decorated)
        self.assertIn('rel="canonical"', decorated)
        self.assertIn('rel="preload"', decorated)
        with self.assertRaises(ValueError):
            decorate('<link rel="stylesheet" href="//unreviewed.invalid/style.css">', False)
        with self.assertRaises(ValueError):
            decorate('<img srcset="//unreviewed.invalid/image.jpg 2x">', False)

    def test_autoplay_is_refused(self):
        for markup in ('<details><summary>Video</summary><template><iframe src="https://www.youtube-nocookie.com/test?autoplay=1"></iframe></template></details>',
                       '<video autoplay><source src="https://arweave.net/test"></video>'):
            with self.assertRaises(ValueError):
                decorate('<html><head></head><body>'+markup+'</body></html>', False)

    def test_external_media(self):
        for url in ('https://www.youtube-nocookie.com/embed/example',
                    'https://tube.futuretic.fr/videos/embed/example'):
            source = f'<html lang="fr"><head></head><body><details><summary>Video</summary><template><iframe src="{url}"></iframe></template></details></body></html>'
            result = decorate(source, True)
            parsed = MediaParser()
            parsed.feed(result)
            self.assertEqual(parsed.external, [url])
            self.assertEqual(parsed.live_sources, [])
            self.assertEqual(parsed.gates, 1)
            self.assertIn('data-auto-prompt="true"', result)
            self.assertIn("data-media-load", result)
            self.assertIn("data-media-decline", result)
            self.assertIn("data-media-stop hidden", result)

    def test_arweave(self):
        source = '<html lang="en"><head></head><body><video controls><source src="https://arweave.net/example"></video></body></html>'
        result = decorate(source, False)
        parsed = MediaParser()
        parsed.feed(result)
        self.assertEqual(parsed.external, ['https://arweave.net/example'])
        self.assertEqual(parsed.live_sources, [])
        self.assertEqual(parsed.gates, 1)
        self.assertIn('data-auto-prompt="true"', result)

    def test_unreviewed_active_source(self):
        with self.assertRaises(ValueError):
            decorate('<iframe src="https://unreviewed.invalid/"></iframe>', False)

    def test_local_frame_untouched(self):
        frame = '<iframe src="assets/cv.html"></iframe>'
        result = decorate('<html><head></head><body>'+frame+'</body></html>', False)
        self.assertIn(frame, result)
        self.assertIn('data-auto-prompt="false"', result)

    def test_tooltip_credit(self):
        for fr in (True, False):
            source = '<html><head></head><body><div class="ethereum-tooltip">Original joke!</div><footer></footer></body></html>'
            result = decorate(source, fr)
            credit = "Projet de publication IPFS via Kura" if fr else "Planned IPFS publication via Kura"
            self.assertIn('Original joke!<br><span class="kura-tooltip-credit">'+credit, result)
            self.assertEqual(len(result.split(credit)) - 1, 2)
            self.assertNotIn("Published on IPFS via", result)
            self.assertNotIn("Publié sur IPFS via", result)

    def test_contact_notice(self):
        for fr in (True, False):
            form = '<form action="https://formsubmit.co/example@invalid.test" method="POST"></form>'
            with self.assertRaises(ValueError):
                decorate('<html><head></head><body>'+form+'</body></html>', fr)
            p = legal_page(fr)
            self.assertNotIn("formsubmit.co", p)
            self.assertIn("mailto:", p)

    def test_legal_credit(self):
        for fr in (True, False):
            p = legal_page(fr)
            self.assertNotIn('Published on IPFS via', p)
            self.assertNotIn('Publié sur IPFS via', p)
            self.assertIn('mael.rolland@protonmail.com', p)
            self.assertIn('https://kura.samourai.app/', p)
        self.assertIn("Publié sur IPFS via", footer(True, True, True))

if __name__ == '__main__':
    unittest.main()
