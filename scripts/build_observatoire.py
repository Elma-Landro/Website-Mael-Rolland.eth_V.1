#!/usr/bin/env python3
"""Regenerate the two public, static selections. Never publish the workshop CSV.

Run from any directory: python scripts/build_observatoire.py [--check]
Only explicitly reviewed entries can leave the workshop. The dates retain the
precision of v3-5. Page numbers refer to the printed thesis, not the PDF view.
"""
import argparse
import csv
from collections import Counter
from hashlib import sha256
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "docs/research/catalogue-evenements/catalogue-evenements-v3-5.csv"
PDF = Path("assets/pdf/ROLLAND_Mael_These_Complete.pdf")

# Index, printed page, short labels and editorial paraphrases in both languages.
# Never interpolate 'intitule', 'source', 'notes' or analytical fields.
ENTRIES = (
    ("E002", 59,
     "Un texte avant le logiciel",
     "Sous le pseudonyme de Satoshi Nakamoto, l’auteur du livre blanc de Bitcoin diffuse sa proposition sur la liste Cryptography.",
     "A paper before the software",
     "Writing as Satoshi Nakamoto, the author of the Bitcoin white paper circulates the proposal on the Cryptography mailing list."),
    ("E006", 89,
     "Dix bitcoins pour Hal Finney",
     "La première transaction entre Nakamoto et le cryptographe Hal Finney porte sur 10 BTC.",
     "Ten bitcoins for Hal Finney",
     "The first transaction between Nakamoto and cryptographer Hal Finney transfers 10 BTC."),
    ("E007", 91,
     "Un échange de bitcoins contre des dollars",
     "Martti Malmi vend 5 050 BTC à NewLibertyStandard. Les 5,02 dollars qui lui reviennent passent par PayPal.",
     "A trade for dollars",
     "Martti Malmi sells 5,050 BTC to NewLibertyStandard. He receives the US$5.02 payment through PayPal."),
    ("E012", 91,
     "Une bourse pour coter le bitcoin",
     "Bitcoinmarket.com ouvre ses portes. Pour offrir un marché en dollars, la bourse s’appuie sur PayPal.",
     "An exchange for quoting bitcoin prices",
     "Bitcoinmarket.com opens. The exchange relies on PayPal to offer a market in US dollars."),
    ("E013", 91,
     "Qui paie les deux pizzas ?",
     "Laszlo Hanyecz verse 10 000 BTC à un intermédiaire. C’est celui-ci qui règle le pizzaiolo en dollars.",
     "Who pays for the two pizzas?",
     "Laszlo Hanyecz sends 10,000 BTC to an intermediary who pays the pizza maker in dollars."),
    ("E014", 91,
     "Des bitcoins pour les visiteurs",
     "Pour toucher de nouveaux usagers, Gavin Andresen annonce le lancement d’un site qui distribue gratuitement 5 BTC par visite.",
     "Bitcoins for visitors",
     "To reach new users, Gavin Andresen announces a website that gives away 5 BTC per visit."),
    ("E015", 247,
     "Un bloc étrange",
     "Un message sur Bitcointalk attire l’attention sur une émission de bitcoins en surnombre. Nakamoto et les premiers développeurs interviennent.",
     "An unusual block",
     "A post on Bitcointalk draws attention to the creation of excess bitcoins. Nakamoto and the first developers intervene."),
    ("E016", 105,
     "Se regrouper pour miner",
     "Slush propose aux mineurs de mettre en commun leur puissance de calcul. La première coopérative de minage, Slush Pool, suscite des désaccords.",
     "Pooling computing power",
     "Slush proposes that miners pool their computing power. The first mining pool, Slush Pool, divides opinion."),
    ("E027", 91,
     "Le retrait de PayPal",
     "Après une série de transactions frauduleuses, Bitcoinmarket.com retire PayPal des moyens de règlement proposés.",
     "PayPal leaves the payment menu",
     "After a series of fraudulent transactions, Bitcoinmarket.com removes PayPal as a payment option."),
    ("E028", 92,
     "WikiLeaks accepte le bitcoin",
     "L’annonce donne une visibilité nouvelle à un usage que Nakamoto, craignant une croissance trop rapide du réseau, avait tenté de décourager.",
     "WikiLeaks accepts bitcoin",
     "The announcement draws attention to a use that Nakamoto had discouraged for fear that the network would grow too fast."),
    ("E056", 127,
     "Acheter des ethers avant le lancement",
     "La prévente d’Ethereum ouvre pour 42 jours. Les participants versent des bitcoins pour acheter des ethers qui restent à émettre.",
     "Buying ether before launch",
     "The Ethereum presale opens for 42 days. Participants pay in bitcoin for ether that has yet to be issued."),
    ("E061", 128,
     "Le dernier réseau d’essai",
     "Avec Olympic, les développeurs d’Ethereum en sont à la neuvième version du réseau de test avant le lancement.",
     "The final test network",
     "Olympic is the Ethereum developers’ ninth test network before launch."),
    ("E064", 299,
     "Un appel au moratoire",
     "Des chercheurs pointent des problèmes dans les mécanismes de vote de The DAO. Ils proposent de suspendre l’examen des propositions jusqu’à leur correction.",
     "A call for a moratorium",
     "Researchers identify problems with voting in The DAO. They call for a pause on proposals until a revised version is in place."),
    ("E065", 301,
     "L’attaque de The DAO",
     "L’attaque met en jeu un dispositif conçu pour protéger les investisseurs contre les décisions d’une majorité.",
     "The attack on The DAO",
     "The attack involves a mechanism designed to protect investors from decisions made by a majority."),
    ("E066", 324,
     "Un nom avant la bifurcation",
     "Avant la bifurcation d’Ethereum, une personne restée anonyme ouvre sur GitHub un dépôt nommé Ethereum Classic.",
     "A name before the fork",
     "Before Ethereum forks, an anonymous contributor creates a GitHub repository called Ethereum Classic."),
    ("E068", 325,
     "Une unité à distinguer de l’ETH",
     "Les partisans d’Ethereum Classic adoptent le sigle ETC pour désigner l’unité de compte de la chaîne minoritaire.",
     "A symbol distinct from ETH",
     "Supporters of Ethereum Classic adopt the ticker ETC for the minority chain’s unit of account."),
    ("E069", 231,
     "Accélérer la vérification des blocs",
     "Matt Corallo propose une modification de Bitcoin Core. La thèse suit le parcours de cette proposition, la PR 9049, pour reconstituer la genèse de la crise de 2018.",
     "Speeding up block verification",
     "Matt Corallo proposes a change to Bitcoin Core. The thesis traces the adoption of this proposal, PR 9049, to reconstruct the origins of the 2018 crisis."),
    ("E077", 224,
     "Une alerte en petit comité",
     "Un développeur de Bitcoin Cash signale à un cercle restreint une faille qui menace les règles du monnayage de Bitcoin. La vulnérabilité CVE-2018-17144 ne sera pas exploitée sur Bitcoin.",
     "A warning to a small group",
     "A Bitcoin Cash developer privately reports a flaw that threatens Bitcoin’s rules of issuance. The vulnerability, CVE-2018-17144, goes unexploited on Bitcoin."),
)
MONTHS = {
    "fr": "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split(),
    "en": "January February March April May June July August September October November December".split(),
}


