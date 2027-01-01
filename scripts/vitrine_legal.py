"""Privacy/credits post-processing for the static vitrine package.

No network, deployment, or tracking. The default is always planned Kura
publication, never an assertion of an existing IPFS deployment.
"""
import re
from html import escape
from urllib.parse import urlsplit

LEGAL = ("legal.html", "legal-fr.html")
KURA = "https://kura.samourai.app/"
POLICIES = {
    "www.youtube-nocookie.com": ("YouTube (Google)", "https://policies.google.com/privacy"),
    "tube.futuretic.fr": ("PeerTube (La Labomedia / Futuretic)", "https://tube.futuretic.fr/about/instance"),
    "arweave.net": ("Arweave", "https://arweave.org/privacy-policy"),
}
# The old scripts open frames on the details toggle. Remove only these exact
# small handlers; the consent button below is the sole activation mechanism.
OLD_TOGGLE = re.compile(r"<script>\s*document\.querySelectorAll\('\.(?:thesis-media|talks-media)'\)\.forEach\(box => \{\s*box\.addEventListener\('toggle', \(\) => \{\s*if \(!box\.open\) box\.querySelector\('iframe'\)\?\.remove\(\);\s*else if \(!box\.querySelector\('iframe'\)\) box\.append\(box\.querySelector\('template'\)\.content\.cloneNode\(true\)\);\s*\}\);\s*\}\);\s*</script>")
DETAIL = re.compile(r"<details\b[^>]*>[\s\S]*?</details>", re.I)
FRAME = re.compile(r'<iframe\b[^>]*\bsrc="(https://[^"]+)"[^>]*>[\s\S]*?</iframe>', re.I)
VIDEO = re.compile(r'<video\b[^>]*>[\s\S]*?</video>', re.I)
REMOTE = re.compile(r'\bsrc\s*=\s*["\'](https?://[^"\']+)["\']', re.I)

LINK = re.compile(r"<link\b[^>]*>", re.I)
ACTIVE_SOURCE = re.compile(r"\b(?:src|poster)\s*=\s*[\"'](?:https?:)?//", re.I)
REMOTE_SRCSET = re.compile(r"\bsrcset\s*=\s*[\"'][^\"']*(?:https?:)?//", re.I)
RESOURCE_RELATIONS = {"stylesheet", "icon", "preload", "prefetch", "modulepreload", "manifest", "prerender", "preconnect", "dns-prefetch"}

def protect_resource_hints(page):
    # External links are navigational; preconnect/DNS-prefetch are not.
    # Preserve canonical, alternate and local preload links unchanged.
    def check(match):
        tag = match.group()
        rel = re.search(r"\brel\s*=\s*[\"']([^\"']+)[\"']", tag, re.I)
        href = re.search(r"\bhref\s*=\s*[\"']((?:https?:)?//[^\"']+)[\"']", tag, re.I)
        if rel and href:
            relations = set(rel.group(1).lower().split())
            if relations & {"preconnect", "dns-prefetch"}:
                return ""
            if relations & RESOURCE_RELATIONS:
                raise ValueError(f"Unreviewed remote resource hint: {href.group(1)}")
        return tag
    return LINK.sub(check, page).replace("<!-- DNS prefetch for external links -->", "")

