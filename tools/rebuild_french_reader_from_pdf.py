#!/usr/bin/env python3
"""Rebuild the French reading edition ONLY from the deposited dissertation.

Requires PyMuPDF. Fixed source hash; the old Word-derived research corpus is
untouched so that existing anchor weights and earlier audits remain reproducible.
PDF line breaks and glyph layout are adapted to the web; no wording is revised.
"""
from pathlib import Path
from collections import defaultdict, Counter
from dataclasses import dataclass
import argparse
import difflib
import hashlib
import html
import json
import re
import unicodedata

import fitz

ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / 'assets/pdf/ROLLAND_Mael_These_Complete.pdf'
PDF_SHA256 = '563f2c58aec4980983279ab7d37ab2f427c5d3e4abc0d156466a9365a0e46652'
MD = ROOT / 'assets/MD'
FIGDIR = ROOT / 'assets/img/these-fr'
# The index of the PDF page equals the printed Arabic page number; the viewer
# opens PDF page n+1. The glossary uses printed Roman pagination II–IX.
CHAPTERS = [('00_introduction',15,51), ('01_chapitre_I',52,141),
            ('02_chapitre_II',142,219), ('03_chapitre_III',220,331),
            ('04_conclusion',332,340)]
# Rectangles reviewed on the deposited pages (x0,y0,x1,y1 in PDF points).
# The 20 illustrations, 11 tables and four encadrés are facsimiles, not
# translated or redrawn. Outside these rectangles the PDF words remain prose.
VISUALS = {
  40:(65,100,532,339), 41:(56,67,544,739), 57:(38,57,802,537),
  67:(84,79,354,346),79:(59,85,537,483),83:(69,422,240,634),
  88:(65,13,778,536),102:(47,62,550,577),129:(58,189,315,475),
  149:(55,72,550,746),152:(55,72,550,770),157:(61,72,544,710),
  205:(55,72,550,762),208:(62,66,535,487),215:(73,80,532,498),
  227:(30,66,566,500),228:(68,243,537,538),230:(30,57,815,523),
  233:(66,80,530,454),240:(63,92,541,409),242:(61,459,317,693),
  244:(64,66,540,495),246:(15,33,829,560),258:(67,67,546,491),
  268:(66,67,555,597),270:(66,285,333,619),271:(66,372,560,728),
  278:(17,66,575,742),282:(73,67,544,579),290:(24,263,563,666),
  292:(66,245,555,580),295:(66,234,560,589),303:(74,335,561,699),
  313:(71,92,544,542),318:(68,190,558,544),
}
# Rendering from immutable PDF, no synthetic assets. The metadata JSON records
# SHA256 and provenance and is checked alongside the Markdown in tests.


def compact(s):
    return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFKD', s.lower().replace('œ','oe').replace('æ','ae')))


def title_norm(s):
    s=re.sub(r'\[\^\d+\]', '', s)
    s=re.sub(r'^\s*(?:[IVX]+\.\d+(?:\.\d+)*|[A-E]\.|\(?\d+\)?(?:[.)])?)\s*','',s,flags=re.I)
    return compact(s)


def collapse_spacing(s):
    return ' '.join(s.split())


def untrack(s):
    # Widely letterspaced chapter titles: a double space is a word boundary;
    # single spaces between glyphs are typographic tracking, not words.
    return ' '.join(x.replace(' ', '') for x in re.split(r' {2,}', s.strip()))


@dataclass
class Line:
    page: int
    box: tuple
    spans: list
    block: int
    direction: tuple
    @property
    def text(self):
        return span_text(self.spans).strip()
    @property
    def y(self):
        return self.box[1]


def span_text(spans, omit_calls=False):
    out=''; prev=None
    for sp in spans:
        t=sp['text']
        if omit_calls and is_call(sp):
            continue
        if prev and t.strip() and out and not out[-1].isspace() and not t[0].isspace():
            if sp['bbox'][0]-prev['bbox'][2] > max(1.7, sp['size']*.19): out+=' '
        out+=t
        prev=sp
    return out


