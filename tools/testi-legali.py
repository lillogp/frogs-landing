#!/usr/bin/env python3
"""Prepara il testo di Termini e Informativa per il registro del database (app) partendo dalle pagine del sito.

Il testo che l'app mostra e quello che il sito pubblica devono essere lo stesso: la fonte è sempre termini.html / privacy.html.
Uso:  python3 tools/testi-legali.py            -> scrive dist-legali/termini.txt e privacy.txt e stampa le impronte (SHA-256)
Poi la nuova versione si inserisce nel registro con publish_legal(versione, riassunto, testo_termini, testo_privacy, riferimento)
nello stesso momento in cui si pubblicano le pagine del sito. Formato: '# titolo', '## titoletto', '- elenco', righe vuote tra paragrafi.
"""
import hashlib, html, os, re, sys
from html.parser import HTMLParser

class P(HTMLParser):
    def __init__(s):
        super().__init__(convert_charrefs=True); s.out=[]; s.cur=''; s.kind='p'; s.skip=0; s.row=None; s.cell=None; s.href=None
    def flush(s):
        t=re.sub(r'[ \t\r\n ]+',' ',s.cur).strip()
        if t:
            pre={'h1':'# ','h2':'## ','h3':'## ','li':'- '}.get(s.kind,'')
            if pre!='- ' and s.out and s.out[-1].startswith('- '): s.out.append('')
            s.out.append(pre+t)
            if s.kind!='li': s.out.append('')
        s.cur=''
    def handle_starttag(s,tag,a):
        a=dict(a)
        if tag in('style','script','head','nav'): s.skip+=1; return
        if a.get('class') in('top','foot-nav'): s.skip+=1; s.skipcls=tag; return
        if s.skip: return
        if tag in('h1','h2','h3','p','li'): s.flush(); s.kind=tag
        elif tag=='br': s.cur+=' '
        elif tag=='tr': s.flush(); s.row=[]
        elif tag in('td','th'): s.cell=''
        elif tag=='a': s.href=a.get('href')
    def handle_endtag(s,tag):
        if tag in('style','script','head','nav'): s.skip=max(0,s.skip-1); return
        if s.skip:
            if tag=='div' and s.skip: s.skip=max(0,s.skip-1)
            return
        if tag in('h1','h2','h3','p','li'): s.flush(); s.kind='p'
        elif tag in('td','th') and s.row is not None:
            s.row.append(re.sub(r'\s+',' ',s.cell or '').strip()); s.cell=None
        elif tag=='tr' and s.row is not None:
            if any(s.row): s.out.append('- '+' | '.join(s.row))
            s.row=None
        elif tag=='table': s.out.append('')
        elif tag=='a':
            if s.href and s.href.startswith(('http','mailto')) and not s.href.startswith('mailto'): pass
            s.href=None
    def handle_data(s,d):
        if s.skip: return
        if s.cell is not None: s.cell+=d
        else: s.cur+=d

def testo(path):
    p=P(); p.feed(open(path,encoding='utf-8').read()); p.flush()
    t='\n'.join(p.out); t=re.sub(r'\n{3,}','\n\n',t).strip()+'\n'
    return t

if __name__=='__main__':
    base=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    dest=os.path.join(base,'dist-legali'); os.makedirs(dest,exist_ok=True)
    for nome in ('termini','privacy'):
        t=testo(os.path.join(base,nome+'.html'))
        open(os.path.join(dest,nome+'.txt'),'w',encoding='utf-8').write(t)
        print(f'{nome}: {len(t)} caratteri, sha256 {hashlib.sha256(t.encode()).hexdigest()}')