# One narrowly scoped, local consent preference. Provider media remain inert
# until an explicit global or individual choice; no analytics are introduced.
JS = """<script>
(() => {
  const panel = document.querySelector('#vitrine-media-dialog');
  if (!panel) return;
  const boxes = Array.from(document.querySelectorAll('[data-vitrine-consent]'));
  const manage = Array.from(document.querySelectorAll('[data-media-manage]'));
  const withdraw = Array.from(document.querySelectorAll('[data-media-withdraw]'));
  const autoPrompt = boxes.length > 0 && panel.dataset.autoPrompt === 'true';
  // Distinct website prefixes on a path-based gateway get distinct choices.
  const key = 'mael-rolland:vitrine-media:v1:' + location.pathname.replace(/[^/]*$/, '');
  const duration = 180 * 24 * 60 * 60 * 1000;
  let mode = null;
  let priorFocus = null;
  function decode(raw) {
    try {
      const current = JSON.parse(raw);
      return current && ['allow', 'decline'].includes(current.mode) &&
        Number.isFinite(current.until) && current.until > Date.now() ? current.mode : null;
    } catch { return null; }
  }
  function stored() {
    for (const kind of ['localStorage', 'sessionStorage']) {
      try {
        const storage = window[kind];
        const raw = storage.getItem(key);
        if (raw !== null) {
          const value = decode(raw);
          if (!value) {
            storage.removeItem(key);
            // Do not recover an old fallback after an expired local choice.
            if (kind === 'localStorage') {
              try { sessionStorage.removeItem(key); } catch {}
            }
          }
          return value;
        }
      } catch {}
    }
    return null;
  }
  function save(choice) {
    const value = JSON.stringify({mode: choice, until: Date.now() + duration});
    try {
      localStorage.setItem(key, value);
      try { sessionStorage.removeItem(key); } catch {}
    } catch { try { sessionStorage.setItem(key, value); } catch {} }
  }
  const visible = box => box.querySelector('.vitrine-media-mounted').children.length > 0;
  const updateTools = () => {
    const active = mode === 'allow' || boxes.some(visible);
    withdraw.forEach(button => { button.hidden = !active; });
  };
  const deactivate = box => {
    const mounted = box.querySelector('.vitrine-media-mounted');
    mounted.replaceChildren();
    delete box.dataset.mediaActive;
    box.querySelector('[data-media-load]').hidden = false;
    box.querySelector('[data-media-decline]').hidden = false;
    box.querySelector('[data-media-stop]').hidden = true;
    updateTools();
  };
  const mount = box => {
    if (visible(box)) return;
    // Setting an already-open boolean attribute is still a mutation in
    // Chromium. Avoid accidentally treating that write as a closure.
    if (!box.open) box.open = true;
    box.querySelector('.vitrine-media-mounted').replaceChildren(
      box.querySelector('template').content.cloneNode(true)
    );
    box.dataset.mediaActive = 'true';
    box.querySelector('[data-media-load]').hidden = true;
    box.querySelector('[data-media-decline]').hidden = true;
    box.querySelector('[data-media-stop]').hidden = false;
    updateTools();
  };
  function applyMode(choice) {
    mode = choice;
    if (choice === 'allow') boxes.forEach(mount);
    else boxes.forEach(box => {
      deactivate(box);
      box.open = false;
    });
    updateTools();
  }
  function closePanel() {
    if (typeof panel.close === 'function') panel.close();
    else panel.removeAttribute('open');
    if (priorFocus && priorFocus.isConnected && priorFocus !== document.body) priorFocus.focus();
  }
  function decide(choice) {
    save(choice);
    applyMode(choice);
    closePanel();
  }
  function dismiss() {
    // Closing an undecided first prompt is non-consent. Remember that refusal
    // so the panel does not nag visitors. Closing Settings changes nothing.
    if (!mode) decide('decline');
    else closePanel();
  }
  function openPanel(trigger) {
    if (panel.open) return;
    priorFocus = trigger || document.activeElement;
    if (typeof panel.showModal === 'function') panel.showModal();
    else panel.setAttribute('open', '');
    panel.querySelector('[data-media-global-decline]').focus();
  }
  boxes.forEach(box => {
    const load = box.querySelector('[data-media-load]');
    const stop = box.querySelector('[data-media-stop]');
    const decline = box.querySelector('[data-media-decline]');
    decline.addEventListener('click', () => { deactivate(box); box.open = false; box.firstElementChild.focus(); });
    load.addEventListener('click', () => {
      mount(box);
      stop.focus();
    });
    stop.addEventListener('click', () => { deactivate(box); load.focus(); });
    // Closing a player withdraws its permission for this page, even after
    // site-wide consent. A later explicit click can load that player again.
    box.firstElementChild.addEventListener('click', () => {
      if (box.open) deactivate(box);
    });
    new MutationObserver(records => {
      if (records.some(record => record.oldValue !== null)) deactivate(box);
    }).observe(box, {attributes:true, attributeFilter:['open'], attributeOldValue:true});
    box.addEventListener('toggle', () => { if (!box.open) deactivate(box); });
  });
  manage.forEach(button => {
    button.hidden = false;
    button.addEventListener('click', () => openPanel(button));
  });
  withdraw.forEach(button => button.addEventListener('click', () => {
    decide('decline');
    if (manage[0]) manage[0].focus();
  }));
  panel.querySelector('[data-media-global-allow]').addEventListener('click', () => decide('allow'));
  panel.querySelector('[data-media-global-decline]').addEventListener('click', () => decide('decline'));
  panel.querySelector('[data-media-dialog-close]').addEventListener('click', dismiss);
  panel.addEventListener('cancel', event => { event.preventDefault(); dismiss(); });
  window.addEventListener('storage', event => {
    if (event.key !== key && event.key !== null) return;
    if (event.storageArea === localStorage) {
      // A local choice changed or was erased in another tab. Never resurrect
      // an older session fallback in response to that signal.
      try { sessionStorage.removeItem(key); } catch {}
    }
    const updated = stored();
    if (updated !== mode || updated !== 'allow') {
      // Revocation and expiry clear already mounted media. A newly granted
      // global choice is also express consent from another tab of this site.
      applyMode(updated);
      if (panel.open && updated) closePanel();
    }
  });
  window.addEventListener('pagehide', () => boxes.forEach(deactivate));
  window.addEventListener('pageshow', event => {
    if (event.persisted) applyMode(stored());
  });
  mode = stored();
  if (mode === 'allow') applyMode(mode);
  else if (!mode && autoPrompt) openPanel();
  updateTools();
})();
</script>"""
CSS = """<style>
.vitrine-legal-credit { padding:.65rem; margin:.6rem auto; text-align:center;
 font: 18px/1.5 'VT323',monospace; overflow-wrap:anywhere; }
.vitrine-legal-credit a,.vitrine-consent-notice a { color:inherit; text-decoration:underline; }
.vitrine-consent-notice { font:18px/1.5 'VT323',monospace; margin:.6rem 0; }
.vitrine-consent-notice button,.vitrine-legal-credit button,#vitrine-media-dialog button {
 font:inherit; color:var(--text-primary,#ffcc66); background:var(--button-bg,#8b0000);
 padding:.45rem .7rem; margin:.15rem; min-height:44px;
 border:1px solid var(--button-border,#ffcc66); border-radius:.3rem; cursor:pointer; }
.vitrine-consent-notice button:hover,.vitrine-legal-credit button:hover,#vitrine-media-dialog button:hover {
 background:var(--button-hover,#a52a2a); }
.vitrine-consent-notice button:focus-visible,.vitrine-legal-credit button:focus-visible,#vitrine-media-dialog :focus-visible {
 outline:2px solid var(--text-accent,#33ff33); outline-offset:3px; }
[data-media-active="true"] .vitrine-consent-notice p { display:none; }
.vitrine-media-mounted { width:100%; min-width:0; }
.vitrine-media-mounted iframe { display:block; width:100%; aspect-ratio:16/9; height:auto; border:0; }
.vitrine-media-mounted video { max-width:100%; height:auto; }
[data-media-manage][hidden],[data-media-withdraw][hidden],.vitrine-consent-notice [hidden] { display:none !important; }
.vitrine-legal-credit .vitrine-media-preferences { margin-top:.4rem; display:flex; flex-wrap:wrap; gap:.3rem; justify-content:center; }
#vitrine-media-dialog {
 box-sizing:border-box; width:min(32rem,calc(100% - 1.5rem)); max-width:calc(100% - 1.5rem);
 max-height:calc(100dvh - 1.5rem); margin:auto; overflow:auto;
 padding:.95rem; background:var(--bg-fallback,#4d0000); color:var(--text-primary,#ffcc66);
 border:2px solid var(--button-border,#ffcc66); border-radius:.35rem;
 font:20px/1.22 'VT323',monospace; text-align:left; overflow-wrap:anywhere; }
#vitrine-media-dialog[open] { display:block; z-index:2000; }
#vitrine-media-dialog:not([open]) { display:none; }
#vitrine-media-dialog::backdrop { background:rgba(0,0,0,.62); }
#vitrine-media-dialog h2 {
 color:inherit; margin:.3rem 2.8rem .7rem 0; text-align:left; font:clamp(13px,3vw,16px)/1.5 'Press Start 2P',monospace; font-size:clamp(13px,3vw,16px)!important; }
#vitrine-media-dialog p { margin:.45rem 0; }
#vitrine-media-dialog a { color:var(--text-accent,#33ff33); text-decoration:underline; }
#vitrine-media-dialog .vitrine-dialog-actions { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:.45rem; }
#vitrine-media-dialog .vitrine-dialog-actions button { min-width:0; margin:0; text-align:center; }
#vitrine-media-dialog [data-media-dialog-close] { position:absolute; top:.5rem; right:.5rem; width:44px; margin:0; padding:.1rem; }
@media(max-width:335px) {
 #vitrine-media-dialog .vitrine-dialog-actions { grid-template-columns:1fr; }
}
</style>"""

