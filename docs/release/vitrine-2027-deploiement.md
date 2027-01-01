# Vitrine 2027 — recette et export local, sans déploiement

**Le paquet construit est le site ; la racine du dépôt n'est pas le site.** Le dépôt conserve des historiques de graphe, du code et des documents de travail pour la reproductibilité scientifique. Il ne faut ni envoyer le checkout ou `.git` sur IPFS, ni pointer GitHub Pages vers ce checkout. L'ancien site et le dépôt public peuvent déjà exposer certaines versions ; l'absence de fichier dans ce nouvel artefact ne retire pas les anciennes copies.

## Construire un candidat public reproductible

Depuis la branche de regroupement, après relecture et fusion des PR appropriées par Maël :

```sh
python -B tests/test_release_vitrine.py
# Choisir un dossier neuf, hors du checkout.
python -B scripts/build_vitrine.py ../vitrine-2027-candidate \
  --base-url https://mael-rolland.eth.limo
python -B scripts/release_vitrine.py ../vitrine-2027-candidate \
  --base-url https://mael-rolland.eth.limo
```

L'URL ci-dessus est l'URL de référence envisagée, non une déclaration que l'ENS fonctionne déjà. Adapter explicitement **les deux commandes** si l'URL canonique choisie est différente. Ne pas utiliser `--private-preview`, `--offline`, un export ChatGPT Site, ou une source brute. La date d'éligibilité des articles est la date civile du moment à Paris. La fonction de test accepte une date simulée, mais la CLI de recette ne fournit pas d'option de contournement de la date réelle.

Le contrôle `release_vitrine.py` s'exécute indépendamment du build. Il vérifie :

