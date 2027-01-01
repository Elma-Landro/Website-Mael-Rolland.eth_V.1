# Carnet bilingue — source de l'édition miroir

Première publication : [Samouraï Coop](https://www.samourai.world/fr/about/mael-rolland/), auteur Maël Rolland. Ce dossier contient uniquement les sources sélectionnées de cinq billets dont la première publication remonte à plus d'un mois, en FR et EN ; l'annonce institutionnelle du 5 novembre 2025 et le billet Bauwens restent des liens vers la publication première. Le corps éditorial est celui du prototype privé vérifié : pas de réécriture ni de contenu Wix brut. Les liens de provenance et les crédits sont conservés.

## Décisions éditoriales et droits

- Une image créditée à Maël Rolland et ChatGPT, « L'incrédulité », inspirée du Caravage (1603), est incluse avec sa vignette. Les autres illustrations historiques ont été retrouvées et sont conservées dans l'archive privée, mais l'absence de crédit/droit de reproduction confirmé conduit à ne pas les republier sans vérification. Les textes concernés contiennent un lien et la description de l'illustration vers leur original ; l'index utilise un cartouche Samouraï Coop.
- Bauwens reste en lien direct vers Samouraï : première publication le 4 décembre 2026 ; première date d'éligibilité **4 janvier 2027, heure de Paris**. La date ne déclenche ni une publication ni une insertion automatique des fichiers. Les textes, le Markdown et l'illustration LinkedIn ne figurent **pas** dans cette branche. Après l'échéance et décision explicite de l'auteur, on peut intégrer les sources déjà sauvegardées en privé et mettre `mirror_source: true`. L'annonce institutionnelle reste toujours un lien vers le collectif.
- Les billets et les illustrations ne sont pas automatiquement placés sous la licence GPL du logiciel de la vitrine. Droits de publication et de reproduction réservés aux titulaires respectifs, conformément aux mentions légales.

## Construction

Le catalogue `catalog.json` contient les titres, dates **initiales**, liens originaux et résumés bilingues, les autorisations éditoriales `mirror_source` et les noms d'illustrations explicitement retenues. Il n'est pas publié. Le constructeur `scripts/build_carnet.py`, intégré au constructeur de la vitrine après découverte et avant le manifeste, utilise la date de Paris, ne copie que les deux pages HTML et Markdown d'un billet explicitement sélectionné et éligible, et ajoute seulement les ressources permises. Les sorties privées ne contiennent aucun index machine. Les sorties publiques recensent uniquement les miroirs réellement présents dans le sitemap et `llms.txt`. Aucune action réseau ni publication.

Le contrôle `tests/check_carnet_release.py` vérifie réellement les fichiers et liens (y compris les fichiers absents), les deux dates de part et d'autre du 4 janvier 2027 et le fait que la date seule ne déclenche aucune publication. Les fixtures d'essai sont synthétiques par défaut ; le contrôle a également été rejoué en privé avec les fichiers exacts du prototype V13 (hors dépôt).