def preferences(fr):
    manage = "Gérer les vidéos externes" if fr else "Manage external videos"
    withdraw = "Retirer l’autorisation des vidéos" if fr else "Withdraw video permission"
    return (f'<span class="vitrine-media-preferences"><button type="button" data-media-manage hidden '
            f'aria-haspopup="dialog">{manage}</button><button type="button" data-media-withdraw hidden>'
            f'{withdraw}</button></span>')

def dialog(fr, auto_prompt):
    if fr:
        title = "Vidéos externes"
        info = ("Afficher les vidéos de YouTube (Google), PeerTube (Futuretic / La Labomedia) "
                "et Arweave ? Le chargement transmet votre adresse IP et des informations sur votre navigateur. "
                "Ces fournisseurs peuvent utiliser des traceurs de fonctionnement, d’audience ou de personnalisation.")
        choice = ("Le refus ou la fermeture initiale ne bloque pas le site. Vous pouvez autoriser les lecteurs un par un. "
                  "Le choix est conservé ici 180 jours maximum, modifiable ou révocable en bas de page.")
        close, allow, decline, details = "Fermer la fenêtre", "Autoriser les vidéos", "Refuser les vidéos", "Confidentialité et fournisseurs"
        legal = "legal-fr.html"
    else:
        title = "External videos"
        info = ("Display videos from YouTube (Google), PeerTube (Futuretic / La Labomedia) "
                "and Arweave? Loading sends your IP address and browser information to these providers. "
                "They may use trackers for operation, analytics or personalisation.")
        choice = ("Declining or closing the first prompt does not block the site. You can allow players individually. "
                  "Your choice lasts up to 180 days locally and can be changed or withdrawn at the bottom of the page.")
        close, allow, decline, details = "Close dialog", "Allow videos", "Decline videos", "Privacy and providers"
        legal = "legal.html"
    return f"""<dialog id="vitrine-media-dialog" aria-labelledby="vitrine-media-title" aria-describedby="vitrine-media-info vitrine-media-choice" data-auto-prompt="{str(auto_prompt).lower()}">
<button type="button" data-media-dialog-close aria-label="{close}">×</button>
<h2 id="vitrine-media-title">{title}</h2><p id="vitrine-media-info">{info}</p>
<p id="vitrine-media-choice">{choice}</p><p><a href="{legal}">{details}</a></p>
<div class="vitrine-dialog-actions">
<button type="button" data-media-global-allow>{allow}</button>
<button type="button" data-media-global-decline>{decline}</button>
</div></dialog>"""