def is_call(s):
    return bool((s['flags'] & 1 or s['text'].strip() in {'226','364'}) and 5.5 < s['size'] < 7.5 and re.fullmatch(r'\d+', s['text'].strip()))


def bbox_union(boxes):
    return (min(b[0] for b in boxes),min(b[1] for b in boxes),max(b[2] for b in boxes),max(b[3] for b in boxes))


def footer(s):
    return bool(re.fullmatch(r'\s*—\s*[0-9IVXLCDM]+\s*—\s*',s))


def all_lines(pg):
    out=[]
    for i,b in enumerate(pg.get_text('dict',flags=fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES)['blocks']):
        if b['type']!=0: continue
        for l in b['lines']:
            if not ''.join(sp['text'] for sp in l['spans']).strip():continue
            line=Line(pg.number,tuple(l['bbox']),l['spans'],i,tuple(l['dir']))
            if footer(line.text):continue
            out.append(line)
    return out


def inside(l,rect):
    # Test the center: avoids throwing away prose which wraps next to a figure.
    x=(l.box[0]+l.box[2])/2;y=(l.box[1]+l.box[3])/2
    return rect[0]<=x<=rect[2] and rect[1]<=y<=rect[3]


def note_rule(pg):
    ys=[d['rect'].y0 for d in pg.get_drawings() if abs(d['rect'].x0-100.3)<1.5
        and abs(d['rect'].x1-244.4)<2 and d['rect'].height<2 and d['rect'].y0>100]
    if len(ys)>1:raise ValueError(f'Plusieurs séparateurs de notes p.{pg.number}')
    return ys[0] if ys else None


def line_baseline(l):
    # Superscripts share a line with the normal glyphs. The largest font's
    # baseline remains stable when two text boxes are merely kerning fragments.
    return max(l.spans,key=lambda s:s['size'])['origin'][1]


def merge_rows(lines):
    """Merge separate horizontal text fragments having the same baseline."""
    out=[]
    ordered=sorted(lines,key=lambda l:(line_baseline(l),l.box[0]))
    for l in ordered:
        if abs(l.direction[1])>.1:
            raise ValueError(f'Texte orienté en dehors des fac-similés p.{l.page}')
        if out and abs(line_baseline(out[-1])-line_baseline(l))<1.6:
            prev=out[-1]
            # PDF occasionally splits an individual justified word into a box.
            sp=sorted(prev.spans+l.spans,key=lambda s:s['bbox'][0]);out[-1]=Line(l.page,bbox_union([prev.box,l.box]),sp,min(prev.block,l.block),l.direction)
        else: out.append(l)
    return out


def partition(pg):
    lines=all_lines(pg); rule=note_rule(pg); rect=VISUALS.get(pg.number)
    body=[]; notes=[]; visual=[]
    for l in lines:
        if rule is not None and l.box[1]>rule:
            notes.append(l)
        elif rect and inside(l,rect):
            visual.append(l)
        else:body.append(l)
    return merge_rows(body),merge_rows(notes),visual


def alt_text(s):
    return collapse_spacing(s)


def escaped(s):
    # Inline literal characters must not turn a glossary asterisk, bracket,
    # quote or comparator into Markdown markup. Preserve all their glyphs.
    return re.sub(r'([\\`*_\[\]~^])', lambda m: '&#'+str(ord(m.group()))+';', html.escape(s,quote=False))


def render_line(l, *, heading=False, note_mode=False, spans=None):
    st=l.spans if spans is None else spans
    out=[]; prev=None
    for sp in st:
        t=sp['text']; stripped=t.strip()
        if prev and stripped and out and not prev['text'][-1:].isspace() and not t[0].isspace():
            if sp['bbox'][0]-prev['bbox'][2]>max(1.7,sp['size']*.19):out.append(' ')
        if not stripped:
            out.append(t);prev=sp;continue
        if not note_mode and is_call(sp):
            out.append('[^'+stripped+']');prev=sp;continue
        rendered=escaped(t)
        if not heading:
            # Maintain italic and bold emphasis without introducing delimiter
            # ambiguity across adjacent PDF spans.
            lead=t[:len(t)-len(t.lstrip())]; trail=t[len(t.rstrip()):]
            mid=escaped(stripped)
            if 'Italic' in sp['font']: mid='<em>'+mid+'</em>'
            if 'Bold' in sp['font']: mid='<strong>'+mid+'</strong>'
            if sp['flags'] & 1: mid='<sup>'+mid+'</sup>'
            rendered=lead+mid+trail
        out.append(rendered);prev=sp
    return ''.join(out).strip()


