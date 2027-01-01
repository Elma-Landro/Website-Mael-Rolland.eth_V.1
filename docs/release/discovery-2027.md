# Découverte de la vitrine 2027

## Ce que fournit le paquet

- Pages HTML françaises et anglaises avec URL canonique publique, langues réciproques (pages distinctes), descriptions et métadonnées robots. Les deux accueils identifient la même personne. Le lecteur bilingue présente aussi un accès direct aux fichiers Markdown, sans nécessiter JavaScript.
- `robots.txt` permet l'exploration du contenu public ; `sitemap.xml` contient les pages HTML réellement incluses dans le paquet, hors réponses 404, et une sélection explicite de textes publics de thèse (PDF originaux/anglais, index et chapitres Markdown). Les URL sont absolues et correspondent à `--base-url`. Les variantes linguistiques se citent elles-mêmes et réciproquement.
- `llms.txt` est un index de recherche/citation en liens relatifs, sans dépendance de JavaScript, sans dossier administratif ni justificatif non public. Il ne garantit pas la prise en charge par un agent et ne crée aucune licence de réutilisation, reproduction ou entraînement.
- Les liens de navigation et ressources restent relatifs ; un miroir placé dans un sous-chemin (par exemple une passerelle IPFS avec CID) n'a pas besoin d'une constante de CID dans le code. L'URL canonique publique ne doit changer que lorsque le nouveau domaine est stable et réellement disponible.

## Production et aperçu privé

Construire un paquet de production dans un dossier neuf :

    python3 scripts/build_vitrine.py ../vitrine-public --small-icons

Le défaut est la vitrine GitHub Pages existante. `--base-url` désigne la base canonique publique choisie pour les métadonnées et le sitemap, non une adresse de travail temporaire.

Pour un aperçu réservé à son propriétaire :

    python3 scripts/build_vitrine.py ../vitrine-prive --private-preview --small-icons

Le drapeau est également activé automatiquement pour une base `*.chatgpt.site`, ou si une adresse réelle d’aperçu est fournie via `--preview-url https://...chatgpt.site` (même en conservant la base canonique publique). Si l’adresse d’hébergement n’est pas connue au moment du build, fournir impérativement `--private-preview`. L'aperçu omet les fichiers sitemap et llms.txt ainsi que leurs liens, supprime les métadonnées canoniques/alternates et d'identité structurée, conserve les liens de lecture et ajoute des balises noindex/noarchive sur toutes les pages HTML et un robots.txt interdisant le crawl. Ces balises sont une précaution ; seul le contrôle d'accès de l'hébergement protège réellement l'aperçu. Un robots.txt bloquant le crawl empêche également les robots de lire noindex ; une URL d’aperçu publiquement accessible et divulguée pourrait donc encore apparaître sans contenu dans un index. Ne jamais rendre l’aperçu accessible publiquement pour tester le SEO. Ne jamais publier un paquet de travail privé sur IPFS.

## Limites d'hébergement et constat au 1er janvier 2027

- Le site GitHub Pages actuel sert la page `sitemap.xml` (HTTP 200) avec 28 entrées utilisant l'ancienne passerelle `mael-rolland.eth.limo`, qui renvoie 404 lors du contrôle. La branche de préparation, destinée au futur paquet public, retient GitHub Pages.
- Les fichiers `robots.txt` et `llms.txt` du site actuel ainsi que `https://elma-landro.github.io/robots.txt` renvoient 404. Le robots.txt d'un site projet placé dans un sous-dossier **n'est pas** le robots.txt autoritatif pour l'origine `elma-landro.github.io`. Les moteurs consultent le fichier à la racine du domaine/protocole. La présente correction fournit le fichier dans le paquet, sans écrire dans un autre dépôt : sa prise en compte à la racine d'un éventuel domaine dédié dépend du futur hébergement. Le sitemap et les métabalises des pages restent exploitables.
- L'index Markdown de la thèse est accessible sur l'ancien site GitHub Pages (HTTP 200, text/markdown), y compris avec des en-têtes User-Agent simulant des agents de recherche. Ces réponses ne prouvent ni un crawl effectif, ni une indexation, ni une autorisation de réutilisation.
- Les conditions du fichier llms.txt ne remplacent pas le droit applicable. Pour les citations, le manuscrit français déposé reste le texte de référence, et le graphe reste une donnée de recherche à confronter à ce texte.

Documentation : [robots.txt — Google Search Central](https://developers.google.com/crawling/docs/robots-txt/create-robots-txt), [variantes linguistiques et sitemap](https://developers.google.com/search/docs/specialty/international/localized-versions), [proposition llms.txt](https://llmstxt.org/).

## Contrôles de l'assemblage

    python3 tests/check_vitrine_discovery.py ../vitrine-public ../vitrine-prive --http

Ce test vérifie les URL publiques, les alternates, les liens locaux de llms.txt, les balises noindex et l'absence d'indexes en aperçu privé ; l'option HTTP utilise un serveur local avec un sous-chemin de type IPFS, sans diffusion. Les URL présentes dans le sitemap sont dérivées des fichiers effectivement sélectionnés ; la version statique du sitemap inclut aussi les textes de thèse sélectionnés. L’assemblage est effectué dans un dossier temporaire voisin, puis renommé seulement après vérification et calcul des sommes de contrôle. En cas d’échec, aucun dossier de livraison incomplet ne bloque une relance. Les mentions légales bilingues, si ajoutées à l'assemblage, doivent y figurer après génération.
