#!/usr/bin/env python3
"""Local PDF/HTML textual coverage audit (PyMuPDF + actual Marked renderer).

The comparison normalises punctuation, spacing and accents, not words or
numbers. This checks transcription coverage, not scientific interpretation.
The independently inspectable PDF facsimiles retain table layout.
"""
from collections import Counter, defaultdict
from html.parser import HTMLParser
from pathlib import Path
import difflib
import hashlib
import os
import re
import subprocess
import tempfile
import fitz
import rebuild_french_reader_from_pdf as source

VOID={'br','img','hr','input','meta','link','wbr','source','area','base','col','embed','param','track'}


class Extract(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.page=None;self.depth=[];self.note=None;self.ordered=[]
        self.prose=defaultdict(list);self.fac=defaultdict(list);self.foot=defaultdict(list)
    def handle_starttag(self,tag,attributes):
        a=dict(attributes); ident=a.get('id',''); klass=a.get('class',''); href=a.get('href','')
        if tag=='p' and klass=='depot-page':
            self.page=int(ident.removeprefix('page-'))
        if tag=='ol':self.ordered.append(int(a.get('start','1')))
        if tag=='li' and re.fullmatch(r'fn-\d+',ident):self.note=int(ident[3:])
        elif tag=='li' and self.ordered:
            self.handle_data(str(self.ordered[-1]));self.ordered[-1]+=1
        skip=(tag=='p' and klass in ('depot-page','fn-title')) or tag=='summary' or (tag=='sup' and ident.startswith('fnref-')) or (tag=='a' and (klass=='fn-back' or href.startswith('assets/pdf/') or href.startswith('assets/img/these-fr/')))
        if tag not in VOID:self.depth.append((tag,skip,tag=='details' and klass=='depot-transcription',ident))
    def handle_endtag(self,tag):
        if tag=='ol':self.ordered.pop()
        for i in range(len(self.depth)-1,-1,-1):
            if self.depth[i][0]==tag:
                closing=self.depth[i:];self.depth=self.depth[:i]
                if any(c[0]=='li' and c[3].startswith('fn-') for c in closing):self.note=None
                break
    def handle_data(self,data):
        if any(c[1] for c in self.depth):return
        if self.note is not None:self.foot[self.note].append(data);return
        if self.page is None:return
        if any(c[2] for c in self.depth):self.fac[self.page].append(data)
        elif not any(c[0]=='div' and c[3]=='footnotes-section' for c in self.depth):self.prose[self.page].append(data)


def normalized_line(l):return source.compact(source.span_text(l.spans,omit_calls=True))


def compare(expected,found):
    if expected==found:return None
    sm=difflib.SequenceMatcher(None,expected,found,autojunk=False)
    return [(op,expected[a:b][:90],found[c:d][:90]) for op,a,b,c,d in sm.get_opcodes() if op!='equal'][:3]


def main():
    root=source.ROOT;doc=fitz.open(source.PDF);errors=[];counts=Counter()
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(['node',str(root/'tests/check_french_reader.cjs')],cwd=root,
                       env={**os.environ,'READER_HTML_OUT':d},check=True)
        for name,a,b in source.CHAPTERS:
            h=Extract();h.feed((Path(d)/(name+'_FR_depot.md.html')).read_text())
            for i in range(a,b+1):
                body,notes,visual=source.partition(doc[i]);raw=source.all_lines(doc[i]);
                c=lambda x:Counter(''.join(source.compact(l.text) for l in x))
                if c(raw)!=c(body+notes+visual):errors.append((i,'glyph inventory'))
                exp=''.join(normalized_line(l) for l in body); got=source.compact(''.join(h.prose[i]));
                # A facsimile's link is skipped and its caption is still present
                # as the extracted text. No visual text leaks into prose.
                err=compare(exp,got)
                if err:errors.append((i,'prose',err))
                else:counts['prose_pages_equal']+=1
                counts['prose_normalized_glyphs']+=len(exp)
                if visual:
                    exp=''.join(normalized_line(l) for l in visual);got=source.compact(''.join(h.fac[i]));err=compare(exp,got)
                    if err:errors.append((i,'facsimile transcription',err))
                    else:counts['facsimile_text_equal']+=1
                # Compare each definition without its original numeric marker.
                for n,txt,_ in source.note_defs(notes,i):
                    # Render this actual Markdown inline in the reader, and
                    # remove its editorial source-page link. Compare source
                    # text stripped of serialization (escaped markup and tags).
                    expected=re.sub(r'</?(?:em|strong|sup)>','',txt).replace('<https://','https://').replace('<http://','http://').replace('>&#91;','&#91;')
                    import html
                    exp=source.compact(html.unescape(expected));got=source.compact(''.join(h.foot[n]));
                    err=compare(exp,got)
                    if err:errors.append((i,'note '+str(n),err))
                    else:counts['notes_equal']+=1
    print(dict(counts));print('Differences',len(errors))
    for e in errors[:40]:print(e)
    if errors:raise SystemExit(1)


if __name__=='__main__':main()
