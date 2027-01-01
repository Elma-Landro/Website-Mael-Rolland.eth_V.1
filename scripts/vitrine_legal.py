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

JS = """<script>
(() => {
  const deactivate = box => {
    const mounted = box.querySelector('.vitrine-media-mounted');
    if (mounted) mounted.replaceChildren();
    box.querySelector('[data-media-load]').hidden = false;
    box.querySelector('[data-media-decline]').hidden = false;
    box.querySelector('[data-media-stop]').hidden = true;
  };
  document.querySelectorAll('[data-vitrine-consent]').forEach(box => {
    const load = box.querySelector('[data-media-load]');
    const stop = box.querySelector('[data-media-stop]');
    const decline = box.querySelector('[data-media-decline]');
    decline.addEventListener('click', () => { deactivate(box); box.open = false; box.firstElementChild.focus(); });
    load.addEventListener('click', () => {
      if (load.hidden) return;
      const template = box.querySelector('template');
      const mounted = box.querySelector('.vitrine-media-mounted');
      mounted.replaceChildren(template.content.cloneNode(true));
      load.hidden = true;
      decline.hidden = true;
      stop.hidden = false;
      stop.focus();
    });
    stop.addEventListener('click', () => { deactivate(box); load.focus(); });
    // Closing by mouse/keyboard clears consent before the native action.
    box.firstElementChild.addEventListener('click', () => {
      if (box.open) deactivate(box);
    });
    // Attribute records are not coalesced like toggle events. A programmatic
    // close/reopen in the same task still has a removal record.
    new MutationObserver(records => {
      if (records.some(record => record.oldValue !== null)) deactivate(box);
    }).observe(box, {attributes:true, attributeFilter:['open'], attributeOldValue:true});
    box.addEventListener('toggle', () => { if (!box.open) deactivate(box); });
  });
})();
</script>"""
CSS = """<style>
.vitrine-legal-credit { padding:.65rem; margin:.6rem auto; text-align:center;
 font: 18px/1.5 'VT323',monospace; overflow-wrap:anywhere; }
.vitrine-legal-credit a,.vitrine-consent-notice a { color:inherit; text-decoration:underline; }
.vitrine-consent-notice { font:18px/1.5 'VT323',monospace; margin:.6rem 0; }
.vitrine-consent-notice button { font:inherit; padding:.45rem .7rem; margin:.15rem;
 border:1px solid currentColor; border-radius:.3rem; cursor:pointer; }
.vitrine-media-mounted iframe { width:100%; aspect-ratio:16/9; height:auto; border:0; }
.vitrine-media-mounted video { max-width:100%; height:auto; }
.vitrine-consent-notice [hidden] { display:none !important; }
</style>"""

def kura_credit(fr, kura_verified=False):
    return ("Publié sur IPFS via Kura (Samouraï Coop)" if fr else "Published on IPFS via Kura (Samouraï Coop)") if kura_verified else ("Projet de publication IPFS via Kura (Samouraï Coop)" if fr else "Planned IPFS publication via Kura (Samouraï Coop)")

def footer(fr, badge, kura_verified=False):
    key = "legal-fr.html" if fr else "legal.html"
    label = "Mentions légales et confidentialité" if fr else "Legal notice and privacy"
    credit = kura_credit(fr, kura_verified)
    brand = 'Made by Ethereum · ' if badge else ''
    return f'<div class="vitrine-legal-credit">{brand}<a href="{KURA}" target="_blank" rel="noopener noreferrer">{credit}</a><br><a href="{key}">{label}</a></div>'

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
        label = "Vidéo externe" if fr else "External video"
        fallback = "Ouvrir chez le fournisseur" if fr else "Open on provider site"
        return (f'<details class="thesis-media" data-vitrine-consent><summary>{label}</summary>'
                f'<a href="{escape(remote.group(1), quote=True)}" target="_blank" rel="noopener noreferrer">{fallback}</a>'
                + consent_notice(fr, host) + "<template>" + block + "</template></details>")
    page = VIDEO.sub(video, page)
    page = OLD_TOGGLE.sub("", page)
    # Fail closed for any remaining remote source, including future additions.
    remainder = re.sub(r"<template>[\s\S]*?</template>", "", page, flags=re.I)
    if REMOTE.search(remainder):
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

    page = protect(page, fr)
    if 'https://formsubmit.co/' in page and '<form ' in page:
        notice = ("Le formulaire transmet vos données à FormSubmit. Vous pouvez aussi écrire directement par e-mail. "
                  if fr else "The form sends your information to FormSubmit. You can also use direct email. ")
        policy = "Mentions de confidentialité" if fr else "Privacy information"
        href = "legal-fr.html" if fr else "legal.html"
        page = re.sub(r'(<form\b[^>]*action="https://formsubmit\.co/[^"]+"[^>]*>)',
                      lambda m: m.group(1) + f'<p class="vitrine-consent-notice">{notice}<a href="{href}">{policy}</a>.</p>', page)
    credit = footer(fr, badge, kura_verified)
    if "</footer>" in page:
        page = page.replace("</footer>", credit + "</footer>", 1)
    elif 'class="grc-header"' in page or 'class="site-header"' in page:
        # Keep a visible accessible legal link inside the full-screen tools.
        page = page.replace("</header>", '<a href="' + ("legal-fr.html" if fr else "legal.html") + '" class="vitrine-legal-tool" style="font-size:12px;color:inherit;text-decoration:underline;white-space:nowrap">' + ("Confidentialité" if fr else "Privacy") + "</a></header>", 1)
    else:
        page = page.replace("</body>", '<footer>' + credit + '</footer></body>', 1)
    page = page.replace("</head>", CSS + "</head>", 1)
    if "data-vitrine-consent" in page:
        page = page.replace("</body>", JS + "</body>", 1)
    return page