def kura_credit(fr, kura_verified=False):
    return ("Publié sur IPFS via Kura (Samouraï Coop)" if fr else "Published on IPFS via Kura (Samouraï Coop)") if kura_verified else ("Projet de publication IPFS via Kura (Samouraï Coop)" if fr else "Planned IPFS publication via Kura (Samouraï Coop)")

def footer(fr, badge, kura_verified=False):
    key = "legal-fr.html" if fr else "legal.html"
    label = "Mentions légales et confidentialité" if fr else "Legal notice and privacy"
    credit = kura_credit(fr, kura_verified)
    brand = 'Made by Ethereum · ' if badge else ''
    return f'<div class="vitrine-legal-credit">{brand}<a href="{KURA}" target="_blank" rel="noopener noreferrer">{credit}</a><br><a href="{key}">{label}</a>{preferences(fr)}</div>'

def consent_notice(fr, host):
    name, policy = POLICIES[host]
    if fr:
        notice = f"Le contenu est fourni par {name}. Son chargement transmet notamment votre adresse IP et des informations sur votre navigateur. Le fournisseur peut utiliser des traceurs pour le fonctionnement, la mesure d’audience ou la personnalisation selon ses propres règles. Le refus n’empêche pas de lire cette page."
        buttons = ("Autoriser et charger", "Retirer l’autorisation", "Informations du fournisseur", "Refuser")
    else:
        notice = f"This content is provided by {name}. Loading it sends your IP address and browser information to the provider, which may use trackers for operation, analytics or personalisation under its own rules. Declining does not prevent you from reading this page."
        buttons = ("Allow and load", "Withdraw permission", "Provider information", "Decline")
    return f'<div class="vitrine-consent-notice"><p>{escape(notice)} <a href="{policy}" target="_blank" rel="noopener noreferrer">{buttons[2]}</a>.</p><button type="button" data-media-load>{buttons[0]}</button><button type="button" data-media-decline>{buttons[3]}</button><button type="button" data-media-stop hidden>{buttons[1]}</button></div><div class="vitrine-media-mounted"></div>'

