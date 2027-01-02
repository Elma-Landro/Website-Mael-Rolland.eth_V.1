#!/usr/bin/env python3
"""Measure v116 coverage by deposited-reader heading, separating structural, documentary and substantive nodes.
No names, quotations or personal records from graph emitted, except original public section headings.
The section range is inferred from exact reader page markers; page-level attestation is only a lexical proxy.
"""
from pathlib import Path
import collections as C
import sys,json,re,html,csv,hashlib,subprocess
root=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parents[1]
out=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else Path(__file__).parent
out.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(root/'scripts'))
expected_graph_sha = sys.argv[3] if len(sys.argv)>3 else '9752bcea40ab1c420b2cebd0c1438eede1bfd1fbf9e0633fdb59cccba0011472'
import vitrine_graph_projection as vg
if vg.GRAPH_DIGEST != expected_graph_sha and expected_graph_sha == '9752bcea40ab1c420b2cebd0c1438eede1bfd1fbf9e0633fdb59cccba0011472':
 import vitrine_graph_projection_v116 as vg
if vg.GRAPH_DIGEST != expected_graph_sha:
 raise ValueError('Graph digest differs from the intended comparator. The default is the exact v116 revision (commit 0f6c2d2800fb1b2c19398b1bd372878df520a815). For a later revision, pass its reviewed digest explicitly as third argument.')
inputs=vg.load_inputs(root)
g=inputs[0]; p=vg.project(*inputs)
if len(inputs)==7:
 pdf=inputs[5]; fold=vg.exact_fold
else:
 from vitrine_graph_projection_v116 import exact_fold as fold
 pdf=subprocess.check_output(['pdftotext','-layout',str(root/'assets/pdf/ROLLAND_Mael_These_Complete.pdf'),'-'],encoding='utf-8')
types={a['id']:a['name'] for a in g['types']}; reltypes={a['id']:a['name'] for a in g['relation_types']}
nodes={x['id']:x for x in g['entities']}
def attr(n,k):
 a=n.get('attributes')
 if isinstance(a,dict):
  v=a.get(k,{})
  return v.get('value') if isinstance(v,dict) else v
 if isinstance(a,list):
  return None
def cat(n):
 ts=set(types.get(x,'?') for x in n.get('types',[]))
 if ts & {'Chapter','ChapterSection','ThesisSection','DoctoralThesis'}:return 'structural'
 if ts & {'Reference','SourceQuote','PrimarySource','Corpus','GreyLiterature','IndigenousLiterature','AcademicWork','PriceSeries','PriceWindow'}:return 'documentary'
 if ts & {'Person'}:return 'person'
 return 'substantive'
keymap=C.defaultdict(list)
for n in nodes.values():
 k=attr(n,'section_key')
 if isinstance(k,str) and k:keymap[k].append(n['id'])
inc=C.defaultdict(set); direct=C.defaultdict(set); direct_rel_count=C.Counter()
for r in g['relations']:
 f,to,rt=r['from'],r['to'],reltypes[r['type']]
 if f in nodes and to in nodes:
  inc[f].add(to);inc[to].add(f)
  if rt=='appears in section':direct[to].add(f);direct_rel_count[to]+=1
proj={n[0] for n in p['nodes']}
pinc=C.defaultdict(set); pdirect=C.defaultdict(set); pr=C.defaultdict(set)
for i,j,typ in p['links']:
 f,to=p['nodes'][i][0],p['nodes'][j][0]
 pinc[f].add(to);pinc[to].add(f)
 if typ=='appears in section':pdirect[to].add(f)
for i,j,typ,pages in p['reviewedLinks']:
 f,to=p['nodes'][i][0],p['nodes'][j][0]
 pr[f].add(to);pr[to].add(f)
