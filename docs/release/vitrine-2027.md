# Vitrine 2027 · version de travail du 12 décembre 2026

La version publique a fait l’objet d’une seule intervention, le retrait de l’annexe anglaise et le retour à l’original français dans le lecteur (70c6da8). L’historique Git peut conserver des versions plus anciennes. Ce document décrit les propositions de la branche de préparation. Leur intégration et leur diffusion restent à valider par Maël Rolland.

## Parcours à relire

- Les deux accueils conservent leurs neuf entrées, les deux avatars et les thèmes. La page française renvoie aux publications en français. Le bouton TheDyorLab ouvre désormais la présentation de l’activité appliquée dans Collaborer. Les vidéos YouTube ne sont chargées qu’à la demande.
- Parcours et CV propose deux CV de candidature à la qualification 2027, datés de décembre 2026 (CNU 05, V6.6 et CNU 19, V6.9). Les PDF publics omettent le téléphone, une appréciation informelle de la proposition de dossier et le volume précis d’un manuscrit évalué. Le CV court de deux pages est une nouvelle synthèse. Réexaminer la mention du jury prévu le 21 décembre avant la publication de janvier.
- Les cinq pièces restent accessibles aux adresses habituelles. Il s’agit de copies de consultation avec masquage des informations personnelles, des numéros et des signatures manuscrites. Les originaux ne sont pas inclus dans le paquet. Les empreintes identifient ces copies.
- Pourquoi Pepe ? contient une entrée documentaire provisoire et les trois cartes de la série 10. Les répliques des économistes sont parodiques. Les dates correspondent aux émissions sur Counterparty, distinctes des publications au répertoire. Voir la thèse, p. XLVII (vue PDF 430). Le récit d’immersion reste à écrire avec Maël, notamment le partage du travail pour SKIINGPEPE et la réception des cartes.
- Crises conduit aux deux dossiers et à l’Observatoire bilingue. Les 18 repères (12 Bitcoin, 6 Ethereum) sont issus du catalogue v3-4, parmi les 95 lignes au statut « validée » sur 345. Ce choix ne vaut pas validation du catalogue entier. Les deux pages de travail du catalogue restent hors du paquet public.

## Lecture, graphe et preuves

Le PDF de référence de 455 pages est identique à la version récupérée sur [theses.fr](https://theses.fr/2024EHES0127). La conversion Markdown, les fascicules et la traduction de travail ne se substituent pas au texte déposé. Les figures du corps du texte donnent accès à la page correspondante. La révision anglaise du 31 décembre 2026 porte sur le lecteur. Elle s’appuie sur les deux versions françaises (le dépôt et la conversion Markdown) et sur une seconde traduction de travail. Elle rétablit notamment le sens de CM, UCN et IMF, les catégories de Polanyi, la distinction entre immersion et observation et les effectifs du tableau 1. Elle conserve le texte français et ses annexes.

Les cinq fichiers anglais comportaient 102 définitions de notes en double, dont deux vides. Le lecteur de préparation affichait alors 101 renvois vers le français. Après rapprochement avec les notes du Markdown français, les 482 notes anglaises ont chacune un appel et un retour. Cette numérotation locale diffère de celle du manuscrit. Le dispositif de repli vers le français reste actif en cas de nouveau conflit. Ces contrôles ne tiennent pas lieu de relecture linguistique intégrale.

Ni le graphe v115 ni les fichiers d’ancrage, de rattachement et de scénarios n’ont été réécrits. La table de consultation rapproche 99 extraits sur 245 après normalisation du texte du PDF. Ces correspondances, dont 52 sur 120 repères narratifs, localisent du texte. Leur attribution et leur interprétation demandent une relecture. Le lecteur et le graphe écartent les transcriptions non retrouvées dans les fiches. Le jeu de données brut reste un matériau de recherche.

Les 2 293 fiches peuvent être construites. Les scénarios passent par 33 étapes, dont 14 permettent effectivement de révéler des relations. Huit formulations d’accompagnement dans graphe.story-helpers.js sont proposées à la relecture. Le registre de propriétés est régénéré sur les usages effectifs du code de la branche. La propriété controversy passe au statut éditorial car les anciennes classes CSS de la page Pepe étaient prises pour un accès à une propriété. Les scripts tiers sous assets/vendor sont exclus de ce comptage lexical au même titre que node_modules.

## Préparer une diffusion indépendante

Le site reste en HTML, CSS et JavaScript. Pour produire une sélection publique depuis la racine du dépôt, choisir un dossier neuf hors du dépôt. Le script ne met rien en ligne. L’option --small-icons réduit les icônes de navigation dans la copie et nécessite ImageMagick. Sans cette option, seul Python 3.10+ est nécessaire à la préparation.

```sh
python3 scripts/build_vitrine.py ../vitrine-2027 --small-icons
python3 -m http.server 8080 --bind 127.0.0.1 --directory ../vitrine-2027
```

Ouvrir http://127.0.0.1:8080/index-fr.html puis tester aussi l’accueil anglais. L’option --base-url accepte une URL HTTPS pour les métadonnées et le plan XML. Par défaut, elle utilise l’adresse GitHub Pages existante. Les liens internes sont relatifs. L’option --offline ajoute une copie locale des données permettant aussi d’ouvrir directement index-fr.html après décompression. En version web, le lecteur utilise des requêtes HTTP locales et le graphe un module .mjs, à servir avec un type JavaScript. Les scripts et polices sont fournis avec leurs licences. Le formulaire utilise FormSubmit. Les vidéos YouTube, Arweave et les liens vers d’autres sites nécessitent une connexion.

### Vérifications avant diffusion

```sh
node scripts/check_graph_panels.mjs
python3 scripts/check_citation_pages.py
python3 scripts/build_observatoire.py --check
python3 scripts/build_properties_registry.py --check
(cd ../vitrine-2027 && sha256sum -c SHA256SUMS)
```

Le contrôle des pages requiert pdftotext. Vérifier également les deux thèmes, les deux langues, les huit PDF professionnels, le chargement du lecteur, les filtres de l’Observatoire et les liens directs du graphe sur téléphone. Aucun formulaire n’a été envoyé pendant la recette.

La branche de travail n’est pas une source de déploiement. Pour la prochaine publication, privilégier la diffusion du seul répertoire produit, avec une configuration GitHub Pages dédiée à valider. Vérifier en session anonyme les anciennes adresses du CV et de l’annexe, les empreintes des copies et le fonctionnement des fichiers .mjs. Conserver un lien de secours vers la notice de thèse. Le nom ENS et l’hébergement Swarm sont inchangés.