def protect(page, fr):
    # Existing external frames are already in inert templates. Do not mount
    # until the user expressly accepts this individual player.
    def details(match):
        block = match.group()
        frame = FRAME.search(block)
        if not frame:
            return block
        host = urlsplit(frame.group(1)).hostname
        if host not in POLICIES or "<template>" not in block:
            raise ValueError(f"Unreviewed embedded media: {host}")
        if re.search(r"(?i)(?:[?&]|&amp;)autoplay=(?:1|true)(?:&|$)", frame.group(1)):
            raise ValueError(f"Embedded media autoplay forbidden: {host}")
        block = re.sub(r"<details\b", "<details data-vitrine-consent", block, count=1)
        return block.replace("<template>", consent_notice(fr, host) + "<template>", 1)
    page = DETAIL.sub(details, page)
    def video(match):
        block = match.group()
        remote = REMOTE.search(block)
        if not remote:
            return block
        host = urlsplit(remote.group(1)).hostname
        if host not in POLICIES:
            raise ValueError(f"Unreviewed video: {host}")
        if re.search(r"(?i)<video\b[^>]*\sautoplay(?:\s|=|>)", block):
            raise ValueError(f"Video autoplay forbidden: {host}")
        label = "Vidéo externe" if fr else "External video"
        fallback = "Ouvrir chez le fournisseur" if fr else "Open on provider site"
        return (f'<details class="thesis-media" data-vitrine-consent><summary>{label}</summary>'
                f'<a href="{escape(remote.group(1), quote=True)}" target="_blank" rel="noopener noreferrer">{fallback}</a>'
                + consent_notice(fr, host) + "<template>" + block + "</template></details>")
    page = VIDEO.sub(video, page)
    page = OLD_TOGGLE.sub("", page)
    # Fail closed for any remaining remote source, including future additions.
    remainder = re.sub(r"<template>[\s\S]*?</template>", "", page, flags=re.I)
    if ACTIVE_SOURCE.search(remainder) or REMOTE_SRCSET.search(remainder):
        raise ValueError("Unreviewed active external source")
    if "content.cloneNode(true)" in page and "data-vitrine-consent" in page:
        raise ValueError("Review unmatched media cloning code")
    return page

def decorate(page, fr, kura_verified=False):
    badge = "builtonethereum.png" in page
    page = re.sub(r'https://docs\.ethswarm\.org/?', "these-fr.html" if fr else "these.html", page)
    page = page.replace('alt="Built on Ethereum"', 'alt="Made by Ethereum"')
    # Preserve the existing joke and append the same truthful publication credit.
    page = re.sub(r'(<div class="ethereum-tooltip">[\s\S]*?)(</div>)',
                  lambda m: m.group(1).rstrip() + '<br><span class="kura-tooltip-credit">'
                  + escape(kura_credit(fr, kura_verified)) + '</span>\n' + m.group(2), page)

    page = protect(protect_resource_hints(page), fr)
    if "https://formsubmit.co/" in page:
        raise ValueError("Unexpected external contact form")
    credit = footer(fr, badge, kura_verified)
    if "</footer>" in page:
        page = page.replace("</footer>", credit + "</footer>", 1)
    elif 'class="grc-header"' in page or 'class="site-header"' in page:
        # Keep a visible accessible legal link inside the full-screen tools.
        page = page.replace("</header>", '<a href="' + ("legal-fr.html" if fr else "legal.html") + '" class="vitrine-legal-tool" style="font-size:12px;color:inherit;text-decoration:underline;white-space:nowrap">' + ("Confidentialité" if fr else "Privacy") + "</a></header>", 1)
    else:
        page = page.replace("</body>", '<footer>' + credit + '</footer></body>', 1)
    page = page.replace("</head>", CSS + "</head>", 1)
    # Prompt automatically only on a page with an actual protected player.
    auto_prompt = bool(re.search(r"<details\b[^>]*\sdata-vitrine-consent(?:\s|=|>)", page, re.I))
    page = page.replace("</body>", dialog(fr, auto_prompt) + JS + "</body>", 1)
    return page

