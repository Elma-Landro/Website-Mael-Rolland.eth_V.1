# Glossary

**Cryptocurrencies and distributed ledger protocols**

Terms explained in the glossary are presented in italics, followed by an asterisk (\*), and briefly explained the first time they appear in the manuscript. Thereafter, they are marked only with an asterisk (\*). Main sources: Rauchs et al., 2018; Bano et al., 2017; Seibold and Samman, 2016; adaptations and additions by the author.

French terms are accompanied by their English equivalents, which predominate in the field studied, thereby establishing certain concepts and notions in their English forms as reference points and common knowledge. These are the terms we will use hereafter (e.g., Fork\*, smart contract).

## Actif digital / Digital Asset

The designation “digital asset\*” is the most inclusive term and is not limited to distributed ledger\* technologies. It also includes all forms of assets and currencies in digital form, such as loyalty points, accessories and skins in a game, etc., which are assets of this kind too. See the box in Chap. II.3.

## Administrateur / Administrator

Among the “Core Developers\*,” this refers to all actors who have privileged rights within the source code repository of the reference software, hosted on a software forge\*. Depending on their privilege levels, administrators can add, delete and modify the source code.

## Algorithme de consensus / Consensus Algorithm

Refers to all the rules and processes used by participants to verify, process and reach agreement on a canonical record\*, thereby ensuring the dynamic maintenance of the consistency\* of endogenous data\*. There are different families—Proof of Work\* (PoW\*), Proof of Stake\* (PoS), Delegated Proof of Stake (DPoS), etc. The term also refers, primarily, to the algorithm used within the PoW\* family to validate a new candidate record\* (SHA-256, Scrypt, etc.).

## Altcoin / Altcoin

The native designation Altcoin groups together and pejoratively characterizes all cryptocurrencies\*, digital assets and digital currencies\*, except Bitcoin, taken as the ideal type. Certain terms used by community figures known as Maximalists\* are even more pejorative (scamcoin, shitcoin, etc.) and highlight the philosophical and practical differences and criticisms that structure these communities.

## Archivage partagé / Shared Recordkeeping

Refers to the capacity of the system to allow multiple parties to create, maintain and update a shared set of records collectively.

## Arbre de Merkle (ou de Hachage) / Merkle Tree (or Hash Tree)

A cryptographic method for structuring data, often of considerable volume, by means of hashes\*. It makes it possible to access a set of data and verify its integrity, reduced to hashes\*, without having to possess the data themselves in their entirety. A hash tree consists of a set of interdependent hashes; the leaves are the hashes\* of each of the initial data blocks, which are concatenated in pairs to calculate a parent hash\*. These parent hashes\* are themselves concatenated in pairs until a single hash\* is obtained, corresponding to the top-level hash\* or “Merkle root.” The latter is therefore a hash cryptographically linked to all the hashes of the initial data. In the case of a cryptocurrency\*, this root, incorporating all the hashes\* of the transactions\* contained in a record\*, is found in the block header\*. See Appendix V.4.

## Au sein du protocole / On-chain

Interactions, transactions\* and processes that occur within the formal boundaries of the distributed ledger\* protocol and are represented in the system's data layer.

## Authentification cryptographique / Cryptographic Authentication

A process for proving the identity of counterparties and the existence and possession of digital assets by means of pairs of public and private keys (see also cryptographic signature). See Appendices V.1 and V.2.

## Chaîne de blocs / Blockchain

Use of the term Blockchain is a particularizing synecdoche, reducing the whole to one of its parts, in this instance the data structure. This concept, popularized by slogans such as “Forget Bitcoin, embrace Blockchain” from actors in traditional finance (in this instance Blythe Masters of JP Morgan), remains debatable because it obscures what is essential: the protocol that supports it and the incentive role of minting and the native unit of account issued in producing consensus. Moreover, some distributed ledger\* protocols rely on different families of data structures, far removed from this structure of records\* or blocks (DAGs, for “Directed Acyclic Graphs,” for example).

## Cible de difficulté / Difficulty Target

In a consensus based on Proof of Work\*, this is a threshold to be met for the hash of the header of a candidate record\* to be considered valid (it must be less than or equal to it). This difficulty target is programmed to increase or decrease in order to maintain a block time\*.

