"""Visual-order reconstruction of RTL lines from char bboxes."""
import pymupdf as fitz, unicodedata, re, sys, json
LTR = re.compile(r'[A-Za-z0-9\u0660-\u0669]')
def is_ltr(c): return bool(re.match(r'[A-Za-z0-9]', c))
def norm(s):
    s = unicodedata.normalize('NFKC', s)
    return s
def fixpar(s):
    out=[]; st=[]
    for ch in s:
        if ch==')':
            if st and st[-1]=='n': st.pop(); out.append(ch)
            else: st.append('i'); out.append('(')
        elif ch=='(':
            if st and st[-1]=='i': st.pop(); out.append(')')
            else: st.append('n'); out.append(ch)
        else: out.append(ch)
    return ''.join(out)
def line_text(chars):
    # chars: list of (x0,x1,c,size)
    chars = [c for c in chars if c[2] not in ('\u200f','\u200e','\u202b','\u202c','\u202a')]
    if not chars: return ''
    DIA=set(chr(c) for c in list(range(0x64B,0x653))+[0x670])
    zs=[c[0] for c in chars if c[1]-c[0]<0.05 and c[2] not in DIA and c[2]!=' ']
    keep=[]
    for c in chars:
        if c[2]==' ' and any(abs(z-c[0])<0.3 or abs(z-c[1])<0.3 for z in zs):
            continue
        keep.append(c)
    chars=keep
    idx=sorted(range(len(chars)), key=lambda i:(-round(chars[i][1],1), chars[i][2] in DIA, i))
    s=''.join(chars[i][2] for i in idx)
    # reverse LTR runs (latin/digits with inner neutrals)
    def rev(m): return m.group(0)[::-1]
    s=re.sub(r'[A-Za-z0-9\u0660-\u0669](?:[A-Za-z0-9\u0660-\u0669 .,:;/\-–&%+@_\'’?!()]*[A-Za-z0-9\u0660-\u0669])?', rev, s)
    return re.sub(r' {2,}',' ',norm(s)).strip()
def page_lines(page):
    raw=page.get_text('rawdict')
    lines=[]
    for b in raw['blocks']:
        for l in b.get('lines',[]):
            chars=[]; sizes=[]; fonts=[]
            for sp in l['spans']:
                for ch in sp['chars']:
                    chars.append((ch['bbox'][0],ch['bbox'][2],ch['c'],sp['size']))
                sizes.append(sp['size']); fonts.append(sp['font'])
            t=line_text(chars)
            if t:
                lines.append(dict(text=t,y=l['bbox'][1],y1=l['bbox'][3],x0=l['bbox'][0],x1=l['bbox'][2],size=max(sizes),font=fonts[0]))
    return lines
if __name__=='__main__':
    d=fitz.open(sys.argv[1]); a=int(sys.argv[2]); b=int(sys.argv[3])
    for pn in range(a,b+1):
        print(f'\n===== {pn} =====')
        p=d[pn-1]; h=p.rect.height
        ls=page_lines(p)
        ls.sort(key=lambda l:(round(l['y']/3),-l['x1']))
        for l in ls:
            if l['y']<h*.06 or l['y']>h*.93: continue
            print(f"[{l['size']:.0f}] {l['text']}")