LEGAL_THEME = """<script>
(() => {
    const body = document.body;
    const themeButton = document.querySelector('.legal-theme-toggle');
    const icon = document.querySelector('#theme-icon');
    const text = document.querySelector('#theme-text');
    const fr = document.documentElement.lang === 'fr';
    function apply(theme) {
        body.dataset.theme = theme;
        const toDark = theme !== 'dark';
        icon.src = toDark ? 'assets/icons/Moon.jpg' : 'assets/icons/Sun.jpg';
        text.textContent = toDark ? (fr ? 'Sombre' : 'Dark') : (fr ? 'Clair' : 'Light');
        themeButton.setAttribute('aria-label', toDark ? (fr ? 'Activer le thème sombre' : 'Enable dark theme') : (fr ? 'Activer le thème clair' : 'Enable light theme'));
        themeButton.setAttribute('aria-pressed', String(theme === 'dark'));
    }
    let theme = 'light';
    try { if (localStorage.getItem('theme') === 'dark') theme = 'dark'; } catch {}
    apply(theme);
    themeButton.addEventListener('click', () => {
        theme = body.dataset.theme === 'dark' ? 'light' : 'dark';
        apply(theme);
        try { localStorage.setItem('theme', theme); } catch {}
    });
})();
</script>"""

LEGAL_CSS = """<style>
body.vitrine-legal-page { box-sizing:border-box; padding:clamp(16px,4vw,36px); font:21px/1.5 'VT323',monospace; }
.vitrine-legal-page .legal-wrap { box-sizing:border-box; width:min(100%,760px); margin:0 auto; text-align:left; }
.vitrine-legal-page .legal-nav { display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:.6rem 1rem; margin-bottom:2rem; }
.vitrine-legal-page .legal-nav a { display:inline-block; padding:.3rem 0; }
.vitrine-legal-page a { color:var(--text-accent); text-decoration:none; overflow-wrap:anywhere; }
.vitrine-legal-page a:hover { text-decoration:underline; }
.vitrine-legal-page a:focus-visible,.vitrine-legal-page button:focus-visible { outline:2px solid var(--text-accent); outline-offset:3px; }
.vitrine-legal-page .legal-theme-toggle { position:static; font:18px/1.25 'VT323',monospace; padding:.25rem .55rem; min-height:44px; }
.vitrine-legal-page .legal-theme-toggle img { width:14px; height:14px; }
.vitrine-legal-page h1,.vitrine-legal-page h2 { color:var(--text-primary); text-align:left; font-family:'Press Start 2P',monospace; overflow-wrap:break-word; }
.vitrine-legal-page h1 { font-size:clamp(16px,3vw,23px); line-height:1.6; margin-bottom:1.6rem; }
.vitrine-legal-page h2 { font-size:clamp(12px,2.4vw,15px)!important; line-height:1.6; margin-top:1.8rem; }
.vitrine-legal-page main { min-width:0; }
.vitrine-legal-page footer { border-top:2px solid var(--button-border); margin-top:3rem; }
.vitrine-legal-page .vitrine-legal-credit a { color:var(--text-accent); }
@media(max-width:480px) { body.vitrine-legal-page { font-size:20px; } .vitrine-legal-page .legal-nav { margin-bottom:1.2rem; } }
</style>"""

def legal_page(fr, kura_verified=False):
    title = "Mentions légales et confidentialité" if fr else "Legal notice and privacy"
    alternate = "legal.html" if fr else "legal-fr.html"
    home = "index-fr.html" if fr else "index.html"
    lang = "fr" if fr else "en"
    label = "Accueil" if fr else "Home"
    content = FR if fr else EN
    theme_label = "Sombre" if fr else "Dark"
    return f"""<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title} · Maël Rolland</title>
<link rel="stylesheet" href="style.css"><link rel="alternate" hreflang="{'en' if fr else 'fr'}" href="{alternate}"><link rel="alternate" hreflang="{lang}" href="{'legal-fr.html' if fr else 'legal.html'}">
<link rel="icon" type="image/png" sizes="32x32" href="favicon_32x32.png">{CSS}{LEGAL_CSS}</head>
<body class="vitrine-legal-page"><div class="legal-wrap">
<nav class="legal-nav" aria-label="{'Navigation' if fr else 'Site navigation'}"><a href="{home}">← {label}</a><a href="{alternate}" hreflang="{'en' if fr else 'fr'}" lang="{'en' if fr else 'fr'}">{'English' if fr else 'Français'}</a>
<button class="theme-toggle legal-theme-toggle" type="button" aria-pressed="false"><img id="theme-icon" src="assets/icons/Moon.jpg" alt=""> <span id="theme-text">{theme_label}</span></button></nav>
<main><h1>{title}</h1>{content}</main><footer>{footer(fr,False,kura_verified)}</footer></div>
{dialog(fr,False)}{LEGAL_THEME}{JS}</body></html>"""