## Code Source Ouvert / Open Source Code

The source code of the software implementation is accessible to the public and, depending on the rights granted, can be modified and copied, unlike proprietary code, which is not publicly accessible and is covered by intellectual property rights.

## Cohérence / Consistency

A property sought by any distributed computing system, whereby all the system's nodes\* have access to exactly the same endogenous data\*. No cryptocurrency is consistent at a given instant, T; this property refers to the probability (high or low) that the system will reach consensus on a proposed value. In the short term, the consensus algorithm\* resolves the ambiguity, forcing all nodes\* in the network\* to converge on a common history that they duplicate and upon which they continue recording changes of state.

## No Coiners vs Coiners / No Coiners vs Coiners

Native terms used to characterize actors according to whether or not they hold CCs and crypto-assets\*. No Coiner came first: it is used pejoratively to describe people who do not own Bitcoin or Altcoins\* and at the same time express skepticism and criticism of them. Conversely and symmetrically, the term “Coiners\*” or “crypto bro” came to describe those who own CCs and defend them at all costs.

## Confirmation / Confirmation

Refers to the number of successive records “mined” on top of the block of a given transaction\*. This number also indicates how many records must be reversed or overwritten to remove a transaction\* from the ledger. The finality of a transaction\* refers to the number of confirmations considered sufficient to ensure irreversible settlement. With Bitcoin, six confirmations are generally expected today.

## Contrat intelligent / Smart Contract (SC)

See programmatically executed script.

## Consensus multi-parties / Multi-party Consensus

Refers to the capacity of a distributed ledger\* protocol system to reach agreement among different stakeholders on a shared set of authoritative records in the absence of a central authority.

## Cryptographie (ou chiffrement) / Cryptography

A discipline concerned with a set of techniques and algorithms for encrypting/decrypting information. Far from merely “hiding” information, cryptographic tools enable data certification and authentication through encryption (signing with a private key, decryption/verification with a public key), as well as ways of structuring data (hash functions\*, Merkle trees\*).

## Crypto-actifs / Crypto-assets

Crypto-assets\* are digital objects whose materiality, though recorded in a distributed ledger\* protocol, rests on one or more established, recognized centers possessing extraordinary rights. Like any financial asset, these forms follow a contractual logic of signature and in this respect resemble financial securities. See the box in Chap. II.3.

## Cryptomonnaie (CM) / Cryptocurrency (CC)

CCs comprise the NUAs\* issued and administered by public distributed ledger\* protocols and constitute a new category of money by virtue of their distinctive governance, founded neither on the logic of signature characteristic of finance, nor on the logic of seal characteristic of national currencies. Although collective, this distributed co-minting logic is based on consensus among all participants, resulting in transparency, security and integrity of the system that are not based on a central authority, but are polycentric. See the box in Chap. II.3.

## Débit / Throughput

Throughput represents the maximum rate at which a distributed ledger\* protocol can process transactions\*, generally measured in transactions\* per second (TPS). It depends on various factors, such as the type of consensus algorithm\* or the size of the data blocks. High throughput is crucial for the scalability and performance of distributed ledger\* systems.

## Développeurs / Developers

Refers to all actors who, according to their specific skills, can write and review the computer code underlying the technological elements of distributed ledger\* protocol systems (protocol layer) and/or their connected systems (application layer). They may be professionals or participate as volunteer contributors.

## Disponibilité / Availability

A property sought by any distributed ledger\* protocol, enabling it to ensure that all requests are fulfilled and that endogenous data\* are always available.

## Données endogènes / Endogenous Data (Endogenous References)

