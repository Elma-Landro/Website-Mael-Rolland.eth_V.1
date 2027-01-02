# Revue de sécurité de la PR 146 (2 janvier 2027)

## Périmètre

Les 14 signalements opengrep de Sourcery portent sur sept emplacements de rendu dynamique dans `graphe-observatoire.lecture.js`. Deux règles signalent chaque emplacement. Ce nombre ne constitue pas un inventaire de quatorze exploits constatés. La vue documentaire utilise uniquement son index local revu ; les liens et textes doivent néanmoins rester sûrs même en présence d'une donnée mal formée. Aucun changement de données scientifiques n'est requis pour ce correctif de rendu.

Les deux pages de travail appliquent une CSP locale : scripts et polices locaux, aucun script inline ni ressource distante implicite, aucun objet ni formulaire, aucune redéfinition de la base. Les styles inline demeurent permis pour les coordonnées et couleurs calculées du graphe et de la matrice. La recette de publication refuse une politique absente ou assouplie. La CSP complète, mais ne remplace pas, la construction DOM sûre et la validation des URL.

## Autres observations du rapport

- La projection documentaire n'est pas la projection générale : son ancien compteur d'exclusions est 92, contre 563 pour la projection générale v116. Ne pas prendre ce compteur pour une version de schéma ; contrôler la version, les types, les nœuds, les relations et les routes de la projection effectivement chargée.
- La matrice doit être vérifiée par un oracle indépendant qui relit les dates et les appartenances des repères sources, y compris les cellules vides et les événements multidomaine.
- Le graphe maître demeure vérifiable depuis le v115 immuable et un applicateur déterministe.
- Les deux outils sont des vues WIP, volontairement signalées comme non indexables et absentes du sitemap XML et de `llms.txt`. Ce choix déroge intentionnellement à la convention des pages de vitrine publiées ; ce n'est pas une barrière d'accès. Aucun préchargement ni DNS-prefetch externe n'est introduit, conformément au contrôle transversal de consentement. Les liens de navigation existent sur les pages de contenu. Les libellés de la matrice proviennent du catalogue français et ne sont pas traduits automatiquement. L'interface anglaise complète de la matrice et les éléments de présentation secondaires pourront être traités dans une passe dédiée, sans modifier les données ni élargir le périmètre d'indexation.

## Recette du correctif

- Contrôle DOM sans dépendance de 284 scènes (ordinateur/mobile), 80 routes réciproques et trois scénarios de démarrage, dont un compteur d'exclusion distinct et une version incompatible. Des libellés de test ressemblant à du balisage restent du texte et les schémas de liens invalides sont refusés.
- Oracle indépendant de la matrice : 369 cellules, dont 204 non vides, y compris les groupes annuels, les totaux d'événements distincts, les deux appartenances multiples et un intervalle à cheval sur deux années. Une mutation attribuant toutes les dates à la même année échoue.
- Navigateur Chrome sur le paquet construit : sélection 2015 × I (3 fiches), ouverture de Coinbase E059, nœuds SVG visibles, recherche E059, bascule de l'interface du graphe en anglais et retour à la fiche française unique avec sa date et ses preuves. Aucun message d'erreur provenant du site sur ce parcours. Les sources et le PDF n'ont pas été téléchargés par ce test.
- Le graphe canonique v116, l'index documentaire, la sélection de 213 repères et les 80 routes ne changent pas.