def join_text(parts):
    # Retain all visible hyphens; concatenate after a hyphen at a PDF line wrap.
    # No guessing whether a printed hyphen is discretionary.
    out=''
    for s in parts:
        if not s:continue
        if out and not re.search(r'[-‐‑]$',out): out+=' '
        out+=s.strip()
    return re.sub(r'(https?://[^\s<>]+?)&#91;(?=[Cc]onsultation)', r'<\1>&#91;', out)


def title_candidates(lines):
    # The TOC uses small caps (14/11 pt), bold section headings (12 pt),
    # bold deeper headings, and italic final headings. We propose short
    # contiguous lines; the explicit reviewed mapping selects actual headings.
    cand=[]
    for j,l in enumerate(lines):
        t=l.text
        if not t or len(t)>240:continue
        sizes=[s['size'] for s in l.spans if s['text'].strip()]
        if not sizes or max(sizes)<11.5:continue
        styled=max(sizes)>13 or any(('Bold' in s['font'] or 'Italic' in s['font']) and s['text'].strip() for s in l.spans)
        if not styled:continue
        for k in range(j,min(j+3,len(lines))):
            if k>j and lines[k].y-lines[k-1].box[3]>8:break
            text=join_text([span_text(ll.spans,True).strip() for ll in lines[j:k+1]])
            if len(text)>250:break
            cand.append((j,k,text))
    return cand


def discover(doc):
    """Audit-only suggestions from the old heading key list; output needs review."""
    mapping=json.loads((ROOT/'section-headings-map.json').read_text())['files']; result=[]
    for name,start,end in CHAPTERS:
        prev=(-1,-1)
        candidates=[]
        for pi in range(start,end+1):
            ls,_,_=partition(doc[pi]);candidates.extend((pi,j,k,t) for j,k,t in title_candidates(ls))
        for h in mapping[name+'.md']['headings']:
            text=h['title'];htext=title_norm(text)
            ranked=[]
            for pi,j,k,t in candidates:
                if (pi,j)<=prev:continue
                norm=title_norm(t)
                if not norm or min(len(norm),len(htext)) / max(len(norm),len(htext)) < .5:continue
                score=difflib.SequenceMatcher(None,htext,norm,autojunk=False).ratio()
                if score<.44:continue
                ranked.append((score,pi,j,k,t))
            if not ranked:
                print(f'ABSENT {name} {h["level"]} {h["key"]} {text}');continue
            score,pi,j,k,t=max(ranked,key=lambda a:a[0]);prev=(pi,k)
            print(f'{name[:2]} p{pi} {j}:{k} h{h["level"]} {score:.2f} {h["key"]:19s} {t}')
            result.append({'chapter':name,'printed_page':pi,'first_line':j,'last_line':k,'level':h['level'],'reader_key':h['key'],'title':t,'match_score':round(score,3)})
    return result


def note_start(l):
    ss=[s for s in l.spans if s['text'].strip()]
    if not ss:return None
    a=ss[0];t=a['text'].strip()
    if 5.5<a['size']<7.5 and t.isdigit() and a['bbox'][0]<100:
        return int(t), l.spans.index(a)
    return None


def note_defs(lines, printed):
    notes=[]; current=None; parts=[]
    def flush():
        if current is not None:
            notes.append((current,join_text(parts),printed))
    for l in lines:
        start=note_start(l)
        if start:
            flush();current,idx=start;parts=[render_line(l,note_mode=True,spans=l.spans[idx+1:])]
        else:
            if current is None:raise ValueError(f'Note continuée non traitée p.{printed}')
            parts.append(render_line(l,note_mode=True))
    flush();return notes


