# Dépendances locales du site

Les cinq scripts et les cinq fichiers de polices sont des copies exactes des distributions indiquées ci-dessous. Les scripts correspondent également aux fichiers des archives npm vérifiées avec leur empreinte d’intégrité. Le 12 décembre 2026, la version de Chart.js servie par l’URL sans numéro de version a été identifiée et fixée à la version 4.6.3.

Conserver ce répertoire avec ses licences. Pour vérifier les fichiers depuis ce dossier, exécuter `sha256sum -c SHA256SUMS`.

## Scripts

| Bibliothèque | Fichier de référence | Licence de la distribution |
| --- | --- | --- |
| [chart.js 4.6.3](https://registry.npmjs.org/chart.js/-/chart.js-4.6.3.tgz) | [chart.js](https://cdn.jsdelivr.net/npm/chart.js@4.6.3/dist/chart.umd.min.js) | [MIT](licenses/chart.js-LICENSE.md) |
| [cytoscape 3.28.1](https://registry.npmjs.org/cytoscape/-/cytoscape-3.28.1.tgz) | [cytoscape.min.js](https://cdnjs.cloudflare.com/ajax/libs/cytoscape/3.28.1/cytoscape.min.js) | [MIT](licenses/cytoscape-LICENSE.txt) |
| [dagre 0.8.5](https://registry.npmjs.org/dagre/-/dagre-0.8.5.tgz) | [dagre.min.js](https://cdnjs.cloudflare.com/ajax/libs/dagre/0.8.5/dagre.min.js) | [MIT](licenses/dagre-LICENSE.txt) |
| [marked 9.1.6](https://registry.npmjs.org/marked/-/marked-9.1.6.tgz) | [marked.min.js](https://cdnjs.cloudflare.com/ajax/libs/marked/9.1.6/marked.min.js) | [MIT](licenses/marked-LICENSE.md) |
| [cytoscape-dagre 2.5.0](https://registry.npmjs.org/cytoscape-dagre/-/cytoscape-dagre-2.5.0.tgz) | [cytoscape-dagre.js](https://unpkg.com/cytoscape-dagre@2.5.0/cytoscape-dagre.js) | [MIT](licenses/cytoscape-dagre-LICENSE.txt) |

Les mentions incluses dans les fichiers sont préservées, notamment la notice BSD dans Dagre et les conditions propres à Markdown dans la licence de Marked. Les composants intégrés aux distributions disposent aussi de leurs notices locales.

- Chart.js intègre [@kurkle/color 0.6.6](licenses/kurkle-color-LICENSE.txt).
- [Cytoscape 3.28.1](https://github.com/cytoscape/cytoscape.js/blob/v3.28.1/package-lock.json) utilise [heap 0.2.7](licenses/heap-LICENSE.txt) et [Lodash 4.17.21](licenses/lodash-LICENSE.txt).
- [Dagre 0.8.5](https://github.com/dagrejs/dagre/blob/v0.8.5/package-lock.json) utilise [Graphlib 2.1.8](licenses/graphlib-LICENSE.txt) et [Lodash 4.17.15](licenses/lodash-LICENSE.txt). Les notices des deux versions de Lodash sont identiques.

## Polices

La feuille [fonts.css](fonts.css) reprend les déclarations de [Press Start 2P et VT323](https://fonts.googleapis.com/css2?family=Press+Start+2P&family=VT323&display=swap) et de [Courier Prime et Press Start 2P](https://fonts.googleapis.com/css2?family=Press+Start+2P&family=Courier+Prime:ital,wght@0,400;0,700;1,400&display=swap). Les chemins sont relatifs et la déclaration répétée a été supprimée. Les polices elles-mêmes sont inchangées.

| Famille et style | Version | Fichier de référence | Licence |
| --- | --- | --- | --- |
| Courier Prime Regular | 3.018 | [u-450q2lgwslOqpF_6gQ8kELWwY.ttf](https://fonts.gstatic.com/s/courierprime/v11/u-450q2lgwslOqpF_6gQ8kELWwY.ttf) | [OFL 1.1](licenses/courierprime-OFL.txt) · [Google Fonts](https://github.com/google/fonts/blob/main/ofl/courierprime/OFL.txt) |
| Courier Prime Bold | 3.018 | [u-4k0q2lgwslOqpF_6gQ8kELY7pMf-c.ttf](https://fonts.gstatic.com/s/courierprime/v11/u-4k0q2lgwslOqpF_6gQ8kELY7pMf-c.ttf) | [OFL 1.1](licenses/courierprime-OFL.txt) · [Google Fonts](https://github.com/google/fonts/blob/main/ofl/courierprime/OFL.txt) |
| Courier Prime Italic | 3.018 | [u-4n0q2lgwslOqpF_6gQ8kELawRpXw.ttf](https://fonts.gstatic.com/s/courierprime/v11/u-4n0q2lgwslOqpF_6gQ8kELawRpXw.ttf) | [OFL 1.1](licenses/courierprime-OFL.txt) · [Google Fonts](https://github.com/google/fonts/blob/main/ofl/courierprime/OFL.txt) |
| Press Start 2P Regular | 3.000 | [e3t4euO8T-267oIAQAu6jDQyK0nS.ttf](https://fonts.gstatic.com/s/pressstart2p/v16/e3t4euO8T-267oIAQAu6jDQyK0nS.ttf) | [OFL 1.1](licenses/pressstart2p-OFL.txt) · [Google Fonts](https://github.com/google/fonts/blob/main/ofl/pressstart2p/OFL.txt) |
| VT323 Regular | 2.000 | [pxiKyp0ihIEF2hsY.ttf](https://fonts.gstatic.com/s/vt323/v18/pxiKyp0ihIEF2hsY.ttf) | [OFL 1.1](licenses/vt323-OFL.txt) · [Google Fonts](https://github.com/google/fonts/blob/main/ofl/vt323/OFL.txt) |