def legal_page(fr, kura_verified=False):
    title = "Mentions légales et confidentialité" if fr else "Legal notice and privacy"
    alternate = "legal.html" if fr else "legal-fr.html"
    home = "index-fr.html" if fr else "index.html"
    lang = "fr" if fr else "en"
    label = "Accueil" if fr else "Home"
    content = FR if fr else EN
    return f"""<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title} · Maël Rolland</title>
<link rel="stylesheet" href="assets/vendor/fonts.css"><link rel="alternate" hreflang="{'en' if fr else 'fr'}" href="{alternate}"><link rel="alternate" hreflang="{lang}" href="{'legal-fr.html' if fr else 'legal.html'}">
<style>body{{margin:0 auto;padding:1.5rem;max-width:760px;font:21px/1.5 'VT323',monospace;color:#20242a;background:#fff}}a{{color:#145879;overflow-wrap:anywhere}}h1{{font:clamp(16px,3vw,23px)/1.6 'Press Start 2P',monospace}}h2{{font:16px/1.6 'Press Start 2P',monospace;margin-top:2rem}}nav{{display:flex;justify-content:space-between}}footer{{border-top:1px solid #ccc;margin-top:3rem}}@media(prefers-color-scheme:dark){{body{{color:#eee;background:#17191c}}a{{color:#9edcf2}}}}</style></head>
<body><nav><a href="{home}">← {label}</a><a href="{alternate}" hreflang="{'en' if fr else 'fr'}">{'English' if fr else 'Français'}</a></nav><main><h1>{title}</h1>{content}</main><footer>{footer(fr,False,kura_verified)}</footer></body></html>"""