M=json.load(open(root/'section-headings-map.json'))['files']
map2=json.load(open(root/'section_entities_map.json'))
pages=[' '+fold(a)+' ' for a in pdf.split('\f')]
rows=[]
chapter_sets={}
for fn,m in M.items():
 if 'FR_depot' not in fn or not fn.endswith('.md'):continue
 h=m['headings'];lines=(root/'assets/MD'/fn).read_text().splitlines(); chapter=m['chapter']
 pm={};current=None
 for i,l in enumerate(lines,1):
  hit=re.search(r'id="page-(\d+)"',l)
  if hit:current=int(hit.group(1))
  pm[i]=current
 last_page=max(x for x in pm.values() if x)
 for i,a in enumerate(h):
  k=a.get('key')
  stop=next((x for x in h[i+1:] if x['level']<=a['level']),None)
  end=(stop['line']-1 if stop else len(lines))
  pos=a['line'];startp=pm[pos];endp=pm[end]
  # Footnote definitions collected after the main chapter are excluded from this reader-scope count.
  body=' '.join(l for l in lines[pos-1:end] if not re.match(r'^\[\^\d+\]:',l) and 'class="depot-page"' not in l and not l.startswith('!['))
  body=html.unescape(re.sub(r'<[^>]+>',' ',body)); body=re.sub(r'\[[^]]+\]\([^)]*\)',' ',body)
  word_count=len(re.findall(r"\b\w+\b",body))
  ids=keymap.get(k,[]) if k else []
  children=h[i+1:next((j for j in range(i+1,len(h)) if h[j]['level']<=a['level']),len(h))]
  descids=set(ids)
  for ch in children:
   if ch.get('key'):descids.update(keymap.get(ch['key'],[]))
  direct_inc=set().union(*(inc[x] for x in ids)) if ids else set()
  direct_a=set().union(*(direct[x] for x in ids)) if ids else set()
  proj_inc=set().union(*(pinc[x] for x in ids)) if ids else set()
  proj_a=set().union(*(pdirect[x] for x in ids)) if ids else set()
  proj_revs=set().union(*(pr[x] for x in ids)) if ids else set()
  subtree_inc=set().union(*(inc[x] for x in descids)) if descids else set()
  subtree_proj=set().union(*(pinc[x] for x in descids)) if descids else set()
  mapped={x['entity_id'] for x in map2.get(k,{}).get('entities',[]) if x.get('direct_anchor_count',0)>0 and x['entity_id'] in nodes} if k else None
  def count(s,c):return sum(cat(nodes[x])==c for x in s)
  row={'chapter':chapter,'heading_line':pos,'level':a['level'],'title':a['title'],'section_key':k or None,
      'printed_page_start':startp,'printed_page_end':endp,'reader_word_count_scope':word_count,
      'canonical_section_node_count':len(ids),'canonical_section_ids':';'.join(ids),
      'descendant_keyed_node_count':len(descids),'projection_section_visible':sum(x in proj for x in ids)}
  metrics={'raw_incident_nodes':direct_inc,'raw_appears_in_section':direct_a,'projection_incident_nodes':proj_inc,'projection_appears_in_section':proj_a,'projection_reviewed_incident_nodes':proj_revs,'subtree_raw_incident_nodes':subtree_inc,'subtree_projection_incident_nodes':subtree_proj}
  for label,ss in metrics.items():
   row[label]=len(ss) if ids else None
   row[label+'_substantive']=count(ss,'substantive') if ids else None
  for c in ('structural','documentary','person'):
   row['raw_incident_'+c]=count(direct_inc,c) if ids else None
  row['reader_direct_map_substantive']=count(mapped,'substantive') if mapped is not None and k in map2 else None
  # Page-level lexical proxy: count contiguous normalized exact label anywhere on
  # the pages covered by this heading; not evidence of relation/mention.
  if startp is not None and endp is not None:
   bodyfold=' '.join(pages[startp:endp+1])
   def attested(ss):
    return sum(cat(nodes[x])=='substantive' and len(f:=fold(nodes[x]['name']))>=5 and (' '+f+' ') in bodyfold for x in ss)
   row['raw_substantive_label_page_match']=attested(direct_inc) if ids else None
   row['projection_substantive_label_page_match']=attested(proj_inc) if ids else None
  else:
   row['raw_substantive_label_page_match']=row['projection_substantive_label_page_match']=None
  if not ids:row['classification']='heading without exact section key/node; not zero scientific coverage'
  elif len(ids)>1:row['classification']='ambiguous section key; review'
  elif not row['raw_incident_nodes_substantive']:row['classification']='no substantive direct neighbour; test extraction vs alternative anchors'
  elif not row['projection_section_visible']:row['classification']='section omitted by projection policy; distinguish from graph missing'
  elif not row['projection_incident_nodes_substantive']:row['classification']='section visible but no substantive incident links in projection'
  elif row['raw_incident_nodes_substantive'] and row['raw_substantive_label_page_match'] is not None and row['raw_substantive_label_page_match']/row['raw_incident_nodes_substantive']<0.25:row['classification']='many labels not exact on covered pages; possible anchoring issue not proof'
  else:row['classification']='covered direct graph; no completeness inference'
  rows.append(row)
ck={r['section_key'] for r in rows if r['section_key']}
for chapter in sorted({r['chapter'] for r in rows}):
 chapter_rows=[r for r in rows if r['chapter']==chapter]
 ids={x for r in chapter_rows for x in r['canonical_section_ids'].split(';') if x}
 raw_union=set().union(*(inc[x] for x in ids)) if ids else set()
 projected_union=set().union(*(pinc[x] for x in ids)) if ids else set()
 chapter_sets[chapter]={'headings':len(chapter_rows),'keyed_canonical_headings':sum(bool(r['canonical_section_node_count']) for r in chapter_rows),'visible_keyed_headings':sum(bool(r['projection_section_visible']) for r in chapter_rows),'distinct_raw_incident_nodes':len(raw_union),'distinct_raw_incident_substantive_nodes':sum(cat(nodes[x])=='substantive' for x in raw_union),'distinct_projected_incident_nodes':len(projected_union),'distinct_projected_incident_substantive_nodes':sum(cat(nodes[x])=='substantive' for x in projected_union)}
meta={'chapter_breakdown':chapter_sets,'source_graph':vg.GRAPH,'source_graph_sha256':vg.GRAPH_DIGEST,'source_pdf_sha256':vg.PDF_DIGEST,'nodes':len(nodes),'relations':len(g['relations']),'projection_nodes':len(p['nodes']),'projection_links':len(p['links']),'headings':len(rows),'keyed_headings':sum(bool(r['section_key']) for r in rows),'canonical_matched_headings':sum(bool(r['canonical_section_node_count']) for r in rows),'projection_visible_headings':sum(bool(r['projection_section_visible']) for r in rows),'unmatched_headings':sum(not r['canonical_section_node_count'] for r in rows),'keys_without_deposited_heading_count':len(set(keymap)-ck),'scope':'French deposited-reader section ranges, direct graph edges and all keyed descendants; unkeyed headings unknown; no personal nodes disclosed'}
(out/'coverage.json').write_text(json.dumps({'metadata':meta,'rows':rows},ensure_ascii=False,indent=2)+'\n')
# All columns stable and null fields blank in csv.
with (out/'coverage.csv').open('w',newline='',encoding='utf-8') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print(json.dumps(meta,ensure_ascii=False))
