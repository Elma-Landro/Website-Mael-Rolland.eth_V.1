# GRC-20 v117 — Passe de couverture des chapitres (2 janvier 2027)

Révision de travail du graphe maître v116, à partir du PDF français effectivement déposé. Elle répond à une demande de traiter les chapitres et sous-sections peu représentés, en distinguant manque d'extraction, ancrage erroné et exclusion de la consultation. La densité n'est pas une mesure de complétude scientifique. Les propositions documentaires demeurent un **travail en cours**, et le texte du dépôt n'est ni corrigé ni réécrit.

## Bilan chiffré

- Graphe maître : **2 297 → 2 324 nœuds**, **20 204 → 20 408 relations** (365 ajoutées, 161 retirées), 65 champs révisés dans 40 nœuds existants. Les ID historiques d'entité sont conservés.
- Vue de consultation générale : **547 → 657 nœuds**, **2 534 → 2 775 liens**, **66 → 338 relations relues et paginées**. Les 66 anciennes relations relues subsistent ; les nouvelles sont un contrôle documentaire, pas une validation par l'auteur. Vingt-huit liens auparavant affichés disparaissent après correction canonique. Les 18 relations des scènes d'ouverture demeurent relues et les huit raccourcis ne sont pas présentés comme des relations.
- Titres positionnels du lecteur déposé : **162**, 70 titres appariés par clé canonique et ID ; **41 → 60** de ces titres apparaissent dans la consultation. Les **92** titres sans correspondance exacte restent de couverture inconnue, non de couverture zéro. Quatorze clés canoniques supplémentaires restent à apparier aux titres du dépôt.
- L'Observatoire conserve sa sélection de **213 repères événementiels**, 178 appartenances aux huit domaines, 80 routes réciproques et 90 relations documentaires. Le catalogue de travail v3-6 corrige G112 sans ajouter d'événement à ce sous-ensemble déjà contrôlé ; la vue générale gagne des notions, méthodes et relations, pas 110 événements.

Voisins substantiels distincts de section dans la projection (hors entités structurelles, bibliographiques et personnes) :

| Section | v116 | v117 |
|---|---:|---:|
| I.1.2 | 15 | 37 |
| I.2.2 | 0 | 22 |
| II.3.2 | 21 | 41 |
| III.2.2 | 7 | 24 |
| III.2.3 | 2 | 19 |
| C.2 (introduction) | 0 | 5 |
| Résumé de la conclusion | 0 | 4 |
| Approche infrastructurelle | 0 | 5 |
| Théorie monétaire | 0 | 7 |
| Effort de traduction | 0 | 2 |
| Boucs émissaires | 0 | 2 |

La section-mère C.1 devient navigable grâce à sa hiérarchie et aux sous-sections : elle ne reçoit pas artificiellement les concepts de tous ses descendants. La conclusion rend désormais visibles ses six sections appariées. En III.2.3, des faux ancrages sont retirés, de sorte que le nombre brut de mentions diminue alors que les relations sérieusement documentées augmentent. Les [cartes avant](data/grc20-v116-coverage-by-heading.csv) et [après](data/grc20-v117-coverage-by-heading.csv) détaillent chaque titre ; leurs [agrégats](data/grc20-v117-coverage-summary.json) distinguent comptages bruts, affichage, et ancrages.

## Corrections et enrichissements

