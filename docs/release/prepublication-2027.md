# Vitrine 2027 — contrôle avant publication

**Préparation uniquement. Rien n'est déployé.** La sortie du script est un
candidat de revue, pas une autorisation de publier.

## Assemblage

Depuis le commit approuvé de la branche de préparation, choisir deux dossiers
neufs, hors du dépôt. Le script n'écrit que dans sa sortie.

```sh
python3 scripts/build_vitrine.py ../release-public --small-icons
python3 scripts/build_vitrine.py ../release-review --small-icons --preview-url https://review.chatgpt.site
python3 tests/check_vitrine_discovery.py ../release-public ../release-review --http
python3 -m unittest discover -s scripts -p 'test_vitrine_legal.py'
node tests/test_vitrine_media_runtime.cjs
(cd ../release-public && sha256sum -c SHA256SUMS)
(cd ../release-review && sha256sum -c SHA256SUMS)
```

La sortie publique exclut les pages d'atelier, leur plaquette et illustration,
l'ancien CV et les PDF hors liste explicite. Le contact ne passe plus par un
formulaire externe. Les justificatifs déjà présentés comme masqués,
les PDF et leurs aperçus ne sont pas modifiés par cette étape.

## Validation humaine indispensable avant toute diffusion

- Examiner les documents publics, y compris les justificatifs et leurs
  métadonnées, ainsi que les liens et contenus incorporés. Corriger la
  mention de la soutenance du 21 décembre 2026 dans les deux CV CNU publics
  à partir de leurs sources éditables, sans altérer les pièces déposées.
  Regénérer les aperçus et les empreintes des copies publiques.
- Arbitrer les données et citations du graphe, les extraits vérifiables et
  le périmètre de consultation. Le JSON complet v115 est encore nécessaire
  au lecteur et figure dans le candidat. Ne pas publier ce candidat tant
  que le périmètre n'a pas été validé.
- Confirmer la classification éditoriale et les mentions requises, notamment
  les informations d'hébergement et l'identité communiquée à l'hébergeur;
  ne pas assimiler un site académique à une catégorie juridique sans accord.
- Vérifier les conditions et l'opérateur effectif avant une publication via
  Kura. Ne pas présenter un CID, un nom ENS ou une passerelle comme preuve
  d'une diffusion qui n'a pas eu lieu.
- Le retrait des fichiers de la branche courante ne supprime pas les copies
  dans les branches, commits antérieurs, caches et dépôts tiers. Établir
  séparément la stratégie de conservation et de visibilité du dépôt source,
  sans réécriture automatique.
- Seul un paquet approuvé, construit à partir d'un commit identifié et
  vérifié par SHA-256, pourra être déployé. Examiner les réglages GitHub Pages
  avec le propriétaire; utiliser une publication par artefact, éventuellement
  un dépôt de diffusion distinct, plutôt qu'une branche contenant le travail.
  Aucun workflow de déploiement automatique n'est ajouté ici. Vérifier la
  version publique après une publication autorisée, avant de pointer ENS.

L'aperçu privé doit conserver un contrôle d'accès réel. Les consignes robots
ne suffisent pas à empêcher l'accès. Les données de travail et les archives
non destinées à la diffusion ne doivent jamais rejoindre l'artefact.