FR = """<h2>Éditeur et contact</h2><p>Maël Rolland, site académique personnel, non marchand. Responsable éditorial : Maël Rolland. Contact : <a href="mailto:mael.rolland@protonmail.com">mael.rolland@protonmail.com</a>.</p>
<h2>Hébergement</h2><p>Pour la version GitHub Pages : GitHub, Inc., 88 Colin P. Kelly Jr. St., San Francisco, CA 94107, États-Unis ; GitHub B.V., Prins Bernhardplein 200, 1097 JB Amsterdam, Pays-Bas. <a href="https://github.com/contact">Contact GitHub</a> · <a href="https://docs.github.com/fr/site-policy/privacy-policies/github-general-privacy-statement">Politique de confidentialité</a>. GitHub indique <a href="https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages#data-collection">journaliser l’adresse IP des visiteurs pour la sécurité</a>, indépendamment de leur connexion à GitHub.</p>
<p>Publication IPFS envisagée via <a href="https://kura.samourai.app/">Kura</a>, projet de Samouraï Coop, 149 avenue du Maine, 75014 Paris, SIRET 83048510800021 (<a href="https://www.samourai.world/legal/">mentions légales de la coopérative</a>). L’hébergeur effectif et les conditions de journalisation de la passerelle IPFS devront être précisés lors de cette publication. Le projet de publication ne signifie pas que cette version est déjà hébergée par Kura.</p>
<h2>Données et traceurs</h2><p>Les pages statiques ne comportent pas de dispositif publicitaire ou de mesure d’audience ajouté par l’éditeur. Les polices et bibliothèques nécessaires sont servies localement. Le choix du thème et les annotations créées dans le lecteur peuvent être enregistrés dans le stockage local du navigateur ; ils restent sur l’appareil, sauf export volontaire. Vous pouvez les effacer dans les paramètres de votre navigateur. Les liens externes n’activent le site tiers que si vous les suivez.</p>
<p>Les contenus externes YouTube, PeerTube et Arweave ne sont chargés qu’après autorisation explicite, lecteur par lecteur. Leur chargement transmet des informations de connexion aux fournisseurs ; ceux-ci peuvent utiliser des traceurs liés au fonctionnement, à la mesure d’audience ou à la personnalisation. Le refus laisse le reste du site accessible. Retirez l’autorisation avec le bouton prévu ou en refermant le lecteur ; cela interrompt le chargement ici, mais n’efface pas les données déjà reçues par le tiers. Les choix ne sont pas mémorisés entre les pages. Voir <a href="https://policies.google.com/privacy">Google</a>, <a href="https://tube.futuretic.fr/about/instance">Futuretic / La Labomedia</a> et <a href="https://arweave.org/privacy-policy">Arweave</a>.</p>
<p>Le formulaire de contact transmet à FormSubmit votre nom, votre adresse électronique, votre organisation si renseignée, votre message et votre acceptation, pour les acheminer par courriel à l’éditeur. FormSubmit indique conserver les soumissions pendant 30 jours et peut utiliser un dispositif antispam (notamment Google reCAPTCHA). Voir ses <a href="https://formsubmit.co/privacy.pdf">conditions et politique de confidentialité</a> et sa <a href="https://formsubmit.co/documentation">documentation</a>. Vous pouvez préférer le lien de courriel direct, sans passer par FormSubmit. Les garanties contractuelles et les éventuels transferts internationaux du prestataire restent à confirmer avant publication.</p>
<p>Si vous contactez l’éditeur par courriel, votre adresse et votre message servent à répondre à votre demande (intérêt légitime à gérer les échanges). Les informations ne sont pas cédées à des fins commerciales. Elles sont conservées le temps nécessaire au traitement de l’échange et, le cas échéant, aux obligations ou à la conservation légitime des correspondances professionnelles.</p>
<p>Vous pouvez demander l’accès, la rectification, l’effacement, la limitation ou, selon le traitement, vous opposer ou exercer la portabilité auprès de l’adresse ci-dessus. Vous pouvez également saisir la <a href="https://www.cnil.fr/fr/plaintes">CNIL</a>. Les fournisseurs tiers gèrent leurs propres traitements et peuvent opérer hors de l’EEE ; leurs notices précisent leurs pratiques et vos recours.</p>
<h2>Propriété intellectuelle</h2><p>Le code est diffusé selon la <a href="LICENSE">licence GPL</a> du dépôt. Cette licence ne s’étend pas automatiquement à la thèse, aux publications, images, enregistrements, marques ou œuvres de tiers. Les droits restent ceux de leurs auteurs ou titulaires ; les licences propres aux documents et ressources s’appliquent. <a href="assets/vendor/SOURCES.md">Crédits des bibliothèques et polices locales</a>. Le sigle Made by Ethereum est un clin d’œil graphique : il ne constitue pas une attestation technique d’hébergement sur Ethereum.</p>"""
EN = """<h2>Publisher and contact</h2><p>Maël Rolland, personal, non-commercial academic website. Editorial responsibility: Maël Rolland. Contact: <a href="mailto:mael.rolland@protonmail.com">mael.rolland@protonmail.com</a>.</p>
<h2>Hosting</h2><p>For the GitHub Pages version: GitHub, Inc., 88 Colin P. Kelly Jr. St., San Francisco, CA 94107, United States; GitHub B.V., Prins Bernhardplein 200, 1097 JB Amsterdam, Netherlands. <a href="https://github.com/contact">GitHub contact</a> · <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">Privacy statement</a>. GitHub states that it <a href="https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages#data-collection">logs visitors’ IP addresses for security</a>, whether or not they are signed in to GitHub.</p>
<p>IPFS publication is planned through <a href="https://kura.samourai.app/">Kura</a>, a project of Samouraï Coop, 149 avenue du Maine, 75014 Paris, SIRET 83048510800021 (<a href="https://www.samourai.world/legal/">cooperative legal notice</a>). Actual hosting and the gateway’s logging practices will need to be identified when publication takes place. The planned publication does not mean this version is already hosted by Kura.</p>
<h2>Data and trackers</h2><p>The static pages do not contain advertising or audience analytics added by the publisher. Fonts and required libraries are served locally. Theme preferences and annotations created in the thesis reader may be stored locally in the browser; they remain on your device unless you choose to export them. You can erase them in your browser settings. External links only open the third-party site if you follow them.</p>
<p>External YouTube, PeerTube and Arweave content loads only after express permission for each individual player. Loading transfers connection information to the providers, which may use trackers for operation, analytics or personalisation. Declining leaves the rest of the site accessible. Withdraw permission using the button or close the player; this stops loading here but does not erase data already received by the third party. Choices are not remembered across pages. See <a href="https://policies.google.com/privacy">Google</a>, <a href="https://tube.futuretic.fr/about/instance">Futuretic / La Labomedia</a> and <a href="https://arweave.org/privacy-policy">Arweave</a>.</p>
<p>The contact form sends your name, email address, organisation if supplied, message and consent field to FormSubmit for delivery by email to the publisher. FormSubmit states that it retains submissions for 30 days and may use spam protection (including Google reCAPTCHA). See its <a href="https://formsubmit.co/privacy.pdf">terms and privacy policy</a> and <a href="https://formsubmit.co/documentation">documentation</a>. You may instead use the direct email link without using FormSubmit. Contractual safeguards and any international transfers remain to be confirmed before publication.</p>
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