FR = """<h2>Éditeur et contact</h2><p>Maël Rolland, site académique personnel. Responsable éditorial : Maël Rolland. Contact : <a href="mailto:mael.rolland@protonmail.com">mael.rolland@protonmail.com</a>.</p>
<h2>Hébergement</h2><p>Pour la version GitHub Pages : GitHub, Inc., 88 Colin P. Kelly Jr. St., San Francisco, CA 94107, États-Unis ; GitHub B.V., Prins Bernhardplein 200, 1097 JB Amsterdam, Pays-Bas. <a href="https://github.com/contact">Contact GitHub</a> · <a href="https://docs.github.com/fr/site-policy/privacy-policies/github-general-privacy-statement">Politique de confidentialité</a>. GitHub indique <a href="https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages#data-collection">journaliser l’adresse IP des visiteurs pour la sécurité</a>, indépendamment de leur connexion à GitHub.</p>
<p>Publication IPFS envisagée via <a href="https://kura.samourai.app/">Kura</a>, projet de Samouraï Coop, 149 avenue du Maine, 75014 Paris, SIRET 83048510800021 (<a href="https://www.samourai.world/legal/">mentions légales de la coopérative</a>). Le projet de publication ne signifie pas que cette version est déjà hébergée par Kura.</p>
<h2>Données et traceurs</h2><p>Les pages statiques ne comportent pas de dispositif publicitaire ou de mesure d’audience ajouté par l’éditeur. Les polices et bibliothèques nécessaires sont servies localement. Le choix du thème et les annotations créées dans le lecteur peuvent être enregistrés dans le stockage local du navigateur ; ils restent sur l’appareil, sauf export volontaire. Vous pouvez les effacer dans les paramètres de votre navigateur. Les liens externes n’activent le site tiers que si vous les suivez.</p>
<p>Les contenus externes YouTube (Google), PeerTube (Futuretic / La Labomedia) et Arweave ne sont chargés qu’après autorisation explicite : vous pouvez autoriser tous les lecteurs via la fenêtre de choix ou autoriser un lecteur à la fois. Leur chargement transmet des informations de connexion aux fournisseurs ; ceux-ci peuvent utiliser des traceurs liés au fonctionnement, à la mesure d’audience ou à la personnalisation. La fenêtre s’ouvre automatiquement lors de la première visite sur une page contenant un lecteur externe, pas sur l’accueil ni les pages sans lecteur. Le refus ou sa fermeture laisse le reste du site accessible. Le choix général est enregistré dans le stockage local du navigateur pour 180 jours au maximum (ou pour la session si le stockage local est indisponible). Il est valable pour cette version du site sous la même adresse ; le choix lecteur par lecteur est limité à la page en cours. Les boutons « Gérer les vidéos externes » et « Retirer l’autorisation des vidéos » permettent de modifier ou retirer le choix général à tout moment ; refermer ou arrêter un lecteur interrompt son chargement sur la page en cours, sans effacer les données déjà reçues par le tiers. Voir <a href="https://policies.google.com/privacy">Google</a>, <a href="https://tube.futuretic.fr/about/instance">Futuretic / La Labomedia</a> et <a href="https://arweave.org/privacy-policy">Arweave</a>.</p>
<p>Le contact se fait par courriel direct : aucun formulaire ni service de transmission n’est intégré au site.</p>
<p>Si vous contactez l’éditeur par courriel, votre adresse et votre message servent à répondre à votre demande (intérêt légitime à gérer les échanges). Les informations ne sont pas cédées à des fins commerciales. Elles sont conservées le temps nécessaire au traitement de l’échange et, le cas échéant, aux obligations ou à la conservation légitime des correspondances professionnelles.</p>
<p>Vous pouvez demander l’accès, la rectification, l’effacement, la limitation ou, selon le traitement, vous opposer ou exercer la portabilité auprès de l’adresse ci-dessus. Vous pouvez également saisir la <a href="https://www.cnil.fr/fr/plaintes">CNIL</a>. Les fournisseurs tiers gèrent leurs propres traitements et peuvent opérer hors de l’EEE ; leurs notices précisent leurs pratiques et vos recours.</p>
<h2>Propriété intellectuelle</h2><p>Le code est diffusé selon la <a href="LICENSE">licence GPL</a> du dépôt. Cette licence ne s’étend pas automatiquement à la thèse, aux publications, images, enregistrements, marques ou œuvres de tiers. Les droits restent ceux de leurs auteurs ou titulaires ; les licences propres aux documents et ressources s’appliquent. <a href="assets/vendor/SOURCES.md">Crédits des bibliothèques et polices locales</a>. Le sigle Made by Ethereum est un clin d’œil graphique : il ne constitue pas une attestation technique d’hébergement sur Ethereum.</p>"""
EN = """<h2>Publisher and contact</h2><p>Maël Rolland, personal academic website. Editorial responsibility: Maël Rolland. Contact: <a href="mailto:mael.rolland@protonmail.com">mael.rolland@protonmail.com</a>.</p>
<h2>Hosting</h2><p>For the GitHub Pages version: GitHub, Inc., 88 Colin P. Kelly Jr. St., San Francisco, CA 94107, United States; GitHub B.V., Prins Bernhardplein 200, 1097 JB Amsterdam, Netherlands. <a href="https://github.com/contact">GitHub contact</a> · <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">Privacy statement</a>. GitHub states that it <a href="https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages#data-collection">logs visitors’ IP addresses for security</a>, whether or not they are signed in to GitHub.</p>
<p>IPFS publication is planned through <a href="https://kura.samourai.app/">Kura</a>, a project of Samouraï Coop, 149 avenue du Maine, 75014 Paris, SIRET 83048510800021 (<a href="https://www.samourai.world/legal/">cooperative legal notice</a>). The planned publication does not mean this version is already hosted by Kura.</p>
<h2>Data and trackers</h2><p>The static pages do not contain advertising or audience analytics added by the publisher. Fonts and required libraries are served locally. Theme preferences and annotations created in the thesis reader may be stored locally in the browser; they remain on your device unless you choose to export them. You can erase them in your browser settings. External links only open the third-party site if you follow them.</p>
<p>External content from YouTube (Google), PeerTube (Futuretic / La Labomedia) and Arweave loads only after express permission: you can allow all players through the choice dialog or allow players individually. Loading transfers connection information to the providers, which may use trackers for operation, analytics or personalisation. The dialog opens automatically on the first visit to a page containing an external player, not on the home page or pages without a player. Declining or closing it leaves the rest of the website accessible. The general choice is stored locally in the browser for up to 180 days (or for the session if local storage is unavailable). It applies to this website at the same address; individual player choices apply only to the current page. Use “Manage external videos” or “Withdraw video permission” to change or withdraw the general choice at any time; closing or stopping a player interrupts its loading on the current page, without erasing data already received by the third party. See <a href="https://policies.google.com/privacy">Google</a>, <a href="https://tube.futuretic.fr/about/instance">Futuretic / La Labomedia</a> and <a href="https://arweave.org/privacy-policy">Arweave</a>.</p>
<p>Contact is by direct email: the website contains no contact form or form-processing service.</p>
<p>If you contact the publisher by email, your address and message are used to answer your request (legitimate interest in handling correspondence). Information is not sold for commercial purposes. It is retained as necessary to handle the correspondence and, where applicable, for legal obligations or legitimate professional record-keeping.</p>
<p>You may request access, rectification, erasure, restriction or, depending on the processing, object or exercise portability by writing to the address above. You may also lodge a complaint with the French supervisory authority, <a href="https://www.cnil.fr/fr/plaintes">CNIL</a>. Third-party providers manage their own processing and may operate outside the EEA; their notices describe their practices and your rights.</p>
<h2>Intellectual property</h2><p>The code is distributed under the repository’s <a href="LICENSE">GPL licence</a>. This licence does not automatically extend to the dissertation, publications, images, recordings, trademarks or third-party works. Rights remain with their authors or rightsholders; resource-specific licences apply. <a href="assets/vendor/SOURCES.md">Credits for local libraries and fonts</a>. The Made by Ethereum logo is a graphic reference, not a technical claim that the website is hosted on Ethereum.</p>"""

def apply_legal(target, pages, paths):
    """Validate all decorations before making any changes to copied output."""
    generated = {}
    for filename in sorted(pages):
        source = (target / filename).read_text()
        fr = bool(re.search(r'<html\b[^>]*\blang="fr"', source))
        generated[filename] = decorate(source, fr)
    for filename in LEGAL:
        generated[filename] = legal_page(filename.endswith("-fr.html"))
    # #137's discovery pass generates the XML sitemap and public indexing.
    # HTML site maps use the same visible legal links already added by decorate().
    for filename, rendered in generated.items():
        (target / filename).write_text(rendered)
    pages.update(LEGAL)
    paths.update(LEGAL)