def page_marker(pi,label=None):
    printed=str(pi) if label is None else label
    return f'<p class="depot-page" id="page-{pi}"><a href="../pdf/{PDF.name}#page={pi+1}">Page imprimée {printed} · vue PDF {pi+1}</a></p>'


def file_intro(a,b):
    return ('<!-- lecteur-fr-depot: transcription issue du PDF de dépôt, pas une réécriture -->\n\n'
        f'> **Édition de lecture du texte déposé.** [PDF original, vues {a+1}–{b+1}](../pdf/{PDF.name}#page={a+1}). '
        'Les repères de page, liens, fac-similés et transcriptions linéaires sont des aides de lecture. '
        'Les retours de ligne et l’espacement typographique sont adaptés au web ; en cas de difficulté, le PDF fait foi. Les libellés, nombres et notes ne sont pas corrigés.\n')


def paragraphs(lines, *, note_mode=False):
    # Within a column of PDF prose, adjacent lines separated only by a small
    # vertical gap belong together. Paragraph indentation and larger gaps mark
    # paragraph boundaries. Never remove a visible character (including hyphens).
    out=[];parts=[];prev=None
    def flush():
        if parts:
            out.append(join_text(parts));parts.clear()
    for l in lines:
        s=render_line(l,note_mode=note_mode)
        if not s:continue
        if prev is not None and (l.y-prev.box[3]>3.5 or
            (l.block!=prev.block and l.box[0]-prev.box[0]>18 and l.y>prev.y+4) or
            l.y < prev.y-3):flush()
        parts.append(s);prev=l
    flush();return out


def visual_text(lines):
    # Keep content-stream order inside original tables/boxes, not inferred
    # cell assignments. All images preserve the exact visible layout.
    output=[];b=[];block=None
    for l in lines:
        if block is not None and l.block!=block:
            if b:output.append(join_text(b));b=[]
        block=l.block;b.append(render_line(l))
    if b:output.append(join_text(b))
    return output


CAPTION_LINE_COUNT = {79:2,83:2,129:2,152:2,215:2,227:2,242:2,270:2,271:2,278:2,282:2}


def caption_from_visual(lines,pi):
    # The reviewed geometry gives the first one or two baselines of the
    # actual caption, before the table headings/visual content. Some justified
    # titles are split into per-word PDF glyph boxes, hence merge by baseline.
    candidates=[l for l in lines if abs(l.direction[1])<.1]
    ordered=sorted(candidates,key=lambda l:(l.y,l.box[0]));start=None
    for l in ordered:
        if re.match(r'^\s*(?:Figure|Chronologie|Tableau|Encadrés?)\b',l.text,re.I):
            start=l;break
    if start is None:raise ValueError(f'Légende absente p.{pi}')
    baseline=line_baseline(start)
    near=[l for l in candidates if baseline-2 < line_baseline(l) < baseline+25]
    merged=merge_rows(near)
    merged=[l for l in merged if line_baseline(l)>=baseline-1.6]
    n=CAPTION_LINE_COUNT.get(pi,1)
    if len(merged)<n:raise ValueError(f'Légende incomplète p.{pi}')
    return join_text([span_text(l.spans,True).strip() for l in merged[:n]])


def visual_markdown(pi,lines,caption):
    img=f'../img/these-fr/p{pi:03}.png'
    # Alternate text must not introduce Markdown/link syntax or an inferred
    # caption. The explicit source-page link is kept even offline.
    label=escaped(caption)
    return (f'[![{label}]({img})]({img})\n\n'
        f'[Voir la page originale · p. {pi}](../pdf/{PDF.name}#page={pi+1})\n\n'
        '<details class="depot-transcription">\n<summary>Texte extrait du fac-similé (ordre d’extraction du PDF ; se reporter à l’image pour la disposition)</summary>\n\n'
        +'\n\n'.join(visual_text(lines))+'\n\n</details>')


