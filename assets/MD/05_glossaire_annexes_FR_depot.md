<!-- lecteur-fr-depot: transcription issue du PDF de dépôt, pas une réécriture -->

> **Édition de lecture du texte déposé.** [PDF original, vues 385–392](../pdf/ROLLAND_Mael_These_Complete.pdf#page=385). Les repères de page, liens, fac-similés et transcriptions linéaires sont des aides de lecture. Les retours de ligne et l’espacement typographique sont adaptés au web ; en cas de difficulté, le PDF fait foi. Les libellés, nombres et notes ne sont pas corrigés.


# Glossaire

<p class="depot-page" id="page-384"><a href="../pdf/ROLLAND_Mael_These_Complete.pdf#page=385">Page imprimée II · vue PDF 385</a></p>

GLOSSAIRE : CRYPTOMONNAIE ET PROTOCOLE DE REGISTRE DISTRIBUÉ

Les termes explicités dans le glossaire se trouvent présentés en italique, suivis d’un astérisque (&#42;) et explicités brièvement pour leur première occurrence dans le manuscrit. Après, ils ne seront plus suivis que d’un astérisque (&#42;). Sources principales : Rauchs et al, 2018 ; Bano et al, 2017 ; Seibold et Samman, 2016 ; adaptations et compléments de l’auteur.

<strong>&#91;Français | Anglais : définition&#93;</strong> : les termes en français sont accompagnés de leurs équivalents en anglais, qui prédominent dans le domaine étudié, imposant certains concepts et notions sous leur forme anglaise comme points de référence et de connaissance commune. Ce sont ces termes que nous utiliserons par la suite (par exemple, <em>Fork&#42;</em>, <em>smart</em> <em>contract).</em>

&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;&#95;

<strong>Actif digital | Digital Asset :</strong>

L’appellation « actif digital&#42; » est le terme le plus englobant, ne se limitant pas aux technologies de registre&#42; distribué. Elle inclut également toutes les formes d’actifs et monnaies sous forme numérique, comme les points de fidélité, les accessoires et skin dans un jeu, etc., qui sont aussi des actifs de ce type. Voir encadré Chap.II.3.

<strong>Administrateur | Administrator :</strong> Parmi les « Core Développeurs&#42; », correspond à l’ensemble des acteurs disposant de droits privilégiés au sein du répertoire de dépôt du code source du logiciel référent, hébergé sur une <em>forge</em> <em>logicielle&#42;</em>. Suivant les niveaux de privilèges, les administrateurs peuvent ajouter, supprimer et modifier le code source.

<strong>Algorithme de consensus | Consensus</strong>

<strong>Algorithm :</strong>

Correspond à l’ensemble de règles et processus utilisés par les participants afin de vérifier, traiter et parvenir à un accord sur un enregistrement canonique&#42;, gage du maintien dynamique de la cohérence&#42; des données endogènes&#42;. Il en existe différentes familles - Preuve de travail&#42; (PoW&#42;), Preuve d’enjeu&#42; (PoS), Preuve d’enjeu déléguée (DPoS), etc. Ce terme renvoie d’abord à l'algorithme utilisé au sein de la famille <em>PoW&#42;</em> pour valider un nouvel enregistrement candidat&#42; (Sha 256, Scrypt, etc.).

<strong>Altcoin | Altcoin :</strong> La dénomination indigène Altcoin regroupe et qualifie péjorativement toutes les cryptomonnaies&#42;, actifs numériques et monnaies digitales&#42;, à l'exception du Bitcoin, pris comme idéal-type. Certains termes utilisés par des figures communautaires dites Maximalistes&#42; sont encore plus péjoratifs (scamcoin ; shitcoin, etc...) et mettent en évidence les différences et les critiques philosophiques et pratiques qui structurent ces communautés.

<strong>Archivage partagé | Shared recordkeeping :</strong>

Désigne la capacité du système à permettre à plusieurs parties de créer, entretenir et mettre à jour collectivement un ensemble d’enregistrements partagés.

<strong>Arbre de Merkle (ou de Hachage) | Merkle</strong>

<strong>tree (or Hash Tree) :</strong> Correspond à une méthode cryptographique permettant de structurer des données d’un volume souvent important, via des <em>empreintes</em> <em>numériques</em>&#42;. Elle permet d'accéder à un ensemble de données et d’en vérifier l’intégrité, réduites à des <em>Hash&#42;</em> sans avoir à les posséder elles-mêmes dans leur totalité. Un arbre de hachage est constitué par un ensemble d’empreintes numériques interdépendantes où les feuilles sont le <em>hash&#42;</em> de chacun des blocs de données initiales, et qui, concaténés deux à deux, permettent de calculer un hash&#42; parent. Ces <em>hash&#42;</em> parents sont eux-mêmes concaténés deux à deux jusqu'à l'obtention d’un <em>hash&#42;</em> unique qui correspond au hash&#42;-sommet ou racine (« <em>Merkle root</em> »). Ce dernier est donc une empreinte liée cryptographiquement à toutes les empreintes des données initiales. Dans le cas d’une cryptomonnaie&#42;, cette racine, intégrant la totalité des hash&#42; des transactions&#42; contenues dans un <em>enregistrement</em>&#42;, se trouvera dans l’<em>en-tête du</em> <em>bloc&#42;</em>. Voir Annexes n°V.4.

<strong>Au sein du protocole | On Chain :</strong> Interactions, transactions&#42;, processus qui se produisent au sein des frontières formelles du protocole de registre&#42; distribué et qui se retrouvent représentées dans la couche de données du système.

<strong>Authentification cryptographique |</strong>

<strong>Cryptographic authentification :</strong> Processus permettant de prouver l’identité des contreparties, l’existence et la possession d’actifs digitaux <em>via</em> des couples de clefs publiques et

<p class="depot-page" id="page-385"><a href="../pdf/ROLLAND_Mael_These_Complete.pdf#page=386">Page imprimée III · vue PDF 386</a></p>

privées (voir aussi <em>signature cryptographique</em>). Voir Annexes n°V.1 et V.2.

<strong>Chaîne de blocs | Blockchain :</strong> L’usage du terme Blockchain est une synecdoque particularisante réduisant le tout à une de ses parties, en l'espèce à la structure de données. Ce concept, popularisé par des slogans comme « Forget Bitcoin, embrace Blockchain » émanant d’acteurs de la finance traditionnelle (en l’espèce Blythe Master de JP Morgan), reste discutable, car il invisibilise l’essentiel, à savoir le protocole qui le soutient et le rôle incitatif du monnayage et de l'unité de compte native émise dans la production d’un consensus. D’ailleurs, certains protocoles de registre&#42; distribué reposent sur des familles de structure de données différente, très éloignée de cette structure en enregistrements&#42; ou Blocs (les DAG pour « Directed Acyclic Graph », par exemple).

<strong>Cible de difficulté | Difficulty target :</strong> Dans un consensus basé sur la <em>preuve de travail&#42;</em>, il s’agit d’un seuil à atteindre pour que l’<em>empreinte</em> <em>numérique</em> de l'<em>en-tête d’un enregistrement</em> <em>candidat&#42; soit considérée</em> comme valide (être inférieur ou égal). Cette cible de difficulté est programmée pour augmenter ou diminuer afin de maintenir un <em>temps d’enregistrement&#42;.</em>

<strong>Code Source Ouvert | Open Source Code :</strong> Le code source de l’implémentation logicielle est accessible au public et ouvre, suivant les droits accordés, à des modifications et à des copies, contrairement au code propriétaire, non accessible au public et couvert par des droits de propriété intellectuelle.

<strong>Cohérence | Consistency :</strong> Propriété recherchée par tout système informatique de calcul distribué permettant que tous les nœuds&#42; du système accèdent exactement aux mêmes <em>données</em> <em>endogènes&#42;</em>. Aucune cryptomonnaie n’est cohérente à un instant T et cette propriété renvoie à la probabilité (forte ou faible) que le système parvienne à un consensus sur une valeur proposée. C’est l'<em>algorithme de</em> <em>consensus&#42;</em> qui lève à court terme l'ambiguïté, forçant l’ensemble des nœuds&#42; du réseau&#42; à converger sur une histoire commune qu'ils dupliquent et sur laquelle ils continuent à enregistrer les changements d'état.

<strong>No Coiners</strong><strong><em>vs</em></strong> <strong>Coiners | No Coiners</strong> <strong><em>vs</em></strong>

<strong>Coiners :</strong> Termes indigènes servant à caractériser les acteurs relativement à leurs possessions ou non de CM et crypto-actifs&#42;. Le terme No Coiner fut premier : il sert à qualifier péjorativement les personnes ne

possédant pas de Bitcoin ou d’Altcoin&#42; et qui, dans le même temps, expriment scepticisme et critique à leur encontre. À l’opposé et en symétrie, le terme « Coiners&#42; » ou « crypto bro » est venu qualifier ceux qui possédant des CM, les défendent à tout prix.

<strong>Confirmation | Confirmation :</strong> Correspond au nombre d’enregistrements successifs « minés » au-dessus du bloc d’une transaction&#42; considérée. Ce nombre indique également combien d’enregistrements doivent être inversés ou écrasés pour supprimer une transaction&#42; du registre. La finalité d’une transaction&#42; renvoie à un nombre de confirmations considéré comme suffisant pour s’assurer d’un règlement irréversible. Sur Bitcoin, c’est généralement 6 confirmations qui sont attendues aujourd’hui.

<strong>Contrat intelligent | Smart-contract (SC) :</strong> Voir script à exécution programmatique.

<strong>Consensus multi-parties | Multi-party</strong>

<strong>Consensus :</strong> Désigne la capacité d’un système de protocole de registre&#42; distribué à arriver à un accord entre différentes parties prenantes sur un ensemble partagé d’enregistrements faisant autorité et ce, en l’absence d’une autorité centrale.

<strong>Cryptographie (ou chiffrement) |</strong>

<strong>Cryptography :</strong> Correspond à une discipline qui s’intéresse à un ensemble de techniques et d’algorithmes permettant de chiffrer/déchiffrer des informations. Loin de ne faire que « cacher », les outils cryptographiques permettent, par chiffrement, la certification et l’authentification de données (signature par clef privée, déchiffrement/vérification par clef publique), comme des voies de structuration des données (les <em>fonctions de hash&#42;</em>, <em>arbre de Merkle&#42;</em>).

<strong>Crypto-actifs | Crypto Assets :</strong> Les crypto-actifs&#42; sont des objets numériques dont la matérialité, bien qu’inscrite dans un protocole de registre&#42; distribué, repose sur un ou plusieurs centre(s) établi(s), reconnu(s) et disposant de droits exorbitants. Comme tout actif financier, ces formes suivent une logique contractuelle de signature et, en cela, se rapprochent des titres financiers. Voir encadré Chap.II.3.

<strong>Cryptomonnaie (CM) | Cryptocurrency :</strong> Les CM recouvrent les UCN&#42; émises et administrées par des protocoles de registre&#42; distribué publics et s’apparentent à une nouvelle catégorie de monnaie, suivant leur gouvernance

<p class="depot-page" id="page-386"><a href="../pdf/ROLLAND_Mael_These_Complete.pdf#page=387">Page imprimée IV · vue PDF 387</a></p>

singulière qui les voit reposer ni sur la logique de signature propre à la finance, ni sur la logique de sceau propre aux monnaies nationales. Bien que collective, cette logique de co-monnayage distribué est fondée sur un consensus entre l’ensemble des participants d’où une transparence, une sécurité et une intégrité du système qui ne reposent pas sur une autorité centrale, mais sont polycentriques. Voir encadré Chap.II.3.

<strong>Débit | Throughput :</strong> Le débit représente le taux maximum auquel un protocole de registre&#42; distribué peut traiter des transactions&#42;, généralement mesuré en transactions&#42; par seconde (TPS). Il dépend de divers facteurs, tels que le type d’algorithme de consensus&#42; ou la taille des blocs de données. Un débit élevé est crucial pour la scalabilité et la performance des systèmes de registre&#42; distribué.

<strong>Développeurs | Developpers :</strong> Correspond à l’ensemble des acteurs qui, suivant leurs compétences spécifiques, peuvent écrire et relire les codes informatiques qui sous-tendent les éléments technologiques constitutifs des systèmes de protocoles de registre&#42; distribué (couche protocolaire) et/ou de leurs systèmes connectés (couche applicative). Ils peuvent être professionnels ou participer comme contributeurs bénévoles.

<strong>Disponibilité | Availability :</strong> Correspond à une propriété recherchée par tout protocole de registre&#42; distribué permettant de garantir que toutes les requêtes soient satisfaites et que les <em>données endogènes&#42;</em> soient toujours disponibles.

<strong>Données endogènes | Endogenous references :</strong> Correspondent aux données pouvant être créées et transférées uniquement par le biais du protocole de registre&#42; distribué et qui, par leur format, leur sémantique, etc., ont un sens en son sein. Essentielles à son fonctionnement, elles garantissent la cohérence et l’intégrité des transactions&#42; et des enregistrements. Par exemple, pour Bitcoin et Ethereum, les données endogènes incluent les transactions&#42;, les blocs et les contrats intelligents.

<strong>Empreinte numérique | Hash :</strong> Voir fonction de hachage.

<strong>Enregistrement candidat | Candidate Record :</strong> Correspond à un enregistrement fraîchement propagé au réseau&#42; et donc, qui ne fait pas encore l’objet d’un consensus en son sein. C’est lorsqu’une majorité de nœuds&#42; l’ont reçu, vérifié et intégré dans leur registre&#42; transactionnel qu’il s’érige en <em>enregistrement canonique&#42;</em>

<strong>Enregistrement canonique | Record :</strong> Un enregistrement - pour Bitcoin et Ethereum, il est d’usage de le nommer « Bloc » - représente un ensemble de données de transaction&#42; conteneurisé, reconnu par l’ensemble des nœuds&#42; comme canonique, après que chacun en a vérifié la validité. Un enregistrement est composé d’un <em>en-tête de bloc&#42;</em> et de la liste des transactions&#42; qu’il contient, c’est-à-dire des transactions&#42; traitées et validées depuis le bloc précédent, à laquelle s’ajoute la plupart du temps une transaction&#42; attribuant une récompense au créateur de cet enregistrement.

<strong>Enregistrement de genèse | Genesis Record (or</strong>

<strong>Genesis Block) :</strong> Il correspond au premier enregistrement émis et diffusé au sein d’un protocole de registre&#42; distribué. Il a un statut particulier puisqu’il ne peut faire référence à un enregistrement précédent, contrairement aux autres enregistrements, ni à aucune transaction&#42; lui ayant précédé. Le bloc de genèse est codé dans les logiciels originaux et lance le protocole.

<strong>En-tête d’enregistrement (ou de bloc) | Record</strong>

<strong>header (or block header) :</strong> Un en-tête d’enregistrement est unique et sert à identifier un enregistrement particulier sur un <em>registre&#42;</em>. C’est cet en-tête d’enregistrement qui est haché lors du processus de <em>preuve de travail&#42;</em>. Sous le protocole Bitcoin, les <em>enregistrements&#42; ou</em> blocs sont composés d'un en-tête de taille fixe contenant les informations uniquement nécessaires pour l'assemblage du registre&#42; (ou <em>blockchain</em>). Bien que cette taille très limitée ne permette pas de stocker l’ensemble des transactions&#42;, l'en-tête contient néanmoins la racine d'un <em>Arbre de Merkle&#42;</em>, ce qui permet de vérifier la présence d'une transaction&#42; spécifique dans le <em>registre&#42;</em> sans avoir à en télécharger l'intégralité.

<strong>Évolutivité ou Mise à l’échelle | Scalability :</strong> Capacité d’un système de protocole de registre&#42; distribué à gérer un nombre croissant d’interactions de manière efficace sans compromettre ses performances.

<strong>Explorateur de registre | Ledger explorer :</strong> Correspond à un outil offrant une interface utilisateur pour visualiser les données en temps réel d’un protocole de registre distribué. Facilitant la transparence et la vérification des transactions&#42;, il s’agit d’un outil <em>off chain</em> essentiel pour les utilisateurs et les développeurs&#42; qui souhaitent suivre l’activité et la santé du réseau&#42;.

<p class="depot-page" id="page-387"><a href="../pdf/ROLLAND_Mael_These_Complete.pdf#page=388">Page imprimée V · vue PDF 388</a></p>

<strong>Frais de transaction au sein de la chaîne | On</strong>

<strong>chain transaction fees finality :</strong> Ce sont des frais exprimés et payés en <em>unité de</em> <em>compte native&#42;</em>, que définit l’utilisateur lorsqu’il produit une transaction&#42; afin d’interagir au <em>sein de</em> <em>la chaîne&#42;</em>. Généralement, et par-delà les différences entre les CM et leurs mécanismes de frais, la quantité de frais de transaction&#42; payée relativement aux autres usagers détermine la rapidité avec laquelle cette transaction&#42; sera traitée : les <em>opérateurs de transaction&#42;</em> ont tendance à choisir de traiter les transactions&#42; ayant les frais les plus élevés, de fait les plus rentables, puisque ces frais de transaction&#42; s’ajoutent à la <em>récompense d’enregistrement</em> pour constituer le revenu d’activité des <em>opérateurs de traitement des</em> <em>transactions&#42;</em>. L’utilisation de <em>passerelles&#42;</em> (bourse d’échange, etc.) peut induire, en plus de frais de transaction&#42; au sein de la chaîne, des frais de transaction&#42; en dehors de la chaîne, définis par les conditions générales de vente de la passerelle&#42;.

<strong>Finalité de la transaction | Transaction</strong>

<strong>finality :</strong> Désigne le moment où un enregistrement confirmé peut être considéré comme définitif et irréversible. Elle peut être probabiliste, comme avec la PoW&#42; de Bitcoin, où la réversibilité devient computationnellement impossible après quelques blocs. Elle peut aussi être explicite, avec des protocoles intégrant des points de contrôle. En général, ce sont les acteurs économiques acceptant les unités de compte natives (UCN&#42;) qui définissent le nombre de confirmations nécessaires pour considérer une transaction&#42; comme réglée de leur côté.

<strong>Fonction de hachage | Hash fonction :</strong> Correspond à une fonction cryptographique qui, appliquée à des données brutes entrantes, les chiffre sous la forme d’une empreinte numérique&#42; unique et partielle (un <strong><em>Hash&#42;</em></strong>), de taille définie, et qui permet d'identifier facilement les données initiales. Voir Annexe n°V.3.

<strong>Forge logicielle | Software Forge</strong> <strong>(conventionally referred to « code base repo »</strong>

<strong>or « GitHub repo ») :</strong> Une forge est une plateforme d’hébergement de projets logiciels, correspondant à un environnement web regroupant un ensemble d'outils qui permettent le développement collaboratif et distribué de logiciels. Elle offre un portail communautaire et l’accès à un site internet, un ensemble d’outils de gestion de projet et un environnement de développement collaboratif.

Les services disponibles vont de la fourniture d’un système de gestion des versions à des trackers permettant de faire remonter des demandes de fonctionnalité, réaliser le suivi des bogues, de la gestion de tâches ; la livraison des paquets et fichiers ; une intégration continue ; la gestion de documents (wiki) ; et d’autres services (forums, listes de discussion, sondages, etc.).

<strong>Fork | Fork :</strong> Peut-être traduit par <em>bifurcation</em>, mais, même en français, cet anglicisme s’est imposé. Suivant la situation, il peut qualifier un événement (volontaire ou non) qui voit un réseau&#42; se scinder en deux ou plusieurs réseaux&#42; (<em>Fork&#42; de chaîne</em>), avec autant de registres&#42; différents de transaction&#42;. Il sert aussi généralement à qualifier les modifications protocolaires considérées comme importantes, pour les faire évoluer dans une direction souhaitée (ajout/suppression de fonctionnalités, changement d’architecture, etc.). On distingue alors les <em>Soft Forks&#42;</em> des <em>Hard</em> <em>Forks&#42;,</em> comme leur dimension plus ou moins contentieuse. Un Fork&#42; de chaîne peut se produire suivant un bug logiciel, qui induit alors une perte de la <em>consistance&#42;</em> des <em>données endogènes&#42;</em> puisque des clients logiciels différents ne suivent plus les mêmes règles protocolaires ; ou quand une modification du protocole de registre&#42; distribué est entreprise et non suivie par l’ensemble des acteurs, donnant lieu à un <em>Hard</em> <em>Fork&#42;</em> contentieux. Ces deux branches de programmes devenues non compatibles donnent naissance à deux protocoles de registre&#42; distribué différents qui existent de manière autonome, le Fork&#42; devenant un moyen politique d’émancipation et de recomposition d’acteurs autour de valeurs et d’intérêts différenciés.

<strong>Horodatage | Timestamp :</strong> Processus d’enregistrement de la date et de l’heure exactes auxquelles un événement se produit. Il est couramment utilisé dans les fichiers journaux, les bases de données, les documents numériques et les systèmes de suivi pour assurer la traçabilité et l’intégrité des données.

<strong>Hors-protocole | Off chain :</strong> Interactions, transactions&#42;, processus qui se produisent en dehors des frontières formelles du protocole de registre&#42; distribué.

<strong>Journal local | Journal :</strong> Correspond à un ensemble d’enregistrements consignés localement dans un nœud, qui n’est pas nécessairement conforme au consensus des autres

<p class="depot-page" id="page-388"><a href="../pdf/ROLLAND_Mael_These_Complete.pdf#page=389">Page imprimée VI · vue PDF 389</a></p>

nœuds&#42;. Les Journaux locaux sont partiels, provisoires et hétérogènes.

<strong>Unité(s) de Compte Native(s) (UCN) | Native</strong>

<strong>currency(ies) :</strong> La/les unités de compte émises et administrées au sein du protocole et utilisées typiquement pour réguler la production d’enregistrement&#42;, payer les frais de transaction&#42; d’usage du réseau&#42;, conduire la politique monétaire en vue d’aligner les intérêts des parties prenantes. Leurs formes scripturales suivent la logique et le(s) format(s) du protocole considéré.

<strong>Langage de programmation | Programing</strong>

<strong>language :</strong> Notation formelle utilisée pour définir des codes informatiques et les faire exécuter par un programme. Il comprend un ensemble d'instructions produisant divers types de résultats. La description d'un langage de programmation&#42; se divise généralement en deux : la syntaxe (forme) et la sémantique (signification). Elles peuvent être définies par un document de spécification ou ne relever que d’une implémentation dominante traitée comme une référence. Les développeurs&#42; peuvent utiliser de nombreux langages de programmation aux caractéristiques différentes pour réaliser des codes sources qui doivent encore être compilés pour être traduits en langage machine de bas de niveau. Ce langage machine, le langage natif d’un processeur, ne correspond qu'à des instructions codées en binaire. Par ex. : C++, Python, JavaScript, Solidity, Bytecode, etc.

<strong>Livre Blanc | White Paper (WP) :</strong> Appellation qui tire son origine de la vie politique anglaise, où des documents imprimés sur un papier blanc servaient à présenter des politiques gouvernementales, et les soumettre à l’avis de la population. Ce terme a été utilisé par les entreprises pour décrire certains projets ou politiques commerciales. Désigne, dans notre champ, une publication plus ou moins longue, qui vise à donner une somme d’informations sur un projet donné. Le Livre Blanc sert à exposer un objectif comme les moyens proposés pour le résoudre. Publié par le/les instigateur(s) du projet, il peut aussi contenir des informations sur le financement du projet, un plan de route, un budget indicatif et une description de l’équipe qui travaille au développement. Un WP n’entre pas forcément profondément dans les détails techniques ; aussi, des Yellow Papers peuvent être publiés. Ces derniers correspondent à une version plus technique du WP, où sont présentés les détails technologiques, voire scientifiques, du projet.

<strong>Maximaliste (Bitcoiner) | Maximalist</strong>

<strong>(Bitcoiner) :</strong> Terme apparu en 2014, souvent attribué à Vitalik Buterin (2014a). Il désigne les <em>bitcoiners&#42;</em> pour qui Bitcoin devrait dominer toutes les autres CM (qualifiées d’ « altcoins&#42; » ou de « shitcoins »), considérées comme inférieures ou inutiles. Ils considèrent qu'un environnement d’une multiplicité de CM concurrentes n'est pas souhaitable et que toutes les innovations, le développement dans le domaine crypto devraient se faire exclusivement sur Bitcoin. Par extension, le terme <em>maximaliste</em> peut également désigner les fervents défenseurs d’une cryptomonnaie&#42; spécifique et rejetant toutes les autres.

<strong>Monnaies digitales | Digital Money :</strong> Catégorie générique recouvrant les monnaies basées sur une technologie de registre&#42; distribué, mais ne se limitant pas aux cryptomonnaies&#42; (CM). Elle englobe de nombreux objets relevant des logiques de signature ou de sceau, en fonction de l’existence d’acteurs centraux disposant de droits exorbitants sur le protocole, les données et le réseau&#42;. On peut distinguer en son sein, en plus des CM, les unités de compte émises par des entités privées, comme Tether, qui sont des monnaies numériques privées, et des monnaies publiques, avec l’arrivée des monnaies digitales&#42; de banque centrale (CBDC), dont la confiance repose sur une autorité émettrice publique. Voir encadré Chap.II.3.

<strong>Nœud | Node :</strong> De manière générale, ce terme recouvre les acteurs non humains et leurs opérateurs humains participant du réseau&#42;, communiquant avec leurs pairs en suivant les règles canoniques du protocole de registre&#42; distribué considéré. Ils peuvent revêtir différentes formes et, suivant celles-ci, prendre part à tout ou partie des processus liés au traitement des transactions&#42; et à la production d’enregistrements ou à leur vérification : nœuds&#42; mineurs, nœuds&#42; complets, etc.

<strong>Nonce | Nonce :</strong> Correspond en cryptographie&#42; à un nombre arbitraire (aléatoire ou pseudo-aléatoire) destiné à être utilisé une seule fois. Pour ce qui est des fonctions de <em>preuve de travail&#42;</em>, certains processus demandent de fournir un nonce qui, combiné au bloc de données mis en entrée d’une fonction de hachage&#42;, fournit un résultat ayant certaines caractéristiques recherchées, rendant beaucoup plus difficile de créer un résultat cible que de le vérifier. Pour Bitcoin, c’est ce nonce qui est modifié par les opérateurs de transaction&#42; à

<p class="depot-page" id="page-389"><a href="../pdf/ROLLAND_Mael_These_Complete.pdf#page=390">Page imprimée VII · vue PDF 390</a></p>

chaque tentative de <em>preuve de travail&#42;</em>,  jusqu'à l’obtention d’une <em>empreinte</em> <em>numérique&#42;</em> d’enregistrement inférieure ou égale à la <em>cible de</em> <em>difficulté&#42;</em>. Aussi, l’activité des opérateurs de transaction&#42; est de trouver en premier le <em>nonce</em> qui, combiné aux données initiales de l’<em>enregistrement candidat&#42;</em>, permet d’obtenir une empreinte numérique&#42; valide.  Le <em>nonce</em> peut prendre un sens différent pour ce qui a trait à Ethereum, car, en plus du sens précédent, il correspond aussi à la numérotation des transactions&#42; effectuées et traitées par un compte de portefeuille.

<strong>Passerelle | Gateway :</strong> Contient l’ensemble des acteurs qui fournissent une interface entre le système de protocole de registre&#42; distribué et le monde extérieur. On retrouve ici les bourses d’échange crypto fiat qui offrent une passerelle monétaire, mais aussi de nombreux autres services comme les explorateurs de registre&#42;, par exemple.

<strong>Preuve de travail&#42; | Proof of Work (PoW&#42;) :</strong> Correspond à un processus nécessitant de résoudre un défi cryptographique : obtenir une empreinte cryptographique d’un niveau de difficulté donné. Pour les protocoles de registre&#42; dont le consensus repose sur une Proof of Work, ce processus est appelé « mining », et les opérateurs qui s’en chargent sont les « mineurs ».

<strong>Portefeuille | Wallet :</strong> Correspond à un logiciel client capable de générer, stocker et administrer des couples de clefs cryptographiques afin de conserver et transférer ses CM et actifs digitaux.

<strong>Protocole informatique | Protocol :</strong> Ensemble de règles et de procédures standardisées permettant à des machines en réseau&#42; de communiquer entre elles. Il détermine, pour un système donné, les modalités de son fonctionnement.

<strong>Problème de double dépense | Double</strong>

<strong>spending problem :</strong> Problème auquel fait face toute monnaie numérique. Il correspond à un acte frauduleux par lequel une unité de compte, du fait de son caractère numérique, est falsifiable et duplicable, et peut être dépensé plus d’une fois. Comme pour la fausse monnaie, une telle pratique peut faire augmenter la masse monétaire et éroder la confiance des utilisateurs dans le système de paiement.

<strong>Récompense d'enregistrement | Block</strong>

<strong>reward :</strong>

Correspond à une récompense en <em>unité de compte</em> <em>native&#42;</em> perçue  par un opérateur de transaction&#42; dont l’<em>enregistrement</em> <em>candidat&#42;</em> devient canonique en étant intégré au <em>registre&#42;</em>. Elle tient le rôle de création monétaire, rémunérant les acteurs en contrepartie du travail de traitement et de sécurisation des transactions&#42; et du <em>registre</em>.

<strong>Registre | Ledger :</strong> Correspond, à tout moment, à l’ensemble des enregistrements faisant autorité, consignés dans une portion substantielle des nœuds&#42; participant au réseau&#42;. Un <em>registre</em> se compose d'une série de différents enregistrements stockant des informations relatives aux transactions&#42; qui ont lieu sur le réseau&#42;. Les enregistrements intégrés dans un tel registre sont peu susceptibles d’être effacés ou modifiés, et sont considérés comme finaux. Voir <em>finalité de paiement</em>&#42;.

<strong>Réorganisation d’enregistrement | Record</strong>

<strong>reorganisation :</strong> Il s’agit d’un événement normal de tout protocole de registre&#42; distribué où un nœud du réseau&#42; découvre qu’un autre enregistrement valide existe en parallèle de celui qu’il suit. Par l’algorithme de consensus et à la suite d’un nouveau cycle de production d’enregistrement, cette version alternative du registre&#42; est devenue canonique pour tous, excluant un ou plusieurs enregistrement(s) auparavant inclus, dit(s) « orphelin(s) ». L’attaque 51% dont parle extensivement Nakamoto se rapporte à un cas critique de ce phénomène où une entité disposant de plus de 51% de la puissance de calcul va pouvoir préparer en secret un historique concurrent valide et plus lourd que celui actuellement considéré comme canonique, afin de tirer profit de l’annulation de transactions&#42; effectuées au sein de l’historique rendu orphelin. Voir Annexe n°V.5.

<strong>Réseau&#42; | Network :</strong> Correspond à l’ensemble des acteurs - humains ou non - et des processus interconnectés qui mettent en œuvre un protocole de communication entre différentes machines ou <em>nœuds&#42;</em> leur permettant d’échanger des informations. Les réseaux les plus répandus fonctionnent sur le mode de communication dit « client/serveur », où un ordinateur et son utilisateur - le client - demandent des informations par l’émission d’une requête à un serveur central qui en dispose et lui transmet en retour. C’est le cas des navigateurs et d’une grande majorité de sites Internet, par exemple. D’autres formes existent comme les <em>réseaux&#42; pair-à-pair</em>&#42;.

<strong>Réseau pair-à-pair | Peer-to-peer Network :</strong>

<p class="depot-page" id="page-390"><a href="../pdf/ROLLAND_Mael_These_Complete.pdf#page=391">Page imprimée VIII · vue PDF 391</a></p>

Correspond à un réseau&#42; où les nœuds&#42; qui participent à l’échange d’information sont, contrairement au mode « client/serveur », tour à tour client et serveur, demandeur et donneur. Chaque nœud&#42; est sur un pied d’égalité avec les autres nœuds&#42; constituant le réseau&#42;, et ils sont donc des pairs. Il n’y a plus un acteur qui dispose des informations auxquelles souhaite accéder une multitude d’utilisateurs, car les informations sont répliquées sur une multitude de nœuds&#42;.

<strong>Résistance à la censure | Censorship</strong>

<strong>Resistance :</strong> Correspond à l’impossibilité pour un acteur ou un cartel d’effectuer unilatéralement et arbitrairement : (i) une modification des règles du protocole ; (ii) de bloquer ou de censurer des transactions&#42; ; et (iii) de saisir un compte ou de geler des avoirs.

<strong>Script à exécution programmatique |</strong>

<strong>Programmatically-executed scrypt :</strong> Script informatique qui, lorsqu’il est déclenché par un message particulier, est exécuté par le protocole de registre&#42; distribué. Lorsque le code est capable de fonctionner suivant les attentes des parties engagées, le caractère déterministe de l’exécution réduit le niveau de confiance nécessaire aux participants individuels dans leurs interactions réciproques. Ils sont communément appelés « Smart contracts&#42; » en raison de la capacité des scripts à remplacer certaines relations contractuelles ou fiduciaires, comme la conservation ou le séquestre, par du code. En revanche, ils ne sont ni autonomes, ni adaptatifs (« intelligents »), et encore moins un contrat au sens juridique du terme.

<strong>Signature cryptographique | Cryptographic</strong>

<strong>signature :</strong> Reposant sur la cryptographie&#42; asymétrique, ce type de signature permet de vérifier mathématiquement la possession d’un ensemble de données, si tant est que l’utilisateur conserve secrète sa clef privée pour signer ses transactions&#42;. Voir Annexe n°V.1.

<strong>Sortie de transaction non dépensée | UTXO :</strong> Forme prise par les unités de compte reçues mais non encore dépensées pour les systèmes de protocole de registre&#42; distribué qui, comme Bitcoin, fonctionnent sur ce type d’architecture : ici, l’état de la structure des <em>données endogènes</em>&#42;, contenues dans le <em>registre</em>&#42; à un instant T, représente la collection de toutes les UTXO&#42; existantes. Ainsi, une transaction&#42; correspond à une cession authentifiée d’une ou plusieurs

UTXO&#42; (qui sont à l’<em>output</em> de la transaction&#42;) et qui donnera lieu, en sortie, à une UTXO&#42; reçue par le receveur (pour lui en <em>input</em>). D’autres architectures peuvent être choisies quant au suivi de l'état de la structure de donnée, comme avec Ethereum et son <em>modèle basé sur compte&#42;</em>.

<strong>Modèle basé sur compte | Account based</strong>

<strong>Model :</strong> Le modèle basé sur compte, comme pour le modèle basé sur UTXO&#42;, sert en premier lieu au suivi de l’état de la structure de donnée. Mais ici, comme pour un compte bancaire traditionnel, à un instant T, le système de protocole de registre&#42; distribué renseigne des soldes pour chaque compte. Une transaction&#42; authentifiée correspond alors à une cession qui réduit le solde de l’envoyeur d’autant que ce que le receveur reçoit sur son compte. Ce choix d’Ethereum s’explique par le fait que, en plus des comptes personnels -ou comptes de détenteur externe ou EOA -contrôlés par une clé privée, il existe des comptes contrôlés par une commande/code de contrat (les smart contracts&#42;, SC). Le modèle basé sur compte répond alors à des besoins spécifiques et permet d’augmenter la capacité d’exécution des smart contracts&#42; du protocole de registre&#42; distribué qui fait ce choix (plus grande simplicité, gain de place, fongibilité accrue).

<strong>Système de protocole de registre distribué |</strong>

<strong>DLT system :</strong> Système d’enregistrement électronique qui permet à un réseau&#42; de participants indépendants d’établir un consensus autour d’un ordonnancement de transactions&#42; validées cryptographiquement qui fait autorité. Les enregistrements sont rendus persistants par fait de réplication des données sur une multitude de nœuds&#42;, et sont témoins de violabilité /d’intégrité (temper-evident) par les liens cryptographiques qui les relient (les hash&#42;). Le résultat partagé du processus de réconciliation/consensus constitue un registre&#42; transactionnel canonique faisant autorité.

<strong>Système de protocole de registre fermé (ou</strong>

<strong>avec autorisation) | Permissioned System :</strong> Protocole de registre&#42; distribué de type « Classique », car premier à avoir été développé. Ce système correspond à la définition générale des DLT ; l’archivage partagé&#42; n’est pas ouvert à tous et seuls les participants formellement reconnus et autorisés peuvent participer. Cette sélection est effectuée par l’/les autorité(s) compétente(s) – entité(s) qui conçoi(ven)t et déploi(en)t le système – et inscrite dans le code logiciel fourni par les administrateurs.

<p class="depot-page" id="page-391"><a href="../pdf/ROLLAND_Mael_These_Complete.pdf#page=392">Page imprimée IX · vue PDF 392</a></p>

<strong>Système de protocole de registre ouvert (ou</strong> <strong>sans autorisation) | Permissionless System :</strong> Protocole de registre&#42; distribué qui sous-tend ce que nous considérons et qualifions de CM. Dans ce type de système, l’archivage partagé&#42; est ouvert à tous sans qu’une entité ou un groupe ne se voie reconnaître protocolairement de privilège quelconque.

<strong>Temps d’enregistrement | Block time :</strong> Le temps d’enregistrement ou de bloc fait référence au temps moyen nécessaire pour créer (ou miner) un nouveau bloc sur la blockchain et conclure un cycle de traitement des transactions&#42;. Pour Bitcoin, le temps d’enregistrement moyen est d’environ 10 minutes.

<strong>Tolérance à la partition | Partitioning</strong>

<strong>Tolerance :</strong> Correspond à une propriété recherchée par tout système informatique de calcul distribué permettant qu’aucune défaillance - à l'exception d’une panne totale du réseau&#42; - d’un ou plusieurs nœud(s) n’empêche le système de répondre correctement.

<strong>Traitement des transactions | Transaction</strong>

<strong>processing :</strong> Correspond à l’ensemble des processus qui spécifient les mécanismes de mise à jour du registre. Il définit : (i) quels participants ont le droit de mettre à jour l’ensemble d’enregistrements partagés faisant autorité (sans autorisation pour les systèmes ouverts et avec autorisation formelle pour les systèmes privés ou de consortium), et  (ii) comment les participants parviennent à un accord consensuel sur la mise en place de cette mise à jour. Appelé aussi « mining ».

<strong>Transaction | Transaction :</strong> Renvoie à toute modification proposée au registre ; elle n’est pas nécessairement de nature économique (transfert de valeur). Une transaction&#42; peut être soit non confirmée (non incluse dans le registre, elle se trouve encore seulement dans la mempool), soit confirmée (incluse dans le registre). Une même transaction&#42; peut contenir une multitude de transactions&#42; différentes : différents receveurs ; différentes modifications de registre, etc.

<strong>Validation | Validation :</strong> Correspond à l’ensemble des processus requis afin d’assurer que les acteurs arrivent indépendamment à la même conclusion en ce qui concerne l’état du registre. Cela inclut la vérification de la validité des transactions&#42; non confirmées, la vérification des enregistrements,

qu’ils soient confirmés ou non, et l’audit de l’état du système.

<strong>Validation indépendante | Independent</strong>

<strong>Validation :</strong> Désigne la capacité du système de protocole de registre&#42; distribué à permettre à chaque participant la vérification indépendante de l’état des transactions&#42; et de l’intégrité du système.

Annexes

[Table des annexes et annexes intégrales · PDF original](../pdf/ROLLAND_Mael_These_Complete.pdf#page=393). Les tableaux et figures annexes sont consultables dans le PDF, pas retranscrits dans cette édition de lecture.