- inventaire exhaustif du répertoire et hash individuels (`SHA256SUMS`, dont le manifeste imbriqué des bibliothèques), pas de fichiers cachés hors `.nojekyll`, symlinks, hardlinks, éléments non réguliers ou fichiers inconnus de la liste publique V2 ;
- aucun GRC-20 brut, carte brute, ancien corpus FR, ancien CV, plaquette, fichier d'atelier, cache offline ou artefact source ; nommage vérifié et empreintes comparées aux sources pour les PDF publics explicitement connus, le lecteur textuel, polices/librairies et manifeste des aperçus CV ; PDF de thèse déposée vérifié par hash de référence ;
- format réduit de `graphe-index.js` (assignation de JSON seulement), identifiants, structure des nœuds/liens, marqueurs documentaires génériques plutôt que texte de citation. Les contrôles scientifiques des agents et les tests dédiés de Dédale restent nécessaires ; ce n'est pas la certification de toutes les relations ;
- pour le Carnet, registre source `assets/MD/carnet-source/catalog.json`, distinction article/institutionnel et source de miroir disponible, calcul d'un mois civil depuis la première publication. Exemple : Bauwens, 4 décembre 2026 → **4 janvier 2027 au plus tôt**, jamais automatiquement car le fichier source doit aussi être volontairement autorisé. Aucun fichier HTML/MD/image local correspondant à un article non éligible, y compris dans le manifeste. Les deux langues sont livrées ensemble. Le contrôle des liens empêche index/sitemap/llms de pointer un miroir local absent. Les liens externes vers l'original restent possibles ;
- liens locaux résolus, aucune référence au chemin origine `/...` qui casserait un hébergement dans un sous-répertoire ou via une passerelle IPFS par chemin, métadonnées et sitemap publics cohérents, absence de préchargement multimédia externe manifeste (sauf média en template inerte de consentement). Les contrôles syntaxiques ne remplacent pas un test navigateur, notamment pour le JS dynamique ;
- plafond provisoire de **500 fichiers / 1 000 000 000 octets** sur le paquet, à revalider avec le fonctionnement réel des quotas Kura (l'arbre IPFS comprend aussi des répertoires/blocs ; ce nombre ne prédit pas le coût ni le quota de bande passante).

Par défaut, le script ne produit qu'un rapport. Il échoue sans exporter si un garde-fou échoue ; ne pas corriger le manifeste à la main pour l'ignorer. Le contrôle de base a déjà bloqué le build post-#140 (237 fichiers, 121 649 130 octets) sur le GRC-20 brut. Les tests de régression de la barrière sont hors réseau et ne chargent aucun média.

## Après une recette positive, exporter une archive locale

```sh
python -B scripts/release_vitrine.py ../vitrine-2027-candidate \
  --base-url https://mael-rolland.eth.limo \
  --archive ../vitrine-2027-candidate.tar.gz
```

L'archive déterministe contient **les fichiers du paquet**, à sa racine, pas un dossier parent, la source ou un environnement de développement. L'ordre des entrées, timestamps, modes et en-tête gzip sont normalisés ; le hash de l'archive et du manifeste sont affichés. L'archive doit être nouvelle et hors du checkout/paquet. Un CID IPFS n'est pas déduit du SHA-256 de l'archive. Le CID dépend du format de l'arbre et des paramètres UnixFS/CAR ; la méthode sera confirmée avec Kura. Si l'interface Kura attend un dossier, décompresser l'archive localement et transmettre **le répertoire de fichiers**, jamais épingler l'archive seule comme objet du site.

**Aucun fichier n'est envoyé à un service par ces commandes.** Elles ne changent aucune branche, configuration Pages, adresse ENS ou visibilité. Elles ne constituent pas une autorisation de mise en ligne. Même une archive validée techniquement peut nécessiter un retrait éditorial avant publication. Ne pas utiliser `ipfs add` sur un nœud public/partagé pour une simple recette avant accord.

## Recette humaine finale avant tout CID public

1. Vérifier la révision source du candidat et le rapport de Dédale ainsi que les arbitrages scientifiques encore ouverts ; ne pas présenter la projection partielle comme le graphe exhaustif.
2. Ouvrir le site servi localement **depuis un sous-répertoire**. Tester accueil FR/EN, CV, publications, lecteur thèse (lien profond page 227, choix de langue), graphe (entrée crise et retour au lecteur), Carnet (article admissible, Bauwens/notice link-only), mentions légales et navigation mobile. Lancer les tests de consentement fournis (`node tests/test_vitrine_media_runtime.cjs` ; test navigateur/stub sans récupérations de contenus protégés). Vérifier que le clic d'autorisation n'est pas implicite, que refus/retrait ne déclenchent pas de trafic tiers et que l'ouverture d'une page ordinaire est locale ; ne pas télécharger/lire les médias tiers pour cette recette.
3. Confirmer crédits et droits de republication des textes/illustrations du Carnet et documents administratifs publiés, qualification d'éditeur, modalités de contact, hébergeur et conservation des correspondances. La liste blanche des PDF est celle du build déjà revu, pas une autorisation de diffusion irrévocable sur IPFS. Si doute, retirer les documents concernés avant le dernier hash. Voir `VITRINE_LEGAL_VALIDATION.md` et relire les mentions réellement générées.
4. Ne pas indexer/publier le paquet de travail : s'il faut une prévisualisation, utiliser l'aperçu privé avec authentification, pas seulement `noindex`. Pour Github Pages, une éventuelle migration vers un dépôt public d'artefacts uniquement ou un workflow manuel devra être approuvée séparément ; aucune auto-publication au merge n'est prévue ici.
5. Après accord, essai Kura avec **un mini-site de test sans données privées**. Une fois la mécanique d'import et la passerelle validées, transférer uniquement le candidat final approuvé. Vérifier CID racine, chemins relatifs, index.html, types MIME, PDF, images et éventuels liens profonds via la passerelle. Vérifier que le CID public ne livre ni fichiers de travail ni source brute. Ne modifier le contenthash ENS qu'après cette vérification, avec validation et signature personnelle de Maël. En cas de changement du contenu (même un crédit « publié via Kura »), le CID change : reconstruire/revalider et vérifier le nouveau CID avant remplacement.

## Questions utiles à Kura (à poser par Maël, aucune prise de contact effectuée)

- Comment importer une **arborescence** statique d'un seul tenant, avec un CID racine de répertoire accessible par `.../index.html` et les chemins relatifs ? Glisser-déposer un dossier, ZIP décompressé, import CAR/UnixFS, ou API pinning compatible PSA ? L'API épingle-t-elle un CID déjà disponible, ou peut-elle aussi importer les blocs ?
- Quelle est la règle du plafond annoncé de 500 fichiers (fichiers du dossier, répertoires, blocs DAG, CID épinglés, versions conservées) et du quota d'espace/bande passante ? La taille du paquet est affichée par la recette ; à titre indicatif l'ancienne vue privée contenait 258 fichiers. Un prospectus de plan ne prouve pas l'acceptation de ce dossier.
- Quel endpoint/passerelle sert directement l'arbre et les fichiers, avec MIME fiables, lecture PDF/range, HTTPS et passerelle compatible ENS ? Subdomain gateway ou path gateway ? Support de redirection vers index.html et pages profondes ?
- Quelles limites d'import, durée de pin, persistance, disponibilité, rétention de versions, procédure de mise à jour et de retrait ? Comment sauvegarder/exporter le CAR et repinner ailleurs ? Un retrait de pin ne garantit pas la disparition d'une copie IPFS publique.
- Quels opérateurs contractuels et coordonnées mentionner dans les informations légales (service et passerelle), métadonnées/logs et conservation des IP, cadre de service ? Le site ne doit pas revendiquer « publié sur IPFS via Kura » avant vérification effective.

Références : https://kura.samourai.app/ ; https://kura-api.samourai.app/psa (endpoint à confirmer pour le flux concret). Le document ne confirme pas une offre commerciale ni un hébergement réel ; il prépare le dialogue technique.