def chapter_body(doc,name,a,b,heads,make_images):
    perpage=defaultdict(list)
    for h in heads:perpage[h['printed_page']].append(h)
    chunks=[file_intro(a,b)]; allnotes=[]; vis_meta=[]; page_meta=[]; seen_calls=[]
    for pi in range(a,b+1):
        page=doc[pi];body,notes,visual=partition(page);chunks.append(page_marker(pi));
        allnotes.extend(note_defs(notes,pi))
        calls=[int(s['text'].strip()) for l in body+visual for s in l.spans if is_call(s)]
        seen_calls.extend(calls)
        hd={h['first_line']:h for h in perpage.get(pi,[])}
        rect=VISUALS.get(pi);drawn=False;carry=[]
        cap=None
        if rect:
            cap=caption_from_visual(visual,pi);name_img=f'p{pi:03}.png'
            if make_images:
                FIGDIR.mkdir(parents=True,exist_ok=True)
                pix=page.get_pixmap(matrix=fitz.Matrix(2.2,2.2),clip=fitz.Rect(rect),alpha=False,annots=False)
                pix.save(FIGDIR/name_img)
            if not (FIGDIR/name_img).is_file():raise ValueError(f'Fac-similé absent p.{pi}')
            vis_meta.append({'printed_page':pi,'pdf_view':pi+1,'caption':cap,'file':f'assets/img/these-fr/{name_img}','rectangle_pdf_points':list(rect),'sha256':hashlib.sha256((FIGDIR/name_img).read_bytes()).hexdigest()})
        def flush_body():
            if carry:
                chunks.extend(paragraphs(carry));carry.clear()
        j=0
        while j<len(body):
            l=body[j]
            if rect and not drawn and l.y>=rect[1]:
                flush_body();chunks.append(visual_markdown(pi,visual,cap));drawn=True
            if j in hd:
                flush_body();h=hd[j];end=h['last_line'];selected=body[j:end+1]
                observed=join_text([span_text(ll.spans,True).strip() for ll in selected])
                # The reviewed source position may differ from the draft, but
                # not from the source PDF used to approve the mapping.
                expected=h['title']
                if compact(observed)!=compact(expected):raise ValueError(f'Titre PDF différent p.{pi}: {observed!r} != {expected!r}')
                if h.get('tracked_title'):
                    shown=escaped(join_text([untrack(ll.text) for ll in selected]))
                else:
                    shown=join_text([render_line(ll,heading=True) for ll in selected])
                chunks.append('#'*h['level']+' '+shown);j=end+1
            else:
                carry.append(l);j+=1
        flush_body()
        if rect and not drawn:chunks.append(visual_markdown(pi,visual,cap))
        page_meta.append({'printed_page':pi,'pdf_view':pi+1,'body_rows':len(body),'footnote_rows':len(notes),'facsimile_rows':len(visual),'numeric_note_calls':calls})
    # Notes retain globally numbered calls from PDF. Each note also has direct
    # reference to its page; the link is editorial, not part of the wording.
    for no,txt,pi in allnotes:
        chunks.append(f'[^{no}]: {txt} · [Source PDF p. {pi}](../pdf/{PDF.name}#page={pi+1})')
    return '\n\n'.join(chunks)+'\n',allnotes,seen_calls,vis_meta,page_meta


def source_blocks(page,*,heading=False):
    # Glossary and bibliography use the PDF content-stream order, particularly
    # for the glossary's two columns. FitZ preserves each actual text block.
    # A full-page PDF link keeps the original order and layout inspectable.
    out=[];group=[];idx=None
    for l in all_lines(page):
        if idx is not None and l.block!=idx:
            out.append(join_text(group));group=[]
        idx=l.block
        t=l.text
        if heading and not out and not group and max(s['size'] for s in l.spans)>=13:
            if '  ' in t: t=untrack(t)
            group.append('# '+escaped(t))
        else:group.append(render_line(l,note_mode=True))
    if group:out.append(join_text(group))
    return [re.sub(r'^(\d+)\.$', r'\1&#46;', v) for v in out]


ROMAN_GLOSS = ['II','III','IV','V','VI','VII','VIII','IX']

