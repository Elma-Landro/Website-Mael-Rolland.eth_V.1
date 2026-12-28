# Graphe de la thèse · proposition du 28 décembre 2026

**Version de consultation en cours de vérification scientifique.** La [généalogie des agents](../agents/genealogie-grc20-v2.md) documente les missions, les désaccords et les précédents. La [trace de travail](../../workshop/decisions/traces/2026-12-28_graphe-v2.json) identifie les relations concernées par les précautions d’affichage. Sa mention `needs_review` réserve l’arbitrage à Maël Rolland.

## Une entrée pour le lecteur, un atelier pour explorer

La page `graphe.html` ouvre la comparaison de deux crises. On peut en partir pour suivre, par exemple, le signalement de la faille de Bitcoin Core, ou pour distinguer l’attaque de The DAO de la bifurcation d’Ethereum. Quatre autres entrées donnent accès aux infrastructures, à la monétisation, à la gouvernance et au plan de la thèse. Les fiches restent en français. L’interface de consultation existe en français et en anglais.

Le dessin privilégie quelques voisins parmi les liens du graphe. Les quinze pistes de lecture sont des propositions éditoriales et les raccourcis dans les fiches sont des choix de navigation. Un trait ne code ni la force d’une preuve, ni une relation causale. Les rubriques dépliables redonnent les liens de chaque fiche, dans les deux sens. La recherche porte sur les noms, les libellés de navigation et les identifiants. Le lien direct utilise `?node=` et l’identifiant complet. Les 120 liens du lecteur en `?anchor=` retrouvent leur fiche et leur repère documentaire.

L’ancienne interface reste disponible sous `graphe-atelier.html`. Elle conserve les récits, les matrices et les outils d’édition locale. Le changement de disposition retrouve les vues Monétisation et Qui gouverne. L’ouverture d’un récit remet à zéro le filtre et le focus. Le retour « Consultation » conserve les paramètres d’entrée. L’atelier est hors du plan XML et porte la consigne `noindex`.

## Ce qui a été compté

| Périmètre v115 | Résultat et interprétation |
|---|---|
| Référence | 2 293 entités et 20 211 relations. Fichier, ancres, scénarios, cartes de sections et PDF inchangés. |
| Liens consultables | 20 210 ont leurs deux extrémités. L’audit Argos sort en erreur sur `9dee2daa2afa4212f6369b059e0cf78c`, dont l’origine est tronquée. Le contrôle d’intégrité tolère précisément cette dette historique vers Ostrom 1990. |
| Renvois au texte | 15 368, dont 12 422 mentions en section et 2 690 citations. Écarter ces deux familles isolerait 454 fiches. Le choix de les regrouper conserve un chemin vers ces fiches sans inférer une participation à l’événement. |
| Sources et relations de travail | 1 513 liens documentaires et 3 329 autres liens. Les renvois au texte sont classés en premier pour éviter les doubles comptes. Le regroupement est une aide à la lecture. |
| Extraits | 99 sur 245 retrouvés dans le PDF après normalisation, dont 52 des 120 repères du lecteur. Les 146 autres restent des fiches de repérage sans transcription ni pagination dans cette vue. La couverture dépend de la méthode de recherche. |
| Index | Environ 1,1 Mo généré au moment de la construction. Le dépôt servi directement utilise la v115. Les deux chemins sont comparés fiche par fiche. |
| Ancrage existant | 36 sections sans entrée de carte et 10 épingles hors de leur liste de section. Le contrôle retrouve les 46 écarts de référence. |

La vue compacte omet le descriptif des 165 fiches de personnes et des 27 entretiens. Elle conserve les identifiants et les relations. **Ce filtrage de présentation ne garantit aucune confidentialité.** La distribution complète contient les données de travail lues par l’atelier et le lecteur. Examiner séparément ce périmètre avant diffusion.

## Trois arbitrages à garder ouverts