- Introduction, B.3/C.1/C.2 : précision des méthodes et des matériaux, démarche qualitative idiographique, accès relationnel, étapes de l'enquête et anonymat. Le corpus comprend 26 entretiens effectivement réalisés et un non-entretien documenté ; le décompte d'observations (27 dans le texte p.46, 28 dans le tableau p.41) demeure contradictoire et est conservé comme tel. 39 relations de citation attribuées à la déclaration d'intérêts p.51 ont été retirées après vérification de l'absence de référence auteur-année ; les autres liens éventuels restent à revoir individuellement. Un dernier contrôle d’intégrité a retrouvé la notice bibliographique de Szabo (1996) p.377 : la référence est reliée à son auteur, plutôt qu’à la déclaration d’intérêts, sans créer de nouvelle citation du texte. Aucun détail nominatif ni contenu de cette déclaration n'est ajouté au journal.
- I.1.2 et I.2.2 : preuves relatives à la distinction entre preuve de travail et arrangement de consensus, entre auto-garde et vérification autonome, division du travail protocolaire, délégation aux pools, mobilité des hashers, frais de relais et régulations transactionnelles. Stratum V2 est décrit comme un développement et une visée contre la centralisation, non une redistribution déjà accomplie. G112 : alerte autour de 42 % le 8 janvier 2014, retour rapporté vers 38 % le lendemain, et non dépassement de 51 %. Voir [déclaration GHash.IO](https://bitcoin.fr/public/divers/docs/communique_de_presse_de_ghashio.pdf) et [Hajdarbegovic, 9 janvier 2014](https://www.coindesk.com/markets/2014/01/09/bitcoin-miners-ditch-ghashio-pool-over-fears-of-51-attack) citée dans le dépôt p.106. L'épisode de juin est distinct. La déclaration primaire confirme plus de 40 % et l'alerte, non une mesure indépendante exacte jour par jour. G112 reste dans le catalogue de travail, hors de la sélection publique des 213 repères ; aucune route événementielle nouvelle créée.
- II.3.2 : règles et discrétion, free banking, arène Libtech-l (témoignage rapporté), positions normatives opposées, typologie des monnaies électroniques. Le sens de fiatsplaining est rétabli selon note 296. Les passages p.203–205 sont rattachés à II.3.3, notamment le contexte de SegWit p.205 (qui ne constitue pas une preuve de la date réelle d'activation). La date documentaire du 24 août reste inchangée. Les attributions individuelles sur la seule foi d'une citation groupée sont mises en réserve et réduites à la mention auteur-année dans la section. Deux extraits sont réparés ; index strict des pages retrouvées 128 → 129. Le repère narratif historique Friedman p.194 conserve son ID, mais le fragment, le libellé Sound Money et la section II.3.2 sont corrigés.
- III.2.2/III.2.3 : cinq familles de contribution, cinq niveaux de privilèges, groupe des seize mainteneurs dans la chronologie 2009–2021 (non l'ensemble des Core Devs), distinction dépôt/client, cooptation, rough consensus, signatures et construction reproductible, assignation de relecture et financement. Canaux privés/publics de traitement de CVE-2018-17144 différenciés : ne pas confondre dépôt public et huis clos. Quatre phases auparavant qualifiées de propositions alternatives sont reliées au processus comme phases documentées.
- Conclusion : cinq intitulés corrigés sur les titres du dépôt, réancrages des résultats conceptuels, relations de hiérarchie vérifiées. Les nouveaux titres n'entraînent aucune promotion automatique de leurs anciens liens.

## Traçabilité et périmètre public

Les [changements rejouables](data/grc20-v117-coverage-delta.json) portent l'empreinte de l'état précédent au lieu de recopier d'anciens champs susceptibles de contenir des données d'enquête. Les liens proposés au public sont exclusivement ceux du [registre de preuves paginées](data/grc20-v117-public-coverage-evidence.json), et les [réserves sémantiques de la contre-vérification](data/grc20-v117-coverage-holds.json) restent distinctes. Les libellés, routes et relations de la projection historique v116 sont gelés ; un nouvel ID ou libellé exact ne suffit pas à être publié. Aucun nouveau nœud de personne, de corpus, de source brute ou de citation verbatim dans le paquet. Les nouveaux liens affichés sont paginés et non causaux, sans modifier la recette de sécurité #146 ni les 90 liens documentaires de l'Observatoire.

La projection n'est pas une protection d'accès au dépôt public lui-même. Pas de publication Pages, Kura, ENS ni de x402. Le lecteur ne réactive pas les anciennes interactions contextuelles ; seulement la référence de la version et les changements ciblés d'ancrage dans le dépôt maître. Les figures, données et texte déposés demeurent inchangés.

Reproduction hors réseau :

```sh
python3 scripts/make_v117_apply_coverage_revision.py --dry-run
python3 tests/check_v117_reproducibility.py
python3 scripts/audit_chapter_coverage.py . /tmp/couverture-v117 ed8fcf7057774b5a22be8683964e91c93031512c3f54665b2fc06d41430b2ab2
```

La version v116 et son applicateur restent inchangés. La nouvelle recette relit les passages dans les pages imprimées du PDF, contrôle les triplets et reconstruit exactement le nouveau graphe. Les tests vérifient que le dataset événementiel sélectionné ne change pas.
