"""Fail closed: only the reviewed documentary selection and its graph routes may ship."""
from pathlib import Path
from urllib.parse import urlsplit
from datetime import date
import csv,json,re

DOMAINS=('i','ii','iii','iv','v','vi','vii','viii')
COLOURS=('vert','jaune','orange','bleu foncé','bleu clair','rouge','rose','violet')
FIELDS={'event_key','label','date_start','date_end','date_role','system','phase','nature','domains','pages','sources','crisis','act','arena','graph_node_id','graph_route','event_inventory_eligible','matrix_eligible'}
GRAPH_FIELDS={'projectionFormat','version','nodes','links','anchors','reviewedLinks','reviewOmitted','supplementOmitted','policyOmitted','collapsedRelations','observatoireCandidateEvents','observatoireCandidateLinks','candidate_relation_evidence','observatoireRouteEvents','candidate_node_map'}
IDENT=re.compile(r'[\w.:-]{1,128}\Z',re.ASCII);CONTACT=re.compile(r'(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b|(?:\+33\s?|\b0)[1-9](?:[ .-]?\d{2}){4}\b');PDF_SOURCE=re.compile(r'PDF(?: vue)?\s*p?\.?\s*\d+(?:[–-]\d+)?(?: \(annexe [IVXLCDM]+\))?\Z',re.I)

def need(ok,msg):
    if not ok: raise ValueError('Observatoire documentaire : '+msg)

def source_url(s):
    if not isinstance(s,str) or len(s)>500 or re.search(r'\s',s): return False
    try:u=urlsplit(s)
    except ValueError:return False
    return u.scheme in ('http','https') and bool(u.hostname) and not u.username and not u.password and not u.hostname.endswith(('drive.google.com','docs.google.com','sharepoint.com','onedrive.live.com','dropbox.com'))

def data_file(folder,source,name,prefix):
    p=folder/name; original=source/name
    need(p.is_file() and original.is_file() and p.read_bytes()==original.read_bytes(),'dérivé exact de la source revue : '+name)
    m=re.fullmatch(re.escape(prefix)+r'(\{.*\});\s*',p.read_text(encoding='utf-8'),re.S)
    need(bool(m),'assignation JSON seule : '+name);return json.loads(m.group(1))

def valid_date(s):
    if not isinstance(s,str) or not re.fullmatch(r'\d{4}(?:-\d{2}(?:-\d{2})?)?',s):return False
    try:date.fromisoformat(s+('-01-01' if len(s)==4 else '-01' if len(s)==7 else ''))
    except ValueError:return False
    return 2008<=int(s[:4])<=2020

def valid_page(p):
    ranges={'intro':(15,51),'ch1':(52,141),'ch2':(142,219),'ch3':(220,331),'ccl':(332,340),'glossaire':(384,391)}
    if set(p)!={'printed','pdf','chapter'} or type(p['pdf']) is not int or not 1<=p['pdf']<=455 or not re.fullmatch(r'[IVXLCDM]{1,9}|[1-9]\d{0,2}',str(p['printed'])):return False
    if p['chapter'] is None:return not str(p['printed']).isdigit() or int(p['printed'])+1==p['pdf']
    if p['chapter'] not in ranges or not str(p['printed']).isdigit():return False
    lo,hi=ranges[p['chapter']];n=int(p['printed']);return lo<=n<=hi and n+1==p['pdf']

