# GRC-20 v116 — Révision documentaire du 2 janvier 2027

Travail d’amélioration du graphe, de ses ancrages et de sa consultation. Le fichier v115 et toutes les versions antérieures sont inchangés. Le dépôt de recherche et l’Observatoire restent un travail en cours : les relations non relues ne deviennent pas des résultats établis par le seul changement de version.

## Graphe canonique

- Source v115, SHA-256 `eac0d62a7c0b0ced2672b20c83317335a1d0670dd9295e1dac53a88d1fd4de43`. Dépôt français, SHA-256 `563f2c58aec4980983279ab7d37ab2f427c5d3e4abc0d156466a9365a0e46652`.
- Successeur v116, SHA-256 `9752bcea40ab1c420b2cebd0c1438eede1bfd1fbf9e0633fdb59cccba0011472` : 2 293 → 2 297 nœuds, 20 211 → 20 204 relations ; 127 nœuds existants corrigés, quatre actes explicitement distincts ajoutés. Aucun identifiant historique supprimé ; types d’entité/relation et opérations historiques intacts (retypages documentés de deux nœuds). La tolérance de l’endpoint historique tronqué est conservée ; aucun nouveau doublon ou endpoint manquant.
- 99 nœuds du lot Argos corrigés/requalifiés ; 27 restitutions littérales contrôlées directement dans le PDF et 45 déclarations de citation exacte requalifiées (ensembles non additifs). Le passage relatif à Pieters (2016), p.20, est rétabli avec les deux relations d'attribution antérieure retirées, sans inventer une référence bibliographique complète. Les corrections de la mention Nakamoto (2010g) p.92, Sedgwick (2019k) p.105, spécialisation GPU p.104 et de l'ancrage des citations du moratoire p.299 sont limitées aux erreurs établies.
- Les huit domaines reprennent la nomenclature historique p.87. Le premier halving du 28 novembre 2012 (annexe XIX) est rattaché à VI, « Protocole Bitcoin », et l'ancien identifiant est relié par `aliasOf` au même événement. BIP34 est une solution protocolaire, pas la crise n°34 (ovale bleu non numéroté, p.246 ; dernier bloc v1 le 24 mars 2013 selon [BIP34](https://github.com/bitcoin/bips/blob/master/bip-0034.mediawiki)). Le faux lien avec un seuil d'utilisateurs Coinbase et les faux liens « has crisis »/« modification causes crisis » sont retirés. Aucune causalité inverse créée.
- Les dates de quelques actes clairement identifiés sont corrigées à partir des sources, indiquées sur leur fiche (sources primaires ou contemporaines lorsqu'elles existent) : domaine bitcoin.org, annonce du logiciel v0.1, pizzas, faucet, acceptation WikiLeaks, flash crash Mt. Gox, BitGo, audition du Sénat, contrats à terme CME, Bitcoin 0.3.22, correctif 0.3.10, alpha Dark Wallet, levée de fonds Coinbase. Les corrections ne font pas disparaître l'ancien état de la thèse ni les sources concurrentes dans l'historique Git.
- Coinbase : même nœud G110 historique, isolant l'annonce de 75 M USD du 20 janvier 2015 ([source contemporaine](https://www.coinbase.com/blog/coinbase-raises-usd75m-from-dfj-growth-usaa-nyse-and-more)), dimensions I et VIII. Le 21 janvier dans la frise reste un repère de la source, pas un deuxième événement. Les deux pizzas sont annoncées obtenues le 22 mai après l’offre du 18. Le [faucet](https://bitcointalk.org/index.php?topic=183.0) annoncé le 11 juin 2010 donne initialement 5 BTC par visiteur ; le 50 dans la thèse est conservé comme texte de la source, pas comme valeur canonique. Mt. Gox : 19 juin UTC / 20 juin au Japon, et non juillet.
- The DAO : ICO du 30 avril au 28 mai 2016, distinguée de la publication du moratoire le 27 mai (draft du 26), et de l'attaque ; le rapport [SEC](https://www.sec.gov/litigation/investreport/34-81207.pdf#page=6) et la thèse pp.296–299 éclairent l'intervalle. Le financement est retypé événement, non crise autonome. La bifurcation technique Ethereum et les étapes du processus de sécession restent distinctes : dépôt en amont (10 juillet, thèse p.324, référence documentaire non indépendamment confirmée), fork technique (20 juillet), [ticker ETC](https://ethereumclassic.org/blog/2016-07-22-etc-ticker/) le 22 juillet, p.325. L'adoption ultérieure du ticker et la consolidation des marchés/mainteneurs ne sont pas assimilées à la bifurcation du registre. SegWit : logiciel Core 0.13.1 (octobre 2016), attribution BIP148 (mars 2017), échéance conditionnelle (1er août) et activation réelle au bloc 481824 (24 août 2017 ; [BIP141](https://github.com/bitcoin/bips/blob/master/bip-0141.mediawiki)) sont distingués. Le fork BTC/BCH et l'annonce de suspension du projet SegWit2x restent distincts.
- Les 21 relations supplémentaires documentées dans la consultation de l'Observatoire sont désormais également dans le graphe canonique ; leur registre paginé est joint dans `data/grc20-v116-relations-ajoutees.json`. `followed by` est une succession temporelle, jamais une preuve causale. Les liens `appears in section` pointent aux sections correctes du PDF (et non aux titres d'une conversion ancienne). `part of` relie un acte à un processus, pas à une cause. Conserver les 90 liens relus de cette vue distincte ne valide pas les milliers d'autres relations du graphe.

## Consultation et données dérivées

Le constructeur de projection publique est épinglé à l'empreinte v116 et vérifie chaque position/triplet et les repères issus du PDF déposé. Les anciens journaux v115 ne sont pas réécrits. Les anciennes exclusions encore présentes sont réindexées ; les nouvelles exclusions de consultation maintiennent hors affichage les relations non étayées ou hors du périmètre (605 relations exclues par les deux registres actuels ; ne pas confondre exclusions avec suppressions canoniques). Aucun nom d'enquêté, extrait, donnée brute, attribut ou journal privé ajouté à la projection. Celle-ci contient 547 nœuds, 2 534 liens (66 précédemment relus), 23 ancrages d'accès et 120 marqueurs PDF génériques ; les 128 localisateurs textuels contrôlés sont distincts des citations dont le fond est validé. Les 18 relations des scènes d'ouverture demeurent relues et les huit raccourcis ne sont pas affichés comme affirmations de relations.

Les libellés dénormalisés et poids d'ancrage ont été resynchronisés sur les fiches corrigées ; le nombre historique d'occurrences n'a pas été recalculé. Les anciens ancrages narratifs sont révisés aux seuls emplacements touchés ; une transcription non retrouvée est retirée de cette vue. La page du lecteur et ses textes ne sont pas modifiés fonctionnellement, seule la référence au graphe actif du mode propriétaire est mise à jour. Pas de publication IPFS, ENS, on-chain ou de données brutes dans la version construite publique.

## Reproduction du graphe canonique

Le correctif documentaire retenu dans la PR est rejouable hors réseau, depuis le seul
v115 historique et le delta figé
[`data/grc20-v116-documentary-delta.json`](data/grc20-v116-documentary-delta.json).
Il ne recalcule pas l'interprétation scientifique : il rejoue exactement les
changements retenus. Le delta contient les quatre changements de métadonnées,
les seuls champs modifiés des 127 fiches existantes, quatre fiches ajoutées et
22 substitutions/insertion(s) de tranches dans le tableau de relations, repérées
par leur indice **dans le v115**, avec vérification explicite des anciennes
valeurs. Il ne contient pas une deuxième copie du graphe. Les identifiants
historiques des entités et leur ordre, les types, les types de relations et les
274 opérations historiques restent identiques. Les relations à supprimer ou
remplacer sont explicitement délimitées ; aucune correction documentaire
nouvelle n'est déduite automatiquement.

```sh
# Rejouer sans écrire.
python3 scripts/make_v116_apply_documentary_revision.py --dry-run

# Reconstituer indépendamment le fichier et comparer les octets.
# Choisir un chemin neuf (un fichier différent préexistant n'est pas écrasé).
python3 scripts/make_v116_apply_documentary_revision.py --output /tmp/grc20-v116-reproduit.json
cmp grc20-these-mael-rolland-v116.json /tmp/grc20-v116-reproduit.json
sha256sum /tmp/grc20-v116-reproduit.json

# Le mode par défaut crée v116 s'il manque, ou constate son égalité exacte.
python3 scripts/make_v116_apply_documentary_revision.py
python3 tests/check_v116_reproducibility.py
```

Le script exige les empreintes des trois états (v115, delta, v116), vérifie
chaque ancienne fiche modifiée par son ID et son empreinte et chaque ancienne
tranche de relations octet à octet après sérialisation ordonnée. Il refuse
toute autre source ou tout écrasement d'un fichier différent, y compris du
v115. Les contrôles finaux vérifient les cardinalités, les ID d'entité et de
relations explicites non dupliqués, l'absence de nouveaux homonymes exacts
(nom et ensemble de types), de nouveau triplet dupliqué ou de nouvel endpoint
manquant ; l'exception historique d'endpoint tronqué et le triplet déjà
dupliqué sont inchangés. Les relations historiquement sans ID (2 153 puis
2 146) sont identifiées par leur position et leur contenu et ne sont pas
artificiellement renumérotées. La sortie JSON (UTF-8, retrait de deux espaces,
ordre historique, sans saut de ligne final) doit reproduire exactement
l'empreinte v116 `9752bcea40ab1c420b2cebd0c1438eede1bfd1fbf9e0633fdb59cccba0011472`.