1. **Signalement et causalité.** La thèse situe le signalement d’Awemany dans la séquence de septembre 2018, p. 224–225 et 283. Le graphe rattache aussi ce pseudonyme à la crise par `created` et `caused crisis`. Le geste de signaler peut ouvrir une séquence de gestion de crise. Lui imputer la création de la faille demanderait une autre preuve. La fiche de consultation retient le signalement. Les liens originaux attendent une qualification par Maël.
2. **Contrat et protocole.** La comparaison annoncée p. 33 se lit avec la discussion de The DAO p. 301 et celle de la bifurcation p. 322–325. Distinguer la vulnérabilité du contrat en juin et la controverse sur l’évolution du protocole en juillet permet de poser la question du maintien de la chaîne minoritaire. Les catégories « crise de vulnérabilité » et « crise d’évolution » relèvent de la lecture du chercheur. Confronter à la distinction entre gouvernance par et sur l’infrastructure p. 335.
3. **Proximité, attribution, identité.** La réciprocité d’une influence peut être justifiée par des séquences différentes. Un rattachement à une catégorie peut aussi être une caractérisation du chercheur. La vue ne tranche ni la chronologie ni l’auto-identification des acteurs. Le prénom de J. de Tychet demeure à vérifier. Aucun rapprochement de personnes n’est appliqué.

Le repérage technique couvre six liens `caused crisis`, deux `created` dirigés vers une crise, huit `inspired by` réciproques, cinq `appears in section` dirigés vers un protocole ou une crise et vingt `affiliated with` dirigés vers des concepts. Ces 41 libellés sont signalés dans la liste et écartés du choix des voisins à dessiner. Deux fiches n’ont alors que le nœud central. Le relevé n’établit ni que chaque relation est erronée, ni que les autres sont validées.

Pour chaque proposition ultérieure, consigner le passage, sa page, qui parle, la fonction du passage dans le raisonnement, le lien proposé, les objections et la décision humaine datée. Une référence documentaire, un témoignage et une interprétation du chercheur peuvent éclairer la même séquence de façons différentes.

## Reproduire et revenir en arrière

Depuis la racine du dépôt, choisir deux dossiers neufs hors du dépôt.

```sh
python3 -B scripts/build_vitrine.py ../lecture-web
python3 -B scripts/build_vitrine.py ../lecture-locale --offline
node scripts/check_graph_reader.mjs ../lecture-web
node scripts/check_graph_reader.mjs ../lecture-locale
node scripts/check_graph_panels.mjs
node workshop/scripts/lint-workshop-artifacts.mjs
python3 -B scripts/check_graph_integrity.py
python3 -B scripts/check_anchoring.py
python3 -B scripts/check_citation_pages.py
python3 -B scripts/build_properties_registry.py --check
(cd ../lecture-web && sha256sum -c SHA256SUMS)
(cd ../lecture-locale && sha256sum -c SHA256SUMS)
```

Le contrôle des pages requiert Poppler. Pour reproduire le diagnostic indépendant, exécuter `python3 -B scripts/audit_graph.py --input grc20-these-mael-rolland-v115.json`. Le code de sortie attendu reste 1 pour le lien explicité plus haut.

Les tests du graphe évaluent le HTML produit, les deux géométries, la correspondance des données et la navigation par identifiant. La recette visuelle reste à faire sur téléphone et ordinateur. Vérifier notamment « Lire la fiche », la recherche au clavier, le retour arrière, le passage du lecteur au PDF, le changement de langue et la matrice Monétisation après un récit.

Le changement est isolé sur une branche de préparation. Pour annuler la proposition après intégration, utiliser `git revert` sur le commit de consultation puis reconstruire la distribution. La référence antérieure est [dc9fb2065](https://github.com/Elma-Landro/Website-Mael-Rolland.eth_V.1/tree/dc9fb2065aa0a09c8161eae8e64e9e510de474b2). Aucun déploiement, service d’agents, ancrage externe ou transfert de données vers la référence n’est déclenché par la construction.