def validate_research(folder,source):
    folder,source=Path(folder),Path(source)
    d=data_file(folder,source,'observatoire-recherche-data.js','window.OBS_DATA = ')
    need(set(d)=={'title','policy','domains','rows'},'schéma fermé du catalogue')
    need(tuple(x['index'] for x in d['domains'])==DOMAINS and tuple(x['colour'] for x in d['domains'])==COLOURS and all(set(x)=={'index','label','colour'} for x in d['domains']),'huit domaines historiques')
    with (source/'docs/research/catalogue-evenements/catalogue-evenements-v3-5.csv').open(encoding='utf-8-sig',newline='') as f:cat={r['id']:r for r in csv.DictReader(f,delimiter=';') if r['repere_documentaire']=='oui'}
    rows=d['rows']; by={r['event_key']:r for r in rows}; gids={}
    need(len(rows)==len(by)==len(cat)==213 and by.keys()==cat.keys(),'213 repères uniques, concordants avec le catalogue')
    for r in rows:
        k=r['event_key'];c=cat[k];need(FIELDS<=r.keys()<=FIELDS|{'crisis_no'} and IDENT.fullmatch(k) and r['event_inventory_eligible'] is True and r['matrix_eligible'] is True,'champs autorisés / repère admissible')
        need(isinstance(r['label'],str) and 0<len(r['label'])<=180 and not CONTACT.search(r['label']),'libellé public sans coordonnées')
        need(valid_date(r['date_start']) and (r['date_end'] is None or valid_date(r['date_end']) and r['date_end']>=r['date_start']),'intervalle valable')
        need(r['label']==c['intitule'] and r['date_start']==c['date'] and (r['date_end'] or '')==c['date_fin'],'identité/date concordantes')
        dom=r['domains'];need(isinstance(dom,list) and len(dom)==len(set(dom)) and all(x in DOMAINS for x in dom) and '|'.join(dom)==c['domaines_8'],'appartenances uniques et concordantes')
        need(isinstance(r['pages'],list) and r['pages'] and all(valid_page(p) for p in r['pages']) and len({p['pdf'] for p in r['pages']})==len(r['pages']) and '|'.join('p. '+str(p['printed'])+' (PDF '+str(p['pdf'])+')' for p in r['pages'])==c['pages_these'],'pages précises concordantes')
        need(isinstance(r['sources'],list) and all(source_url(s) or isinstance(s,str) and PDF_SOURCE.fullmatch(s) for s in r['sources']) and '|'.join(r['sources'])==c['sources_documentaires'],'sources publiques autorisées')
        for field in ('date_role','system','phase','nature','crisis','act','arena','crisis_no'):
            t=r.get(field);need(t is None or isinstance(t,str) and len(t)<=120 and not CONTACT.search(t),'attribut simple : '+field)
        if r['graph_route']:
            gid=r['graph_node_id'];need(isinstance(gid,str) and IDENT.fullmatch(gid) and gid not in gids and r['graph_route']=='graphe-observatoire.html?node='+gid and gid==c['gid'],'route exacte et unique vers le graphe');gids[gid]=r
        else:need(r['graph_node_id'] is None,'identifiant sans route')
    need(all(k not in by for k in ('F062','G061','G110','F049','G070','G151','F052')),'aliases ou conflit exclus')
    need(by['E059']['domains']==['i','viii'] and by['E058']['domains']==['i','iv'] and by['G042']['domains']==by['G069']['domains']==['vi'],'arbitrages multidomaine et protocole conservés')
    memberships=sum(len(r['domains']) for r in rows); blank=sum(not r['domains'] for r in rows);need((memberships,blank,len(gids))==(178,37,80),'comptes de la sélection revue')
    g=data_file(folder,source,'graphe-observatoire-index.js','window.grapheObservatoireIndex = ')
    need(set(g)==GRAPH_FIELDS and g['projectionFormat']=='consultation-projection-v2' and g['version']=='v116' and not g['candidate_node_map'] and not g['anchors'],'schéma étroit du graphe documentaire v116')
    nodes=g['nodes'];nmap={n[0]:n for n in nodes};need(len(nodes)==len(nmap)==142 and len({n[0][:8] for n in nodes})==len(nodes),'nœuds uniques')
    for n in nodes:
        need(isinstance(n,list) and len(n)==6 and IDENT.fullmatch(n[0]) and all(isinstance(s,str) and 0<len(s)<=180 and not CONTACT.search(s) for s in n[:4]),'nœud public minimal')
        need(not any(x in n[1].casefold() for x in ('interview','primarysource','corpus')) and (n[1]!='SourceQuote' or n[2]==f'Repère PDF · p. {n[5]}'),'aucune source brute, enquête ou citation littérale')
        need(isinstance(n[4],list) and all(isinstance(x,str) and len(x)<=60 and not CONTACT.search(x) for x in n[4]) and (n[5] is None or type(n[5]) is int and 1<=n[5]<=454),'attributs minimaux')
    links={tuple(x) for x in g['links']};reviewed={tuple(x[:3]):x[3] for x in g['reviewedLinks']};need(len(links)==len(g['links'])==len(reviewed)==len(g['reviewedLinks'])==90 and links==reviewed.keys(),'90 relations documentaires, aucun lien brut non revu')
    triples=set()
    for i,j,p in links:
        need(type(i) is int and type(j) is int and 0<=i<len(nodes) and 0<=j<len(nodes) and isinstance(p,str) and 0<len(p)<=100,'extrémités de relation')
        pages=reviewed[i,j,p];need(isinstance(pages,list) and bool(pages) and pages==sorted(set(pages)) and all(type(x) is int and 1<=x<=454 for x in pages),'page(s) de relation explicites');triples.add((nodes[i][0],nodes[j][0],p))
    cand={tuple(x) for x in g['observatoireCandidateLinks']};need(len(cand)==len(g['observatoireCandidateLinks'])==63 and cand<=triples and all(p in {'appears in section','belongs to domain','followed by','part of','mentions actor'} and (a in gids or b in gids) for a,b,p in cand),'relations candidates limitées, sans causalité automatique')
    need(set(g['observatoireRouteEvents'])==set(gids)<=set(nmap),'80 routes réciproques exactes')
    for gid,r in gids.items():
        route=g['observatoireRouteEvents'][gid];need(set(route)=={'event_id','date','date_end','pages','sources','candidate','catalogue'} and route['catalogue'] is True and type(route['candidate']) is bool,'fiche graphe minimale')
        need(route['event_id']==r['event_key'] and route['date']==r['date_start'] and route['date_end']==r['date_end'] and nmap[gid][2]==r['label'] and route['pages']==[{'leaf':p['pdf'],'label':str(p['printed'])} for p in r['pages']] and route['sources']==[s for s in r['sources'] if source_url(s)],'date/libellé/preuves identiques dans les deux vues')
    need(set(g['observatoireCandidateEvents'])=={gid for gid,r in g['observatoireRouteEvents'].items() if r['candidate']},'candidatures documentaires limitées aux routes')
    for gid,r in g['observatoireCandidateEvents'].items():need(r=={key:g['observatoireRouteEvents'][gid][key] for key in ('event_id','date','date_end','pages')},'candidat concordant')
    for key,v in g['candidate_relation_evidence'].items():need(tuple(key.split('|')) in cand and set(v)=={'sources'} and all(source_url(u) for u in v['sources']),'preuves de relation publiques')
    # The canonical source stays out of the build. Every documentary node
    # AND relation must match the stable identifiers in the current revision.
    raw=source/'grc20-these-mael-rolland-v116.json'
    need(raw.is_file(),'graphe maître v116 requis pour la recette commune')
    canonical=json.loads(raw.read_text(encoding='utf-8'))
    need(canonical['space']['version']=='v116','version exacte du graphe maître')
    rawids={n['id'] for n in canonical['entities']}
    need(set(nmap)<=rawids,'nœuds de consultation et routes présents dans le graphe maître v116')
    predicates={r['id']:r['name'] for r in canonical['relation_types']}
    canonical_triples={(r['from'],r['to'],predicates[r['type']]) for r in canonical['relations']}
    need(triples<=canonical_triples,'toutes les relations documentaires sont présentes dans le graphe maître v116')
    return {'reperes':len(rows),'appartenances':memberships,'sans_domaine':blank,'routes_reciproques':len(gids),'noeuds':len(nodes),'liens_documentaires':len(links)}
