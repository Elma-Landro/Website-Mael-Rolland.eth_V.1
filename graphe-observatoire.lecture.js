// Une vue de lecture sans écriture sur la v116. Les clés courtes des parcours
// sont contrôlées au démarrage. Les liens publics utilisent les ID complets.
(function (env) {
  'use strict';
  const pdfHref = page => Number.isInteger(page) && page >= 1 && page <= 454
    ? 'assets/pdf/ROLLAND_Mael_These_Complete.pdf#page=' + (page + 1) : null;
  // Documentary sources are links, never markup. Refuse non-HTTP schemes,
  // credentials and syntactically invalid URLs, including in relation evidence.
  function externalUrl(value) {
    if (typeof value !== 'string' || !/^https?:\/\//i.test(value)) return null;
    try {
      const url = new URL(value);
      return ['https:','http:'].includes(url.protocol) && url.hostname && !url.username && !url.password ? url : null;
    } catch { return null; }
  }
  function element(doc, tag, attrs={}, ...children) {
    const node=doc.createElement(tag);
    for(const [key,value] of Object.entries(attrs)) node.setAttribute(key,String(value));
    node.append(...children.flat(Infinity).filter(x=>x!=null));
    return node;
  }
  function fragment(doc, ...children) {
    const node=doc.createDocumentFragment();
    node.append(...children.flat(Infinity).filter(x=>x!=null));
    return node;
  }
  const fold = text => text.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '')
    .replace(/œ/g,'oe').replace(/[^a-z0-9]+/g,' ').trim();
  const routes = [
    ['923f4b0f','Les deux crises','Two crises'], ['6baa8059','Infrastructures','Infrastructure'],
    ['de6da7fa','Monétisation','Monetisation'], ['a444085b','Gouvernance','Governance'],
    ['a078b1b2','Plan de la thèse','Thesis outline']
  ];
  const start = routes[0][0];
  const entryRoutes = new Set(routes.map(([key])=>key));
  // Une priorité d'affichage ne peut créer un lien absent du graphe.
  const picks = {
    '923f4b0f':['db9a125c','e2cdb978'],
    'db9a125c':['44e842cd','68c65928','a22f20ae','9c3c6d95','143db183','73712fc1'],
    'e2cdb978':['5cf3c3e7','73b638dd','ed7b68ee','cf8cf57a','a444085b','e22205f3'],
    '6baa8059':['d35d720e','2956b3b8','ccc4ed32','179eaeed','a078b1b2'],
    'de6da7fa':['c74c47ca','b5d55107','1457c3a1','c9c3add8','9e4e4669','55b52150'],
    'a444085b':['a432cc76','92b00fd0','fba623af','e2cdb978','d35d720e','2956b3b8'],
    'fba623af':['ac80b824','e22205f3','a444085b','a078b1b2'],
    '6b64e268':['ae7be15c','e277c6d6','a078b1b2'],
    'a078b1b2':['df405dcd','a2c452a7','5b5935bc','444d654c','6b64e268'],
    'a22f20ae':['db9a125c','73b638dd','5d620327','2f54deb5','89663a26','0c0929e6'],
    '73b638dd':['e2cdb978','a22f20ae','11991548','a078b1b2'],
    'ed7b68ee':['c4eab4f4','f4ff53b0','e2cdb978','cf8cf57a','d337ebdb','4ceab8fe'],
    'd35d720e':['c74c47ca','db9a125c','5d620327','6baa8059','a444085b','a34001a6'],
    '2956b3b8':['b5d55107','e2cdb978','4ceab8fe','6baa8059','a444085b','6c2bbf0e']
  };
  const labels = {
    '923f4b0f':'Deux crises de gouvernance','db9a125c':'Bitcoin','e2cdb978':'Ethereum',
    'a22f20ae':'Gouvernance à huis clos','73b638dd':'Gouvernance publique et ouverte',
    'de6da7fa':'Monétisation','92b00fd0':'Communauté de paiement','fba623af':'Règle et discrétion',
    'a2c452a7':'I · Infrastructures','5b5935bc':'II · Monétisation','444d654c':'III · Les crises',
    'c74c47ca':'Unité de compte BTC','b5d55107':'Unité de compte ETH','9c3c6d95':'Signalement',
    '143db183':'Évaluation à huis clos','73712fc1':'Correctif','896a139f':'Révélation publique',
    '4d915f21':'Sécession et Ethereum Classic','1457c3a1':'Liquidité du marché Bitcoin',
    'c9c3add8':'Passerelles','cf8cf57a':'Débat sur le hard fork','179eaeed':'I.1 · Bitcoin définit son monde'
  };
  const milestones = {db9a125c:'CVE-2018-17144',e2cdb978:'Hard fork · juillet 2016'};
  const chapters = {df405dcd:'intro',a2c452a7:'ch1','5b5935bc':'ch2','444d654c':'ch3','6b64e268':'ccl'};
  // Pistes de lecture proposées, distinctes des citations. La page imprimée
  // ouvre le contexte de la discussion, sans qualifier une notice de preuve.
  const notes = {
    '923f4b0f':['Qui peut changer les règles ?', 'En septembre 2018, quelques développeurs de Bitcoin Core organisent à huis clos la correction d’une faille. Deux ans plus tôt, après l’attaque de The DAO, les participants à Ethereum débattent publiquement d’une intervention sur le protocole. Qui peut décider, et qui peut refuser la décision ?',33,'ch3'],
    'db9a125c':['Bitcoin · septembre 2018','Un participant signale une faille à des développeurs de Bitcoin. Quand le risque de création monétaire indue apparaît, il faut faire adopter le correctif sans dévoiler trop tôt toute la portée du problème. Suivez la circulation de l’information, du signalement à la révélation publique.',224,'ch3'],
    'e2cdb978':['Ethereum · juillet 2016','La faille concerne le contrat The DAO. Faut-il modifier les règles d’Ethereum pour permettre la restitution des fonds ? Le désaccord porte désormais sur l’évolution du protocole. Après la bifurcation, une partie des participants maintient la chaîne qui prendra le nom d’Ethereum Classic.',322,'ch3'],
    'ed7b68ee':['The DAO','En juin 2016, une attaque détourne une partie des fonds réunis par The DAO. La vulnérabilité du contrat et la controverse sur une intervention dans le protocole Ethereum se situent à deux niveaux distincts.',301,'ch3'],
    '4d915f21':['Ethereum Classic','Comment la chaîne minoritaire continue-t-elle d’exister après la bifurcation ? L’ouverture de marchés pour l’ETC permet de suivre le rôle des bourses d’échange dans cette continuité.',325,'ch3'],
    '6baa8059':['De quoi dépend un paiement ?', 'Pour qu’une unité circule, des logiciels doivent être entretenus, des transactions relayées et des échanges organisés. Le premier chapitre suit la constitution de ces infrastructures autour de Bitcoin, puis d’Ethereum.',52,'ch1'],
    'de6da7fa':['Comment font-elles monnaie ?', 'Qui accepte de compter en bitcoins ou en ethers, et à quelles conditions peut-on s’en servir pour régler une dette ? Les usages en compte et en paiement conduisent à examiner les commerces, les passerelles de change et la liquidité des marchés.',142,'ch2'],
    'a444085b':['Qui gouverne le protocole ?', 'Les règles inscrites dans le code organisent les paiements. Qui peut les interpréter, les entretenir ou les modifier lorsqu’elles sont contestées ? La thèse suit les accords entre plusieurs centres de décision et les désaccords qui subsistent entre eux.',335,'ccl'],
    'fba623af':['La règle et la discrétion','Les règles du protocole encadrent les opérations. Leur interprétation et leur modification engagent des collectifs qui peuvent se diviser. Cette distinction permet de suivre le passage de la gouvernance par l’infrastructure à la gouvernance sur l’infrastructure.',335,'ccl'],
    'a078b1b2':['Au-delà des codes','Maël Rolland, EHESS, 2024. Du développement des infrastructures aux usages monétaires, puis aux crises de Bitcoin et d’Ethereum, ouvrez un chapitre pour retrouver ses sections et poursuivre dans le lecteur.',15,'intro'],
    'a22f20ae':['La gouvernance à huis clos','Dans le cas de Bitcoin, la confidentialité temporaire limite la publicité du diagnostic. La correction dépend ensuite de ceux qui adoptent la nouvelle version du logiciel.',283,'ch3'],
    '73b638dd':['La gouvernance publique et ouverte','À qui revient la décision de modifier Ethereum ? Les prises de position publiques, la mise à disposition de logiciels et le maintien de deux chaînes donnent à voir plusieurs formes de participation.',322,'ch3'],
    '68c65928':['Crise de vulnérabilité','Que se passe-t-il quand le code autorise une opération que les participants jugent contraire aux règles qu’ils pensaient partager ? La faille de Bitcoin Core permet d’étudier cet écart.',224,'ch3'],
    '5cf3c3e7':['Crise d’évolution','Que se passe-t-il quand une intervention souhaitée par une partie des participants suppose de modifier les règles du protocole ? Dans le cas d’Ethereum, le débat porte sur le traitement des suites de l’attaque de The DAO.',322,'ch3']
  };

  const locating = new Set(['appears in section','cited in','has chapter','chapter of','section of','has section']);
  const documentary = new Set(['Reference','SourceQuote','PrimarySource','Corpus']);
  function family(from,to,predicate) {
    if (locating.has(predicate)) return 'text';
    if (documentary.has(from.kind)||documentary.has(to.kind)) return 'sources';
    return 'work';
  }
  function prepare(data) {
    // Exclusion counts describe each projection, not its format: the
    // documentary index and the main graph can legitimately differ.
    if (!data || data.version !== 'v116' || data.projectionFormat !== 'consultation-projection-v2' ||
        !['reviewOmitted','supplementOmitted','policyOmitted','collapsedRelations'].every(k=>Number.isSafeInteger(data[k]) && data[k]>=0) ||
        !['nodes','links','anchors','reviewedLinks','observatoireCandidateLinks'].every(k=>Array.isArray(data[k])) ||
        !['observatoireRouteEvents','candidate_node_map','candidate_relation_evidence'].every(k=>data[k] && typeof data[k]==='object' && !Array.isArray(data[k])))
      throw Error('Index de consultation incompatible');
    const byId = new Map(), byKey = new Map();
    const candidates = new Set(data.observatoireCandidateLinks.map(x=>JSON.stringify(x)));
    const nodes = data.nodes.map(([id,kind,name,basis,extra=[],page]) => {
      if (typeof id!=='string' || !/^[a-f0-9]{32}$/.test(id) || typeof kind!=='string' || typeof name!=='string' ||
          !Array.isArray(extra) || !extra.every(x=>typeof x==='string') || (page!=null&&!pdfHref(page)))
        throw Error('Fiche de consultation invalide');
      const key = id.slice(0,8);
      if (byKey.has(key)) throw Error('Préfixe ambigu');
      if (!['piste-v2','terme-localise','page-localisee','acteur-public-revu','repere-public-revu','reference-mention'].includes(basis)) throw Error('Statut de consultation inconnu');
      if ((kind==='SourceQuote') !== (basis==='page-localisee' && !!pdfHref(page))) throw Error('Repère incohérent');
      const node = {id,key,kind,types:[kind,...extra],name,selectionBasis:basis,page,observatoire:data.observatoireRouteEvents[id]||data.candidate_node_map[id],edges:[],
        search:fold([name,labels[key],milestones[key],notes[key]?.[0],data.observatoireRouteEvents[id]?.event_id,id].join(' '))};
      byId.set(id,node);
      byKey.set(key,node);
      return node;
    });
    const reviewed = new Map(data.reviewedLinks.map(([i,j,predicate,pages])=>[JSON.stringify([i,j,predicate]),pages]));
    if (reviewed.size!==data.reviewedLinks.length) throw Error('Repères de relation non uniques');
    for (const [i,j,predicate] of data.links) {
      const from=nodes[i], to=nodes[j];
      if (!Number.isInteger(i)||!Number.isInteger(j)||!from||!to||typeof predicate!=='string') throw Error('Un lien sort du périmètre de consultation');
      const group=family(from,to,predicate);
      // The projection has already withheld the review trace. Other labels
      // remain provisional; absence from that trace is not verification.
      const pages=reviewed.get(JSON.stringify([i,j,predicate]));
      if (pages && (!pages.length || pages.some(p=>!pdfHref(p)))) throw Error('Repères de relation invalides');
      if (pages) reviewed.delete(JSON.stringify([i,j,predicate]));
      const experimental=candidates.has(JSON.stringify([from.id,to.id,predicate])); const evidence=data.candidate_relation_evidence[[from.id,to.id,predicate].join('|')]?.sources||[];
      from.edges.push({other:to,out:true,predicate,group,pages,experimental,evidence});
      to.edges.push({other:from,out:false,predicate,group,pages,experimental,evidence});
    }
    if (reviewed.size) throw Error('Relation relue absente de la carte');
    const anchors = new Map(data.anchors.map(([id,entity,source])=>[id,{node:byId.get(entity),source:byId.get(source)}]));
    if (!routes.every(([key])=>byKey.has(key))) throw Error('Parcours de consultation incomplet');
    return {nodes,byId,byKey,anchors};
  }
  function search(model,text) {
    const q=fold(text);
    if (!q) return [];
    const words=q.split(' '), ranked=[[],[],[]];
    for (const n of model.nodes) {
      if (!words.every(w=>n.search.includes(w))) continue;
      const name=fold(n.name);
      ranked[name===q || n.id===q ? 0 : name.startsWith(q) || milestones[n.key] ? 1 : 2].push(n);
    }
    return ranked.flat();
  }
  function neighbors(node) {
    const available=new Map();
    const order=node.kind==='Chapter'||node.kind==='ThesisSection' ? ['text','work','sources'] : ['work','sources','text'];
    for (const group of order) for (const e of node.edges) {
      if (e.group!==group || (e.other.kind==='SourceQuote' && !e.other.page)) continue;
      available.set(e.other.key,e.other);
    }
    if (picks[node.key]) {
      const proposed = picks[node.key].map(k=>available.get(k)).filter(Boolean);
      // A filtered-out editorial preference must not empty a reading card.
      // Fill unused slots only with neighbours connected in the projection;
      // never invent a graph edge to preserve a favourite reading route.
      const limit = Math.min(6,picks[node.key].length);
      if (node.key===start) return proposed; // the opening graph is exactly two cases
      for (const candidate of available.values()) {
        if (proposed.length>=limit) break;
        if (!proposed.some(n=>n.id===candidate.id)) proposed.push(candidate);
      }
      return proposed;
    }
    return [...available.values()].slice(0,6);
  }
  function scene(node,mobile) {
    const points=[],lines=[],opening=entryRoutes.has(node.key);
    function add(n,x,y,style,parent) {
      const reviewed = !!parent && parent.n.edges.some(e=>e.other===n && e.pages?.length&&!e.experimental);
      const experimental = !reviewed && !!parent && parent.n.edges.some(e=>e.other===n && e.experimental);
      // Toutes les connexions dessinées sur les cinq parcours d’ouverture sont
      // relues. Conserver les autres cartes comme raccourcis, sans dessiner de fil.
      const shortcut = !!parent && opening && !reviewed && !experimental;
      const point={n,x,y,style:shortcut?(style+' shortcut').trim():style,shortcut};
      points.push(point);
      if (parent && !shortcut) lines.push({from:parent,to:point,reviewed,experimental});
      return point;
    }
    const core=add(node,50,50,'core'), others=neighbors(node);
    if (node.key===start) {
      const seen = new Set([node.id,...others.map(n=>n.id)]);
      others.forEach((n,i)=>{
        const color=i?'b':'a';
        const hub=add(n,mobile?50:i?83:17,mobile?(i?70:30):50,'hub '+color,core);
        neighbors(n).filter(leaf=>!seen.has(leaf.id)).slice(0,2).forEach((leaf,j)=>{
          seen.add(leaf.id);
          if (mobile) add(leaf,j?74:26,i?90:10,color,hub);
          else add(leaf,i?83:17,j?84:16,color,hub);
        });
      });
    } else {
      const slots=mobile ? [[25,15],[75,15],[25,85],[75,85]] : [[16,16],[84,16],[16,84],[84,84],[16,50],[84,50]];
      if (others.length===1) slots[0]=mobile?[50,16]:[16,50];
      if (others.length===2) slots.splice(0,2,...(mobile?[[50,16],[50,84]]:[[16,50],[84,50]]));
      if (others.length===3) slots[2]=[50,84];
      if (!mobile && node.key==='a078b1b2') slots.splice(0,5,[16,16],[16,50],[16,84],[84,16],[84,84]);
      others.slice(0,slots.length).forEach((n,i)=>add(n,...slots[i],'',core));
    }
    return {points,lines};
  }
  function select(model,query) {
    const anchor=model.anchors.get(query.get('anchor'));
    const node=anchor?.node || model.byId.get(query.get('node'));
    return {node:node||model.byKey.get(start),source:anchor?.source,missing:!node&&(query.has('anchor')||query.has('node'))};
  }
  // Libellés de consultation uniquement. Les types et prédicats du jeu de données restent accessibles.
  const roles={
    Argument:'Argument de la thèse',NativeFormula:'Expression d’acteur',GovernanceConflict:'Controverse',
    PrimarySource:'Source d’enquête',SourceQuote:'Repère documentaire',CoreConcept:'Concept central',
    CrisisEvent:'Épisode de crise',NarrativeCluster:'Récit',Reference:'Référence',Person:'Personne',
    Organization:'Organisation',ThesisSection:'Section',InfrastructureEvent:'Événement',Protocol:'Protocole',
    StakeholderCategory:'Catégorie d’acteurs',Capability:'Capacité',ActorNonHuman:'Acteur non humain',
    Chapter:'Chapitre',DoctoralThesis:'Thèse',GovernanceProcess:'Processus de gouvernance',
    TheoreticFramework:'Cadre théorique',Method:'Méthode',AcademicWork:'Travail universitaire',
    ProtocolChange:'Modification du protocole',ProtocolProposal:'Proposition',CrisisPhase:'Phase de crise',
    ActorGroup:'Groupe d’acteurs',AnalyticClaim:'Proposition analytique',GovernanceArena:'Arène de gouvernance'
  };
  const verbs={
    'appears in section':'mention dans la section','cited in':'citation dans','part of':'fait partie de',
    'source of':'source de','belongs to domain':'relève du domaine','contributes to':'contribue à',
    'applied to':'appliqué à','has concept':'mobilise le concept','occurs in':'survient dans',
    'mentions actor':'mentionne','created':'a créé','cites':'cite','authored':'a écrit',
    'has section':'comprend la section','section of':'section de','affiliated with':'affiliation à',
    'operates_in':'exerce dans','demonstrates':'démontre','collected by':'recueilli par',
    'evidenced by':'documenté par','has crisis':'connaît la crise','supports concept':'étaye le concept',
    'introduces capability':'introduit la capacité','governance':'gouvernance','in tension with':'en tension avec',
    'inspired by':'inspiré de','enables':'permet','component of':'composant de','exemplified by':'illustré par',
    'refuted by':'réfuté par','participates in':'participe à','precursor of':'précurseur de',
    'mobilizes':'mobilise','contains segment':'comprend le segment','followed by':'suivi de',
    'initiated by':'initié par','has governance process':'processus de gouvernance associé','governed object':'objet gouverné','held in':'arène','alternative proposal':'proposition alternative',
    'has chapter':'comprend le chapitre','chapter of':'chapitre de','studies case':'étudie le cas','subcategory of':'sous-catégorie de'
  };
  function ui(model, english, doc=env.document) {
    const roleOf=kind=>english?kind:(Object.hasOwn(roles,kind)?roles[kind]:kind);
    const t=(fr,en)=>english?en:fr;
    const el=(tag,attrs,...children)=>element(doc,tag,attrs,...children);
    const frag=(...children)=>fragment(doc,...children);
    const url=n=>(env.location?.protocol==='file:'?'#node=':'graphe-observatoire.html?node=')+encodeURIComponent(n.id)+(english?'&lang=en':'');
    const link=(n,cls,body,attrs={})=>n?el('a',{href:url(n),class:cls,'data-node':n.id,...attrs},body):null;
    const pdfLink=(href,body)=>href?el('a',{target:'_blank',rel:'noopener',href},body):null;
    const note=body=>el('p',{class:'note'},body);
    function documentaryLink(value) {
      const safe=externalUrl(value);
      return safe?el('a',{target:'_blank',rel:'noopener noreferrer',href:safe.href},t('Source documentaire','Documentary source')+' · '+safe.hostname+' ↗'):null;
    }
    function drawing(view) {
      const svgNS='http://www.w3.org/2000/svg',svg=doc.createElementNS(svgNS,'svg');
      svg.setAttribute('aria-hidden','true');
      svg.setAttribute('viewBox','0 0 100 100');
      svg.setAttribute('preserveAspectRatio','none');
      for(const {from,to,reviewed,experimental} of view.lines) {
        const path=doc.createElementNS(svgNS,'path');
        path.setAttribute('class','branch-'+to.style.split(' ').pop()+' '+(experimental?'experimental-wire':reviewed?'reviewed-wire':'provisional-wire'));
        path.setAttribute('d','M'+from.x+' '+from.y+' L'+to.x+' '+to.y);
        svg.append(path);
      }
      const nodes=view.points.map(({n,x,y,style,shortcut})=>{
        const key=n.key,sub=milestones[key]?el('small',{},milestones[key]):null;
        const name=[el('span',{},n.observatoire?.catalogue?n.name:labels[key]||n.name),sub];
        const description=n.name+(shortcut?t(' · raccourci de lecture, sans lien affirmé',' · reading shortcut, no claimed relation'):'');
        const attrs={title:description,'aria-label':description};
        const point=style==='core'?el('button',{class:'node core','data-read':'',type:'button',...attrs},name):link(n,'node '+style,name,attrs);
        point.style.setProperty('--x',x+'%');
        point.style.setProperty('--y',y+'%');
        return point;
      });
      return frag(svg,nodes);
    }
    function sourceBlock(n) {
      if(!pdfHref(n.page))return note(t('Repère non inclus dans cette consultation.','Reading marker not included in this consultation.'));
      return frag(pdfLink(pdfHref(n.page),'PDF · p. '+n.page+' ↗'),note(t('Page localisée lors d’une première passe automatique. Aucune transcription n’est publiée ici ; vérifier le passage, son contexte et son attribution dans le PDF.','Page located by a first automated pass. No transcription is published here; check the passage, context and attribution in the PDF.')));
    }
    function detail(n,source) {
      const copy=notes[n.key],quote=n.kind==='SourceQuote';
      const kind=(copy?t('Piste de lecture','Reading note'):t('Fiche de travail','Working entry'))+' · '+n.types.map(roleOf).join(' · ');
      const heading=[el('p',{class:'kicker'},kind),el('h2',{tabindex:'-1',id:'name',lang:'fr'},n.observatoire?.catalogue?n.name:copy?.[0]||n.name)];
      const text=copy?.[1];
      const paragraph=quote?sourceBlock(n):text?el('p',{lang:'fr'},text):note(t('Fiche limitée à un libellé et des liens de travail. Les autres données ne figurent pas dans cette projection.','Entry limited to a name and working links. Other data is not included in this projection.'));
      const labelBasis = n.observatoire?.candidate?t('Nœud candidat de l’Observatoire · non arbitré','Observatoire candidate node · pending review'):{
        'piste-v2':t('Périmètre éditorial proposé · à relire','Editorial scope proposal · under review'),
        'terme-localise':t('Libellé retrouvé dans le PDF · lien à vérifier','Name matched in PDF · links need checking'),
        'page-localisee':t('Repère de page · pas une citation','Page marker · not a quotation'),
        'acteur-public-revu':t('Acteur public repéré dans le contexte historique de la thèse','Public actor located in the historical thesis context'),
        'repere-public-revu':t('Repère historique ou documentaire relu dans son contexte','Historical or documentary marker reviewed in context'),
        'reference-mention':t('Mention auteur–année localisée · ni édition ni attribution vérifiées','Author–year mention located · edition and attribution not verified')
      }[n.selectionBasis];
      const chapter=copy?.[3]||chapters[n.key],links=[];
      if(n.observatoire){const o=n.observatoire;
        if(o.catalogue && typeof o.event_id==='string')links.push(el('a',{href:'observatoire-recherche.html#'+encodeURIComponent(o.event_id)},t('Observatoire · retour à la fiche','Observatoire · back to event')));
        for(const p of o.pages)if(Number.isInteger(p.leaf)&&p.leaf>=1&&p.leaf<=455)links.push(pdfLink('assets/pdf/ROLLAND_Mael_These_Complete.pdf#page='+p.leaf,t('Contexte dans la thèse','Thesis context')+' · p. '+p.label+' ↗'));
        for(const u of o.sources)if(externalUrl(u))links.push(documentaryLink(u));
      }
      if(n.page&&!quote)links.push(pdfLink(pdfHref(n.page),t('Contexte dans le PDF','PDF context')+' · p. '+n.page+' ↗'));
      if(copy)links.push(pdfLink(pdfHref(copy[2]),t('Thèse','Thesis')+' · p. '+copy[2]+' ↗'));
      if(chapter)links.push(el('a',{href:'lecteur.html?chapter='+encodeURIComponent(chapter)+(english?'&lang=en':'')},t('Ouvrir le lecteur','Open reader')));
      const processByCase={db9a125c:'44e842cd',ed7b68ee:'cf8cf57a',c4eab4f4:'cf8cf57a',e2cdb978:'cf8cf57a'};
      if(processByCase[n.key]&&model.byKey.has(processByCase[n.key]))links.push(link(model.byKey.get(processByCase[n.key]),'route',t('Suivre le processus et les acteurs','Explore the process and actors')));
      if(n.key==='a444085b'&&model.byKey.has('0c6543e3'))links.push(link(model.byKey.get('0c6543e3'),'route',t('Guerre des blocs · repère','Blocksize debate · marker')));
      if(n.key===start)links.push(el('a',{href:t('crisis-fr.html','crisis.html')},t('Comparer les cas','Compare cases')+' →'));
      if(n.key==='a078b1b2')for(const key of picks[n.key]){
        const cn=model.byKey.get(key);
        if(cn)links.push(link(cn,'route',labels[key]||cn.name));
      }
      if(n.key==='e2cdb978')links.push(link(model.byKey.get('4d915f21'),'route',t('Suivre Ethereum Classic','Follow Ethereum Classic')));
      if(n.key==='a444085b')links.push(link(model.byKey.get('fba623af'),'route',t('Par et sur le protocole','Rules and discretion')));
      const anchor=source&&source!==n?[el('hr',{}),el('p',{class:'kicker'},t('Depuis le lecteur','From the reader')),sourceBlock(source)]:null;
      const actualKeys = new Set(n.edges.map(e=>e.other.key));
      const neutralOpening = entryRoutes.has(n.key)?scene(n,false).points.filter(p=>p.shortcut).map(p=>p.n.key):[];
      const retainedSuggestions = [...new Set([...(picks[n.key]||[]).filter(key=>!actualKeys.has(key)&&model.byKey.has(key)),...neutralOpening])];
      const shortcuts = retainedSuggestions.length ? [el('hr',{}),note(t('Autres fiches proposées dans la V2 · raccourcis de lecture sans relation affirmée','Other entries proposed in V2 · reading shortcuts without a claimed relation')),el('div',{class:'sources'},retainedSuggestions.map(key=>link(model.byKey.get(key),'route',labels[key]||model.byKey.get(key).name)))]:null;
      const o=n.observatoire, event=o?el('p',{},t(o.catalogue?'Événement du catalogue':'Nœud candidat hors comptage',o.catalogue?'Catalogue event':'Candidate node outside counts')+(o.event_id?' '+o.event_id:'')+(n.kind==='Organization'&&!o.date?'':' · '+(o.date||t('Date non établie','Date not established')))+(o.date_end?' – '+o.date_end:'')+(n.kind==='MonetaryObject'&&o.date?' · '+t('séparation protocolaire, non preuve de monétisation','protocol separation, not proof of monetisation'):'')):null;
      return frag(heading,note(labelBasis),event,paragraph,links.some(Boolean)?el('div',{class:'sources'},links):null,shortcuts,anchor);
    }
    const names={work:t('Relations de travail','Working relations'), sources:t('Sources et extraits','Sources and excerpts'),text:t('Repères dans la thèse','Thesis references')};
    function relations(n) {
      const output=[];
      for(const group of ['work','sources','text']){
        const edges=n.edges.filter(e=>e.group===group);
        if(!edges.length)continue;
        const message={
          work:t('Les liens relus sont accompagnés de leurs pages. Les autres libellés de travail restent à vérifier et la navigation n’établit pas de causalité.','Reviewed links carry page pointers. Other working labels need checking; navigation does not establish causation.'),
          sources:t('Un renvoi à une source ne suffit pas à valider une interprétation.','A reference alone does not establish an interpretation.'),
          text:t('Ces liens situent une mention ou une partie du texte.','These links locate mentions or sections in the text.')
        }[group];
        const rows=edges.map(({other,predicate,out,pages,experimental,evidence})=>{
          const verb=english?predicate:(Object.hasOwn(verbs,predicate)?verbs[predicate]:predicate);
          if(pages){
            const context=experimental?t('Relation documentaire proposée (à arbitrer) · ','Proposed documentary relation (pending review) · '):['exemplified by','studies case','applied to','has concept','has chapter','chapter of'].includes(predicate)?t('Relation relue dans le contexte de la thèse · ','Relation reviewed in the thesis context · '):t('Relation relue dans le contexte historique · ','Relation reviewed in historical context · ');
            const label=context+verb+t(out?' · sortante':' · entrante',out?' · outgoing':' · incoming');
            const sources=[pages.map(p=>pdfLink(pdfHref(p),(experimental?t('Contexte PDF','PDF context'):'PDF')+' p. '+p+' ↗')),evidence.map(documentaryLink)];
            return el('div',{class:'relation-row'},link(other,'relation',[el('small',{},label),el('span',{lang:'fr'},other.name)]),el('div',{class:'reviewed-pages'},sources));
          }
          const label=(other.kind==='SourceQuote'||n.kind==='SourceQuote')?t('Rapprochement documentaire à vérifier','Documentary link to check'):t('Libellé de travail : ','Provisional label: ')+verb+t(' · à vérifier',' · to check');
          return link(other,'relation',[el('small',{},label),el('span',{lang:'fr'},other.name)]);
        });
        output.push(el('details',{},el('summary',{},names[group]+' ('+rows.length+')'),el('p',{},message),rows));
      }
      return frag(output);
    }
    function results(hits) {
      return frag(hits.length?hits.map(n=>link(n,'result',[el('small',{},roleOf(n.kind)+' · '+n.key),n.name])):el('p',{},t('Aucun résultat','No match')));
    }
    function tabs(node) {
      return frag(routes.map(([key,fr,en])=>link(model.byKey.get(key),'route',t(fr,en),key===node.key?{'aria-current':'page'}:{})));
    }
    function catalogue(){
      const groups=[
        [t('Acteurs publics','Public actors'),model.nodes.filter(n=>n.selectionBasis==='acteur-public-revu'||(n.selectionBasis==='repere-public-revu'&&['Organization','ActorGroup','GovernanceArena'].includes(n.kind)))],
        [t('Repères relus','Reviewed markers'),model.nodes.filter(n=>!n.observatoire&&n.selectionBasis==='repere-public-revu'&&!['Organization','ActorGroup','GovernanceArena'].includes(n.kind))],
        [t('Nœuds candidats de l’Observatoire','Observatoire candidate nodes'),model.nodes.filter(n=>n.observatoire?.candidate)],
        [t('Mentions auteur–année (sans lien d’attribution)','Author–year mentions (no attribution link)'),model.nodes.filter(n=>n.selectionBasis==='reference-mention')]
      ];
      return frag(groups.map(([title,entries])=>el('section',{},el('h2',{},title+' ('+entries.length+')'),entries.sort((a,b)=>a.name.localeCompare(b.name)).map(n=>link(n,'catalogue-link',n.name+(n.page?' · p. '+n.page:n.observatoire?.date?' · '+n.observatoire.date:''))))));
    }
    return {drawing,detail,relations,results,tabs,catalogue};
  }
  env.GrapheObservatoireLecture={prepare,search,scene,select,ui,notes,picks};
  if(!env.document)return;

  const $=id=>document.getElementById(id);
  const local=location.protocol==='file:';
  const params=()=>new URLSearchParams(local&&location.hash?location.hash.slice(1):location.search);
  const english=params().get('lang')==='en';
  const t=(fr,en)=>english?en:fr;
  const form=$('query').form, box=$('matches'), root=document.documentElement;
  const media=matchMedia('(max-width:570px)');
  if(english){
    root.lang='en';
    document.title='Experimental Observatoire graph · Maël Rolland';
    document.querySelector('h1').textContent='Experimental Observatoire graph';
    $('home').href='index.html';
    $('thesis').href='these.html';
    $('reader').href='lecteur.html?lang=en';
    $('theme').title='Switch theme';
    $('theme').setAttribute('aria-label','Switch theme');
    $('routes').setAttribute('aria-label','Starting points');
    $('map').setAttribute('aria-label','Graph');
    $('query').placeholder='The DAO, money, governance…';
    $('language').lang=$('language').hreflang='fr';
    for(const [id,value] of Object.entries({
      thesis:'Thesis',reader:'Reader','read-entry':'Read entry ↓',language:'FR',wip:'Work in progress',
      loading:'Loading the graph…','search-label':'Search entries in French',
      back:'← Back',
      'catalogue-title':'Public actors, historical markers and bibliographic mentions',
      method:'GRC20 · v116 · Partial consultation projection. Reviewed links have page pointers. Other working links need checking. The deposited thesis is the reference.'
    })) $(id).textContent=value;
    if ($('advanced')) $('advanced').textContent='Advanced workshop · private review';
  }
  try { if(localStorage.getItem('theme')==='dark')root.dataset.theme='dark'; }catch{}
  $('theme').onclick=()=>{
    root.dataset.theme=root.dataset.theme==='dark'?'light':'dark';
    try{localStorage.setItem('theme',root.dataset.theme);}catch{}
  };

  function startReader(model) {
    const render=ui(model,english);
    const edges = model.nodes.reduce((total,n)=>total+n.edges.length,0)/2;
    const reviewedCount=model.nodes.reduce((total,n)=>total+n.edges.filter(e=>e.pages&&!e.experimental).length,0)/2;
    const candidateCount=model.nodes.reduce((total,n)=>total+n.edges.filter(e=>e.experimental).length,0)/2;
    const candidateNodes=model.nodes.filter(n=>n.observatoire?.candidate).length, routeCount=model.nodes.filter(n=>n.observatoire?.catalogue).length;
    $('projection-summary').textContent=t(candidateNodes+' nœuds candidats · '+candidateCount+' relations documentaires proposées · '+routeCount+' fiches reliées au catalogue. Cette vue est distincte du graphe général.',''+candidateNodes+' candidate nodes · '+candidateCount+' proposed documentary relations · '+routeCount+' events linked to the catalogue. This view is separate from the main graph.');
    $('catalogue-entries').replaceChildren(render.catalogue());
    $('consultation-scope').textContent=t('Projection documentaire, travail en cours : '+model.nodes.length+' fiches ('+candidateNodes+' candidats), '+edges+' liens (dont '+reviewedCount+' relus historiquement et '+candidateCount+' propositions documentaires à arbitrer). Les autres liens restent provisoires.','Documentary work-in-progress projection: '+model.nodes.length+' entries ('+candidateNodes+' candidates), '+edges+' links ('+reviewedCount+' historically reviewed and '+candidateCount+' documentary proposals pending review). Other links remain provisional.');
    let current;
    function draw() {
      const view=scene(current,media.matches);
      $('drawing').replaceChildren(render.drawing(view));
      $('map-scope').textContent=view.points.length+t(view.points.length>1?' fiches':' fiche',view.points.length>1?' entries':' entry');
      $('hint').textContent=view.lines.some(l=>l.experimental)?t('Traits bleus : propositions documentaires à arbitrer. Traits pleins : relations historiquement relues. Pointillés : liens provisoires.','Blue lines: documentary proposals pending review. Solid lines: historically reviewed. Dashed lines: provisional links.'):entryRoutes.has(current.key)?
        t('Traits pleins : relations relues (pages dans les fiches). Cartes en pointillés sans trait : raccourcis de lecture.','Solid lines: reviewed relations (pages in entries). Dashed cards without a line: reading shortcuts.'):
        view.lines.length?t('Traits pleins : relations relues ; traits en pointillés : liens de travail à vérifier.','Solid lines: reviewed relations; dashed lines: working links to check.'):
        t('Aucun voisin affiché dans cette projection ; cela n’implique pas l’absence de relations dans le graphe de travail.','No neighbours displayed in this projection; working data may contain further links.');
    }
    function show(move) {
      const q=params();
      if((q.get('lang')==='en')!==english){location.reload();return;}
      const {node,source,missing}=select(model,q);
      current=node;
      $('notice').hidden=!missing;
      $('notice').textContent=missing?t('Ce repère n’est pas inclus dans la consultation. La comparaison des deux crises est affichée.','This marker is not included in the consultation. Showing the two crises.'):'';
      $('routes').replaceChildren(render.tabs(node));
      $('detail').replaceChildren(render.detail(node,source));
      $('list').replaceChildren(render.relations(node));
      $('back').hidden=!history.state?.grapheDepth&&node.key===start;
      const advanced=$('advanced');
      if(advanced){
        const ownerPage=advanced.dataset.ownerPage||advanced.getAttribute('href');
        advanced.dataset.ownerPage=ownerPage;
        advanced.href=ownerPage+(q.size?'?'+q:'');
      }
      if(english)q.delete('lang');else q.set('lang','en');
      $('language').href=local?'#'+(q.toString()||'lang=fr'):'graphe-observatoire.html'+(q.size?'?'+q:'');
      $('query').value='';
      box.hidden=true;
      draw();
      if(move){
        $('name').focus({preventScroll:true});
        $('map').scrollIntoView({block:media.matches?'start':'nearest'});
      }
    }
    function navigate(href) {
      try {
        history.pushState({grapheDepth:(history.state?.grapheDepth||0)+1},'',href);
      } catch {
        // Certains lecteurs de fichiers refusent pushState sur une URL locale.
        location.href=href;
        return;
      }
      show(true);
    }
    $('back').onclick=()=>{
      if(history.state?.grapheDepth)history.back();
      else navigate($('routes').querySelector('a').href);
    };
    env.addEventListener('popstate',()=>show(true));
    media.addEventListener('change',draw);
    function suggest(){
      const term=$('query').value;
      box.hidden=!term.trim();
      if(!box.hidden){
        const hits=search(model,term);
        box.replaceChildren(render.results(hits.slice(0,40)));
        if(hits.length>40)box.append(element(document,'p',{},t('Précisez la recherche pour voir les autres résultats.','Refine your search to see other results.')));
        box.scrollTop=0;
      }
    }
    $('query').oninput=$('query').onfocus=suggest;
    form.onsubmit=e=>{
      e.preventDefault();
      if(!box.hidden)box.querySelector('a')?.click();
    };
    form.onkeydown=e=>{
      if(e.key==='Escape'){$('query').focus();box.hidden=true;return;}
      if(!['ArrowDown','ArrowUp'].includes(e.key)||box.hidden)return;
      e.preventDefault();
      const items=[$('query'),...box.querySelectorAll('a')];
      const next=items.indexOf(e.target)+(e.key==='ArrowDown'?1:-1);
      items[(next+items.length)%items.length].focus();
    };
    document.addEventListener('focusin',e=>{if(!form.contains(e.target))box.hidden=true;});
    document.addEventListener('click',e=>{
      if(!form.contains(e.target))box.hidden=true;
      if(e.target.closest('[data-read]')){
        $('name').focus({preventScroll:true});
        $('detail').scrollIntoView({block:'nearest'});
        return;
      }
      const a=e.target.closest('a[data-node]');
      if(!a||e.defaultPrevented||e.button||e.ctrlKey||e.shiftKey||e.metaKey||e.altKey)return;
      e.preventDefault();
      navigate(a.href);
    });
    show(false);
    $('loading').hidden=true;
    $('explore').hidden=form.hidden=false;
  }
  async function load() {
    // No implicit raw-data fallback, even when a generated index is absent.
    if (!env.grapheObservatoireIndex) throw Error('Projection de consultation absente');
    return env.grapheObservatoireIndex;
  }
  load().then(prepare).then(startReader).catch(error=>{
    console.error(error);
    const retry=element(document,'button',{type:'button'},t('Réessayer','Retry'));
    $('loading').replaceChildren(element(document,'p',{},t('La projection de consultation est indisponible. Ouvrir la thèse depuis l’en-tête.','Could not load the consultation projection. Open the thesis from the header.')),retry);
    retry.onclick=()=>location.reload();
  });
})(window);