def extras(doc):
    # The current reader intentionally did not present old draft annex tables.
    # Supply the exact deposited glossary and direct appendix links instead of
    # exporting misleading working text. All annex data remain in the PDF.
    g=[file_intro(384,391),'# Glossaire']
    for i,roman in zip(range(384,392),ROMAN_GLOSS):
        g.append(page_marker(i,roman));g.extend(source_blocks(doc[i]))
    g.append('Annexes\n\n[Table des annexes et annexes intégrales · PDF original](../pdf/'+PDF.name+'#page=393). Les tableaux et figures annexes sont consultables dans le PDF, pas retranscrits dans cette édition de lecture.')
    bib=[file_intro(341,382)]
    for i in range(341,383):
        bib.append(page_marker(i));bib.extend(source_blocks(doc[i],heading=(i==341)))
    res=[file_intro(4,5)]
    for i in (4,5):res.append(page_marker(i));res.extend(source_blocks(doc[i],heading=True))
    return {'05_glossaire_annexes_FR_depot.md':'\n\n'.join(g)+'\n',
            '06_resume_FR_depot.md':'\n\n'.join(res)+'\n',
            '07_bibliographie_FR_depot.md':'\n\n'.join(bib)+'\n'}


def generate(doc,make_images=True):
    heads=json.loads((ROOT/'docs/release/fr-depot-headings.json').read_text())
    if heads['pdf_sha256']!=PDF_SHA256:raise ValueError('Carte de titres : empreinte PDF inattendue')
    files={};total_notes=[];total_calls=[];vis=[];pages=[]
    for name,a,b in CHAPTERS:
        text,notes,calls,visuals,ch_pages=chapter_body(doc,name,a,b,[h for h in heads['headings'] if h['chapter']==name],make_images)
        files[name+'_FR_depot.md']=text;total_notes.extend(n for n,_,_ in notes);total_calls+=calls;vis+=visuals;pages+=ch_pages
    files.update(extras(doc))
    if total_notes!=list(range(1,487)):raise ValueError(f'Notes : {len(total_notes)} ; ordre ou définition manquant')
    if sorted(total_calls)!=list(range(1,487)):raise ValueError(f'Appels : {len(total_calls)} ; note manquante ou double')
    if len(vis)!=35:raise ValueError('Fac-similés manquants')
    meta={'source_pdf':f'assets/pdf/{PDF.name}','source_sha256':PDF_SHA256,'pdf_views':len(doc),'body_printed_pages':[15,340],
          'note_definitions':len(total_notes),'note_calls':len(total_calls),'facsimiles':vis,'pages':pages,
          'headings_reviewed':len(heads['headings']),'files':{f:hashlib.sha256(s.encode()).hexdigest() for f,s in files.items()},
          'method':'PDF native glyphs. Reading-order/paragraph layout adapted; facsimile for tables, encadrés, illustrations/timelines; appendix pages remain in the PDF. No wording revised.'}
    return files,meta


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--discover-headings',action='store_true');p.add_argument('--out',type=Path);p.add_argument('--check',action='store_true');args=p.parse_args()
    if hashlib.sha256(PDF.read_bytes()).hexdigest()!=PDF_SHA256:raise ValueError('PDF de dépôt : empreinte inattendue')
    doc=fitz.open(PDF)
    if args.discover_headings:
        result=discover(doc)
        if args.out:args.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
        return
    files, meta=generate(doc,make_images=not args.check)
    manifest=ROOT/'docs/release/fr-depot-manifest.json'
    if args.check:
        for f,s in files.items():
            if (MD/f).read_text()!=s:raise ValueError(f'Reconstruction différente : {f}')
        if json.loads(manifest.read_text())!=meta:raise ValueError('Manifest différent')
    else:
        for f,s in files.items():(MD/f).write_text(s)
        manifest.write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
    print(f"Reconstruction: {len(files)} fichiers ; {meta['note_definitions']} notes ; {len(meta['facsimiles'])} fac-similés ; {meta['headings_reviewed']} titres")


if __name__=='__main__':main()
