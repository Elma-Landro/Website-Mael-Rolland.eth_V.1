# Consultation V2 — périmètre élargi, 1 janvier 2027

**Candidat à relire avant publication, suite à la demande de Maël d’avancer sur V2.** La v115 canonique reste strictement inchangée. La proposition initiale (450 fiches) figure intégralement ci-dessous comme historique, et non comme état courant.

Nouvelle projection : **535 fiches, 2 493 liens, 25 anciennes ancres compatibles**, 131 171 octets pour l’index. Dont :
- 66 relations relues : 44 relations historiques précédemment relues avec des pages imprimées explicites : rôles publics Awemany/Corallo, destinataires et affiliations dans le contexte 2018, acteurs de la remise en ordre Ethereum, acteurs et arènes du scaling, repères vers les sections. Depuis l’audit des cinq parcours d’ouverture, 22 relations supplémentaires (concepts, cas, exemplification ou plan) disposent de renvois aux pages exactes. Sur les 25 connexions initialement dessinées sur ordinateur, 18 sont maintenant relues (une seule l’était auparavant) ; les sept cartes restantes sont des raccourcis sans trait de connexion ni relation affirmée. Les connexions provisoires dans les autres vues sont en pointillés. Les affiliations ne sont pas déclarées actuelles. Les relations orientées relues conservent le sens canonique. Les autres liens sont provisoires, pas une validation scientifique ni une preuve.
- 16 personnes publiques, 36 événements, organisations, groupes et repères relus, 32 mentions auteur–année localisées (sans lien d’attribution et **sans prétendre identifier l'édition bibliographique exacte**), 112 marqueurs de PDF sans citations. Le catalogue réunit ces fiches ; la page imprimée ouvre le PDF déposé.
- 118 localisations uniques sur une page admissibles selon l’audit de Mnémosyne (cinq modes d’extraction, cinq cas multi-pages/ambigus et un cas sur deux pages écartés). 112 sont effectivement reliées à une fiche visible ; la localisation ne valide ni le propos ni l’attribution de la fiche brute.
- Les nouveaux acteurs, mentions bibliographiques et repères qui n'étaient pas visibles dans le premier périmètre n'héritent pas automatiquement de toutes les relations v115 : uniquement les relations relues et explicitement inscrites dans le registre. Correction Pieters : candidat séparé, **non appliqué à la v115**, aucune entrée bibliographique inventée. Les deux affiliations aux Big Blockers (Concept au lieu de groupe) restent exclues ; la conférence montréalaise documente les mentions d'acteurs sans les requalifier. SegWit 1er août n'est pas publié comme date d'activation, et BIP-148 n’est pas attribué automatiquement sur le seul passage UASF. Les libellés OP_RETURN, NY Agreement et PR 9049 ont été neutralisés dans cette vue, sans modification canonique.
- 1 758 fiches et 17 718 relations canoniques absentes de la projection. 42 + 92 exclusions historiques, 643 relations non émises selon la politique lorsque les deux extrémités sont présentes, 22 regroupements. La consultation n'est pas une copie de la base ni un péage. L'atelier brut reste réservé à un artefact local explicitement privé et authentifié ; aucun brut dans la vitrine, pas même une référence de chemin dans son JS. Aucun effacement de l'historique déjà public.

Sources et reproduction : `workshop/decisions/traces/2027-01-01-consultation-public-review.json` et `2027-01-01-consultation-page-locators.json`, épinglées au SHA du PDF et du graphe ; seules les positions, identifiants, libellés publics et pages sont repris. Contrôle du graphe et des octets livrés : `python3 tests/check_vitrine_graph_projection.py --public /chemin/artefact`, puis `node scripts/check_graph_consultation.mjs /chemin/artefact`. Les notes de parcours sont des repères éditoriaux, non des citations. Le lecteur français déposé et le graphe canonique restent distincts. Aucune fusion ou publication par le préparateur.

---

## Historique : première proposition à 450 fiches


**Proposition de périmètre, pas arbitrage scientifique ou bon à publier.** Cette branche reprend les cinq portes d'entrée, notes de navigation et géométries de la V2 du 28 décembre. Les documents originaux de cette V2 sont repris **intacts** et décrivent cette ancienne proposition, non le paquet ci-dessous. La nouvelle politique de diffusion est réversible; les données de référence, traces et scripts antérieurs ne sont pas modifiés. Toute extension de périmètre implique une revue par Maël.

## 1. Pourquoi une projection distincte ?

La v115 contient 2 293 entités et 20 211 relations, dont une extrémité tronquée déjà signalée. Une vue qui masque les descriptions ou les relations à l'affichage mais qui livre le JSON entier, les ancres textuelles et les cartes de sections n'en réduit pas les octets publics. La proposition livre une projection distincte. Un navigateur peut toujours récupérer les octets qu'il reçoit; l'accès à la projection **n'est pas** un dispositif de péage ni de confidentialité. L'historique déjà publié dans GitHub/IPFS, les forks ou caches, ne se rétracte pas avec ce build.

- Pas de descriptions, d'attributs, de noms de sources d'enquête, de métadonnées d'entretien ou de texte de fiche-citation brute exportés par la projection.
- Exclure par défaut les entités de personnes, entretiens/sources, références, corpus et autres types qui ne figurent pas dans la liste positive. Les références bibliographiques et extraits d'entretien publiés dans **la thèse** restent accessibles; cette limitation concerne le **graphe**.
- Conserver les noms appartenant aux types positivement listés et localisés textuellement (normalisation) dans le PDF français déposé, plus une liste explicite des identifiants des parcours V2 déjà proposés (sous condition de type). La présence du libellé dans ce texte ne valide ni le type ni les liens, ni l'absence de toute information sensible; l'autorisation de diffuser ces noms est encore à relire.
- 92 repères de page génériques de la première passe automatique sont accessibles depuis les fiches retenues. Un PDF imprimé est localisé, pas une citation exacte ni une preuve. Les autres citations ne sont pas exposées. Les relations à ces repères sont **neutres et non orientées** (« rapprochement documentaire à vérifier »). Les ancres exportées ne contiennent que trois identifiants; 20 anciens liens profonds restent résolubles, mais le lecteur public ne produit pas de nouveaux liens à partir des ancres non publiées.
- 42 entrées de la trace du 28 décembre (41 candidates plus 1 relation sans origine) sont retenues hors projection via triplet stable ou ID confirmé. Une trace séparée du 1er janvier retient hors projection 92 entrées supplémentaires : 15 observations Argos/Minos de chronologie, causalité, attribution ou qualification, et 77 liens « appears in section » vers la fiche Concept portant le titre de II.3 (dont 15 visibles avant ce contrôle). Ce dernier problème est une incohérence de qualification documentaire à vérifier, pas une déclaration que les mentions sont toutes fausses.
- Au-delà des deux traces, avechold par famille les prédicats causaux, chronologiques et probatoires non revus. Ne pas prendre l'absence d'une ligne de la trace comme preuve. Les liens de repères conservés sont convertis en navigation documentaire neutre, doublons fusionnés dans cette projection seulement. Aucun lien canonique n'est modifié. Les autres libellés de travail restent des propositions explicitement non validées et sont affichés sans flèche causale. Les notes textuelles des parcours V2 sont identifiées comme propositions éditoriales et renvoient à leur contexte dans le PDF.
- 22 paires auparavant privilégiées par la V2 ne sont plus dessinées du fait des exclusions. Elles restent des raccourcis de lecture **hors dessin**, clairement étiquetés « sans relation affirmée »; les nouveaux voisins dessinés sont exclusivement des liens retenus. Les cinq portes restent utilisables. Aucun lien inventé.

## 2. Périmètre provisoire et possibilité de l'étendre

Mesures de la v115, SHA-256 `eac0d62a7c0b0ced2672b20c83317335a1d0670dd9295e1dac53a88d1fd4de43`, PDF déposé SHA-256 `563f2c58aec4980983279ab7d37ab2f427c5d3e4abc0d156466a9365a0e46652`. La reprise n'anticipe pas le nouveau registre de Mnémosyne ; passer son index de pages revu à `project(..., located, ...)` après examen. Même un repère de page fiable ne débloque pas de transcription ni de qualification scientifique automatiquement.

| Catégorie | v115 | Projection proposée |
|---|---:|---:|
| Fiches | 2 293 | 450 (358 noms, 92 repères PDF) |
| Relations | 20 211 | 2 411 (provisoires, dont 409 repères neutres) |
| Liens profonds hérités | 120 | 20 compatibles |
| Reference | 733 | 0 |
| Concept | 392 | 161 |
| Person | 165 | 0 par défaut |
| PrimarySource | 71 | 0 |
| InfrastructureEvent | 164 | 4 |
| CrisisEvent | 55 | 7 |
| ThesisSection | 83 | 38 |
| SourceQuote | 245 | 92 repères génériques, zéro transcription |

**1 843 fiches et 17 800 relations non livrées ne sont pas des erreurs établies**, mais l'effet d'un périmètre strict et des dépendances. 174 relations ayant leurs deux extrémités visibles sont exclues par le filtre de familles, après les traces; 25 entrées sont regroupées dans la projection. Une publication scientifique utile devra arbitrer l'élargissement, en premier lieu la chronologie (beaucoup de libellés synthétiques non localisables mot à mot dans le PDF), les crises, les arènes et les acteurs publics. Il ne faut pas « assouplir » le test de chaîne et exposer automatiquement des noms, biographies ou commentaires issus d'entretiens.

Exemple de proposition d'élargissement **inactive par défaut** : Awemany, pseudonyme public déjà attesté p. 224–225, 233–234, et fiche de parcours « résolution CVE-2018-17144 ». La fonction de projection accepte uniquement cet ID explicite pour l'option test; la décision humaine n'est pas prise et la CLI de construction ne l'active pas. Avec cet exemple : 452 fiches, 2 425 relations, sept liens pour le pseudonyme, dont initiation/participation au processus (confirmés par le travail de Thot), aucun lien « a créé » ou « caused crisis » vers la faille. Aucune biographie ou information non corroborée. Cette proposition sert à montrer comment rendre à l'utilisateur une lecture des capacités des acteurs sans livrer toutes les données d'enquête.

## 3. Séparation matérielle

`scripts/build_vitrine.py` produit le paquet public par défaut. Cela n'inclut ni JSON canonique, ni cartes de section/ancres brutes, ni scénarios avancés ou page atelier. Les anciens liens et métadonnées machines vers ces données sont supprimés. La lecture FR/EN, le sommaire, les notes et les PDF restent accessibles; le panneau contextuel du lecteur est remplacé par une explication et un accès à la consultation. Même en cas de requête `?panelLab=1`, aucune donnée brute n'est requise. L'atelier contextuel et les annotations de travail sont réservés au paquet privé explicite.

Le drapeau `--owner-graph` est refusé pour un paquet public. L'option `--private-preview --owner-graph` permet un **paquet local pour une revue dans un hébergement authentifié exclusivement propriétaire**. Ce drapeau, pas plus que noindex/robots.txt, n'est une protection d'accès. Ne jamais déposer cet artefact sur Pages/IPFS ni l'envoyer sur un hébergement partagé non vérifié. Le paquet privé standard **sans** cette option ne contient pas non plus de données brutes. La projection utilise le même index sûr localement ou sur un serveur, sans fallback vers le fichier brut. Le mode offline public embarque exclusivement les Markdown déjà livrés, pas d'ancres/cache de graphe canonique.

## 4. Recette et intégration

Prérequis de construction : Python, Node (contrôles) et Poppler `pdftotext` pour la vérification des noms dans le texte déposé; le build échoue fermé si le PDF ou le graphe changent d'empreinte.

```sh
python3 -B scripts/build_vitrine.py ../consult-public --small-icons
python3 -B scripts/build_vitrine.py ../consult-priv-review --private-preview --small-icons
python3 -B scripts/build_vitrine.py ../consult-public-offline --offline
python3 -B scripts/build_vitrine.py ../consult-owner --private-preview --owner-graph --offline
python3 -B tests/check_vitrine_graph_projection.py --public ../consult-public --public ../consult-priv-review --public ../consult-public-offline --owner ../consult-owner
node scripts/check_graph_consultation.mjs ../consult-public
node scripts/check_graph_consultation.mjs ../consult-owner
python3 -B tests/check_vitrine_discovery.py ../consult-public ../consult-priv-review --http
(cd ../consult-public && sha256sum -c SHA256SUMS)
```

Le contrôle lit les octets réellement livrés, vérifie le manifeste et les triplets/repères; 450 fiches dans deux géométries, liens internes PDF/lecture, cinq portes d'entrée, recherche de cas, raccourcis séparés, absence de relation de preuve brute. CI ne déploie ni n'exporte les paquets. Les contrôles Node sont des essais fonctionnels de rendu pur, pas une mesure du temps réseau ou une recette visuelle sur smartphone. Celle-ci reste à faire via un navigateur dans l'aperçu strictement authentifié. La revue finale du texte français, des données de travail et de la politique éditoriale reste une condition de publication. En intégration, préserver la version de lecteur FR issue du PDF déposé, les CV, la chaîne de génération de mentions légales et de découverte. Ne pas fusionner à la place de Maël.