def sources():
    for path, digest in (
        (CSV, "f9f97799b6143ea0d50fc84734b0ecacae696c12eb559a72f2c96447b9773f1c"),
        (ROOT / PDF, "563f2c58aec4980983279ab7d37ab2f427c5d3e4abc0d156466a9365a0e46652"),
    ):
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"{path.name} changed. Review the selection and pagination before updating the snapshot.")
    with CSV.open(encoding="utf-8-sig", newline="") as f:
        catalogue = list(csv.DictReader(f, delimiter=";"))
    validated = {r["id"]: r for r in catalogue if r["statut_ligne"] == "validee"}
    ids = [row[0] for row in ENTRIES]
    if len(set(ids)) != len(ids) or set(ids) - validated.keys():
        raise ValueError("Each item must occur only once and have a validated source.")
    rows = [validated[k] for k in ids]
    if [r["date"] for r in rows] != sorted(r["date"] for r in rows):
        raise ValueError("Keep the selection in date order.")
    return rows, len(validated), len(catalogue)


def date_label(value, lang):
    year, month, *days = value.split("-")
    return (f"{int(days[0])} " if days else "") + MONTHS[lang][int(month)-1] + " " + year


def render(lang):
    def tr(fr, en):
        return fr if lang == "fr" else en

    rows, validated, total = sources()
    suffix = tr("-fr", "")
    counts = Counter(r["systeme"] for r in rows)
    cards = []
    for row, (idx, page, title_fr, body_fr, title_en, body_en) in zip(rows, ENTRIES):
        when, system = row["date"], row["systeme"]
        chapter = "I" if page < 150 else "III"
        chapter_label = tr("Chapitre", "Chapter") + f" {chapter} · p. {page}"
        extra = ('\n          <a href="https://bitcointalk.org/index.php?topic=183.0">' + tr("Annonce originale · 5 BTC ↗", "Original announcement · 5 BTC ↗") + '</a>') if idx == "E014" else ""
        cards.append(f'''      <li id="{idx}" data-system="{system}">
        <div class="obs-date"><time datetime="{when}">{date_label(when, lang)}</time><span>{system.title()}</span></div>
        <div class="obs-caption">
          <h2>{escape(tr(title_fr, title_en))}</h2>
          <p>{escape(tr(body_fr, body_en))}</p>
          <a href="{PDF.as_posix()}#page={page + 1}" hreflang="fr">{chapter_label} ↗</a>{extra}
        </div>
      </li>''')
    heading = tr("Observatoire", "Observatory")
    teaser = tr("Comment les usages, les marchés et les crises ont-ils façonné Bitcoin et Ethereum ?",
                "How did users, markets and crises shape Bitcoin and Ethereum?")
    intro = tr(f"Le catalogue de travail v3-5 compte {total} entrées, dont {validated} anciennement validées. Cet aperçu en retient {len(rows)} pour suivre la formation des marchés, les usages du bitcoin et deux crises étudiées dans la thèse.",
               f"The working catalogue v3-5 contains {total} entries, of which {validated} were previously validated. This selection of {len(rows)} traces the emergence of markets, uses of bitcoin and two crises examined in the thesis.")
    note = tr("Cette sélection ne permet pas de comparer la fréquence des crises. Les dates conservent la précision du catalogue. Chaque lien ouvre le PDF français à la page indiquée dans la thèse.",
              "The selection cannot be used to compare how often crises occur. Dates retain the precision of the catalogue. Links open the original French PDF at the cited page.")
    return f'''<!doctype html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{heading} · Bitcoin &amp; Ethereum | Maël Rolland</title>
  <meta name="description" content="{teaser} {tr("Repères tirés de la thèse de Maël Rolland.", "A selection from Maël Rolland’s doctoral thesis.")}">
  <link rel="icon" href="favicon_32x32.png">
  <link rel="stylesheet" href="style.css">
  <link rel="stylesheet" href="observatoire.css">
  <script defer src="observatoire.js"></script>
</head>
<body class="obs">
  <button type="button" class="theme-toggle" hidden>
    <img alt="" src="assets/icons/Moon.jpg">
    <span>{tr("Sombre", "Dark")}</span>
  </button>
  <nav class="language-switcher" aria-label="{tr("Langue", "Language")}">
    <a lang="en" href="observatoire.html" hreflang="en"{tr("", ' aria-current="page"')}>🇬🇧 English</a> |
    <a lang="fr" href="observatoire-fr.html" hreflang="fr"{tr(' aria-current="page"', "")}>🇫🇷 Français</a>
  </nav>
  <main class="container">
    <header>
      <h1>{heading}</h1>
      <p class="obs-period">Bitcoin · Ethereum &nbsp; / &nbsp; 2008–2018</p>
      <p class="obs-question">{teaser}</p>
      <p>{intro}</p>
      <p><a href="observatoire-recherche.html" hreflang="fr">{tr("Explorer la matrice des huit domaines · travail en cours", "Explore the eight-domain matrix · French work in progress")}</a></p>
      <details>
        <summary>{tr("À propos du catalogue v3-5", "About catalogue v3-5")}</summary>
        <p>{note}</p>
      </details>
    </header>
    <div class="obs-filter" hidden>
      <div role="group" aria-label="{tr("Filtrer par réseau", "Filter by network")}">
        <button type="button" data-filter="all" aria-pressed="true">{tr("Tout", "All")} ({len(rows)})</button>
        <button type="button" data-filter="bitcoin" aria-pressed="false">Bitcoin ({counts["bitcoin"]})</button>
        <button type="button" data-filter="ethereum" aria-pressed="false">Ethereum ({counts["ethereum"]})</button>
      </div>
      <span class="obs-count" role="status"></span>
    </div>
    <ol class="obs-events">
{chr(10).join(cards)}
    </ol>
    <nav class="back-link" aria-label="{tr("Poursuivre la lecture", "Further reading")}">
      <a href="crisis{suffix}.html#dossiers">← {tr("Les deux crises", "The two cases")}</a>
      <a href="these{suffix}.html">{tr("La thèse", "Thesis")}</a>
      <a href="index{suffix}.html">{tr("Accueil", "Home")}</a>
    </nav>
  </main>
  <footer>Maël Rolland · <a href="{tr("plan-du-site", "sitemap")}.html">{tr("Plan du site", "Sitemap")}</a></footer>
</body>
</html>
'''


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true", help="compare generated pages without writing")
    args = cli.parse_args()
    for lang in ("fr", "en"):
        path = ROOT / ("observatoire-fr.html" if lang == "fr" else "observatoire.html")
        content = render(lang).encode("utf-8")
        if args.check:
            if not path.exists() or path.read_bytes() != content:
                raise SystemExit(f"Out of date: {path.name}")
        else:
            path.write_bytes(content)
        print(f"{path.name} · {len(ENTRIES)} entries")