Data that can be created and transferred only through the distributed ledger\* protocol and that are meaningful within it by virtue of their format, semantics, etc. Essential to its operation, they ensure the consistency and integrity of transactions\* and records. For Bitcoin and Ethereum, for instance, endogenous data include transactions\*, [blocks](https://fr.bitcoin.it/wiki/Blocs) and smart contracts.

## Empreinte numérique / Hash

See hash function.

## Enregistrement candidat / Candidate Record

Refers to a record newly propagated to the network\* and therefore not yet the subject of consensus within it. It becomes a canonical record\* once a majority of nodes\* have received, verified and incorporated it into their transaction ledger\*.

## Enregistrement canonique / Record

A record—for Bitcoin and Ethereum, it is customary to call it a “block”—represents a containerized set of transaction\* data recognized by all nodes\* as canonical after each has verified its validity. A record consists of a block header\* and a list of the transactions\* it contains, i.e., the transactions\* processed and validated since the previous block, to which is generally added a transaction\* assigning a reward to the creator of that record.

## Enregistrement de genèse / Genesis Record (or Genesis Block)

The first record issued and disseminated within a distributed ledger\* protocol. It has a special status because, unlike the other records, it cannot refer to a previous record or to any transaction\* that preceded it. The genesis block is encoded in the original software and launches the protocol.

## En-tête d’enregistrement (ou de bloc) / Record Header (or Block Header)

A record header is unique and serves to identify a particular record in a ledger\*. It is this record header that is hashed in the Proof of Work\* process. Under the Bitcoin protocol, records\* or blocks consist of a fixed-size header containing only the information necessary to assemble the ledger\* (or blockchain). Although this very limited size does not allow all transactions\* to be stored, the header nevertheless contains the root of a Merkle tree\*, thereby allowing the presence of a specific transaction\* in the ledger\* to be verified without having to download the latter in its entirety.

## Évolutivité ou Mise à l’échelle / Scalability

The ability of a distributed ledger\* protocol system to manage a growing number of interactions efficiently without compromising its performance.

## Explorateur de registre / Ledger Explorer

A tool providing a user interface for viewing a distributed ledger protocol's data in real time. Facilitating transparency and transaction\* verification, it is an essential off-chain tool for users and developers\* who wish to monitor the activity and health of the network\*.

## Frais de transaction au sein de la chaîne / On-chain Transaction Fees

Fees expressed and paid in the native unit of account\*, set by users when producing a transaction\* to interact on-chain\*. Generally, despite differences among CCs and their fee mechanisms, the amount of transaction\* fees paid relative to other users determines how quickly the transaction\* will be processed: transaction operators\* tend to choose to process transactions\* with the highest fees and hence those that are most profitable, since these transaction\* fees are added to the record reward to constitute the operating income of transaction\* processing operators. Use of gateways\* (exchanges, etc.) may entail, in addition to on-chain transaction\* fees, off-chain transaction\* fees, determined by the gateway's\* general terms and conditions of sale.

## Finalité de la transaction / Transaction Finality

Refers to the moment at which a confirmed record may be considered definitive and irreversible. It may be probabilistic, as with Bitcoin's PoW\*, where reversibility becomes computationally impossible after a few blocks. It may also be explicit, with protocols incorporating checkpoints. Generally, the economic actors accepting native units of account (NUAs\*) define the number of confirmations required to consider a transaction\* settled on their side.

## Fonction de hachage / Hash Function

A cryptographic function which, applied to incoming raw data, encodes them as a unique and partial hash\* of a defined size that makes it easy to identify the original data. See Appendix V.3.

## Forge logicielle / Software Forge (Conventionally “codebase repo” or “GitHub repo”)

A forge is a platform for hosting software projects, corresponding to a web environment that brings together tools enabling collaborative and distributed software development. It offers a community portal and access to a website, a set of project management tools and a collaborative development environment. Available services range from a version control system to trackers for reporting feature requests, tracking bugs and managing tasks; package and file delivery; continuous integration; document management (wiki); and other services (forums, mailing lists, polls, etc.).

## Fork / Fork

May be translated as “bifurcation,” but this Anglicism has prevailed even in French. Depending on the situation, it may characterize an event (voluntary or otherwise) that sees a network\* split into two or more networks\* (chain Fork\*), with as many different transaction\* ledgers\*. It is also generally used to characterize protocol changes considered significant in order to develop them in a desired direction (adding/removing functionalities, architectural changes, etc.). Soft Forks\* are then distinguished from Hard Forks\*, as is the extent to which they are contentious. A chain Fork\* may occur as a result of a software bug, which then leads to a loss of consistency\* of the endogenous data\* because different software clients no longer follow the same protocol rules; or when a change to the distributed ledger\* protocol is undertaken but not followed by all actors, giving rise to a contentious Hard Fork\*. These two program branches, having become incompatible, produce two different distributed ledger\* protocols that exist autonomously, with the Fork\* becoming a political means of emancipation and of reconstituting groups of actors around different values and interests.

## Horodatage / Timestamp

The process of recording the exact date and time at which an event occurs. It is commonly used in log files, databases, digital documents and tracking systems to ensure the traceability and integrity of data.

## Hors-protocole / Off-chain

Interactions, transactions\* and processes that occur outside the formal boundaries of the distributed ledger\* protocol.

## Journal local / Journal

Refers to a set of records logged locally in a node, which is not necessarily consistent with the consensus of other nodes\*. Local journals are partial, provisional and heterogeneous.

## Unité(s) de Compte Native(s) (UCN) / Native Unit(s) of Account (NUA); Native Currency(ies)

The unit(s) of account issued and administered within the protocol and typically used to regulate record\* production, pay transaction\* fees for use of the network\* and conduct monetary policy with a view to aligning the interests of stakeholders. Their book-entry forms follow the logic and format(s) of the protocol in question.

## Langage de programmation / Programming Language

Formal notation used to define computer code and have it executed by a program. It comprises a set of instructions producing various types of results. The description of a programming language\* is generally divided into two parts: syntax (form) and semantics (meaning). These may be defined by a specification document or derive solely from a dominant implementation treated as a reference. Developers\* may use many programming languages with differing characteristics to produce source code that still has to be compiled in order to be translated into low-level machine language. This machine language, the native language of a processor, consists solely of instructions encoded in binary. For example: C++, Python, JavaScript, Solidity, Bytecode, etc.

## Livre Blanc / White Paper (WP)

A designation originating in British political life, where documents printed on white paper were used to present government policies and submit them for public comment. The term was used by companies to describe certain projects or business policies. In our field, it refers to a publication of varying length that aims to provide a body of information about a given project. A white paper serves to set out an objective and the means proposed to achieve it. Published by the instigator(s) of the project, it may also contain information on its funding, a roadmap, a provisional budget and a description of the team working on development. A WP does not necessarily go deeply into the technical details; Yellow Papers may therefore be published. These are a more technical version of the WP, presenting the technological and even scientific details of the project.

## Maximaliste (Bitcoiner) / Maximalist (Bitcoiner)

A term that appeared in 2014, often attributed to Vitalik Buterin (2014a). It refers to bitcoiners\* who believe Bitcoin should dominate all other CCs (described as “altcoins\*” or “shitcoins”), which are regarded as inferior or useless. They consider an environment with multiple competing CCs undesirable and believe all innovation and development in the crypto field should take place exclusively on Bitcoin. By extension, maximalist may also refer to ardent supporters of a specific cryptocurrency\* who reject all others.

## Monnaies digitales / Digital Money

A generic category covering currencies based on distributed ledger\* technology but not limited to cryptocurrencies\* (CCs). It encompasses many objects governed by the logic of signature or seal, depending on the existence of central actors possessing extraordinary rights over the protocol, the data and the network\*. In addition to CCs, we can distinguish within it units of account issued by private entities such as Tether, which are private digital currencies, and public currencies, with the advent of central bank digital currencies\* (CBDCs), in which trust rests on a public issuing authority. See the box in Chap. II.3.

## Nœud / Node

Generally speaking, this term encompasses the nonhuman actors and their human operators who participate in the network\*, communicating with their peers in accordance with the canonical rules of the relevant distributed ledger\* protocol. They may take different forms and, depending on these, participate in all or part of the processes involved in transaction\* processing and record production or verification: mining nodes\*, full nodes\*, etc.

## Nonce / Nonce

In cryptography\*, an arbitrary number (random or pseudorandom) intended to be used only once. In the case of Proof of Work\* functions, certain processes require a nonce to be supplied which, combined with the data block input into a hash function\*, yields a result with certain desired characteristics, making it much more difficult to create a target result than to verify it. For Bitcoin, this nonce is modified by transaction operators\* at each Proof of Work\* attempt until a record hash\* less than or equal to the difficulty target\* is obtained. Thus, the activity of transaction operators\* is to be the first to find the nonce which, combined with the initial data of the candidate record\*, yields a valid hash\*. Nonce may have a different meaning in the case of Ethereum, since in addition to its previous meaning, it also corresponds to the numbering of transactions\* carried out and processed by a wallet account.

## Passerelle / Gateway

Encompasses all actors that provide an interface between the distributed ledger\* protocol system and the outside world. These include crypto-fiat exchanges offering a monetary gateway, but also many other services, such as ledger explorers\*.

## Preuve de travail\* / Proof of Work (PoW\*)

A process requiring the resolution of a cryptographic challenge: obtaining a cryptographic hash of a given difficulty level. For ledger\* protocols whose consensus is based on Proof of Work, this process is called “mining,” and the operators carrying it out are “miners.”

## Portefeuille / Wallet

Client software capable of generating, storing and administering cryptographic key pairs for holding and transferring one's CCs and digital assets.

## Protocole informatique / Protocol

A set of standardized rules and procedures enabling networked\* machines to communicate with one another. It determines the operating modalities of a given system.

## Problème de double dépense / Double-spending Problem

A problem faced by all digital currencies. It corresponds to a fraudulent act whereby a unit of account, because it is digital, can be falsified and duplicated and can be spent more than once. As with counterfeit money, such a practice may increase the money supply and erode users' trust in the payment system.

## Récompense d’enregistrement / Block Reward

A reward in the native unit of account\* received by a transaction operator\* whose candidate record\* becomes canonical by being incorporated into the ledger\*. It plays the role of monetary creation, remunerating actors in return for the work of processing and securing transactions\* and the ledger.

## Registre / Ledger

At any given moment, the set of authoritative records stored in a substantial proportion of the nodes\* participating in the network\*. A ledger consists of a series of different records storing information relating to transactions\* taking place on the network\*. Records incorporated into such a ledger are unlikely to be deleted or modified, and are regarded as final. See payment finality\*.

## Réorganisation d’enregistrement / Record Reorganization

A normal event in any distributed ledger\* protocol in which a node of the network\* discovers that another valid record exists alongside the one it is following. Through the consensus algorithm and following a new cycle of record production, this alternative version of the ledger\* becomes canonical for everyone, excluding one or more previously included records, which are said to be “orphaned.” The 51% attack that Nakamoto discusses at length relates to a critical case of this phenomenon in which an entity possessing more than 51% of the computing power can secretly prepare a valid competing history heavier than that currently regarded as canonical, in order to profit from the cancellation of transactions\* performed in the orphaned history. See Appendix V.5.

## Réseau\* / Network

All human or nonhuman actors and interconnected processes that implement a communication protocol between different machines or nodes\*, enabling them to exchange information. The most widespread networks operate in so-called “client/server” communication mode, where a computer and its user—the client—request information by sending a query to a central server that possesses it and sends it back. Web browsers and the great majority of websites are examples. Other forms exist, such as peer-to-peer\* networks\*.

## Réseau pair-à-pair / Peer-to-peer Network

A network\* where the nodes\* participating in information exchange are, unlike in “client/server” mode, alternately client and server, requester and supplier. Each node\* is on an equal footing with the other nodes\* forming the network\*, and they are therefore peers. There is no longer a single actor possessing information that a multitude of users wish to access, because the information is replicated on a multitude of nodes\*.

## Résistance à la censure / Censorship Resistance

Refers to the inability of an actor or cartel unilaterally and arbitrarily to: (i) modify the protocol rules; (ii) block or censor transactions\*; and (iii) seize an account or freeze assets.

## Script à exécution programmatique / Programmatically Executed Script

A computer script which, when triggered by a particular message, is executed by the distributed ledger\* protocol. When the code can operate according to the expectations of the parties involved, the deterministic nature of its execution reduces the level of trust required of individual participants in their mutual interactions. They are commonly called “Smart Contracts\*” because of the ability of scripts to replace certain contractual or fiduciary relationships, such as custody or escrow, with code. They are, however, neither autonomous nor adaptive (“intelligent”), still less a contract in the legal sense of the term.

## Signature cryptographique / Cryptographic Signature

Based on asymmetric cryptography\*, this type of signature allows the possession of a set of data to be mathematically verified, provided that the user keeps secret the private key used to sign their transactions\*. See Appendix V.1.

## Sortie de transaction non dépensée / Unspent Transaction Output (UTXO)

The form taken by units of account received but not yet spent in distributed ledger\* protocol systems that, like Bitcoin, operate with this type of architecture: here, the state of the endogenous data\* structure contained in the ledger\* at a given instant T represents the collection of all existing UTXOs\*. Thus, a transaction\* corresponds to an authenticated transfer of one or more UTXOs\* (which are at the output of the transaction\*) and results, as output, in a UTXO\* received by the recipient (an input for them). Other architectures may be chosen for tracking the state of the data structure, such as Ethereum's account-based model\*.

## Modèle basé sur compte / Account-based Model

The account-based model, like the UTXO\*-based model, is used principally to track the state of the data structure. Here, however, as with a traditional bank account, at a given instant T the distributed ledger\* protocol system records balances for each account. An authenticated transaction\* then corresponds to a transfer reducing the sender's balance by the same amount as the recipient receives in their account. Ethereum's choice is explained by the fact that, in addition to personal accounts—or externally owned accounts (EOAs)—controlled by a private key, there are accounts controlled by a contract command/code (smart contracts\*, SCs). The account-based model thus meets specific needs and allows an increase in the smart contract\* execution capacity of the distributed ledger\* protocol making this choice (greater simplicity, space savings and increased fungibility).

## Système de protocole de registre distribué / DLT System

An electronic recordkeeping system enabling a network\* of independent participants to establish consensus on an authoritative ordering of cryptographically validated transactions\*. Records are made persistent by the replication of data on a multitude of nodes\*, and tamper-evident by the cryptographic links connecting them (the hashes\*). The shared result of the reconciliation/consensus process constitutes a canonical, authoritative transaction ledger\*.

## Système de protocole de registre fermé (ou avec autorisation) / Permissioned System

The “classical” type of distributed ledger\* protocol, because it was the first to be developed. This system fits the general definition of DLT; shared recordkeeping\* is not open to everyone and only formally recognized and authorized participants may participate. This selection is made by the competent authority or authorities—the entity or entities that design and deploy the system—and written into the software code supplied by the administrators.

## Système de protocole de registre ouvert (ou sans autorisation) / Permissionless System

The distributed ledger\* protocol underlying what we consider and describe as CCs. In this type of system, shared recordkeeping\* is open to everyone without any entity or group being granted any privilege by the protocol.

## Temps d’enregistrement / Block Time

Record or block time refers to the average time necessary to create (or mine) a new block on the blockchain and complete a transaction\* processing cycle. For Bitcoin, the average block time is around 10 minutes.

## Tolérance à la partition / Partition Tolerance

A property sought by any distributed computing system, ensuring that no failure of one or more nodes—except a total outage of the network\*—prevents the system from responding correctly.

## Traitement des transactions / Transaction Processing

All processes that specify the mechanisms for updating the ledger. They determine: (i) which participants have the right to update the shared set of authoritative records (without authorization in open systems and with formal authorization in private or consortium systems); and (ii) how participants reach consensual agreement on the implementation of this update. Also called “mining.”

## Transaction / Transaction

Refers to any proposed change to the ledger; it is not necessarily of an economic nature (a transfer of value). A transaction\* may be either unconfirmed (not included in the ledger, still only in the mempool) or confirmed (included in the ledger). A single transaction\* may contain a multitude of distinct transactions\*: different recipients, different modifications to the ledger, etc.

## Validation / Validation

All processes required to ensure that actors independently arrive at the same conclusion regarding the state of the ledger. This includes verifying the validity of unconfirmed transactions\*, verifying records, whether they are confirmed or not, and auditing the state of the system.

## Validation indépendante / Independent Validation

Refers to the capacity of the distributed ledger\* protocol system to enable each participant independently to verify the state of transactions\* and the integrity of the system.

**Appendices**

[Open the full index of appendices in the English PDF](../pdf/ROLLAND_Mael_Beyond_the_Codes_EN.pdf#page=393) · [Bibliography](../pdf/ROLLAND_Mael_Beyond_the_Codes_EN.pdf#page=342)
