import sys, json, re
sys.path.insert(0, __file__.rsplit('/',1)[0])
import pymupdf as fitz
from rtl_extract import line_text, fixpar
pdf, toc_f, out_f, img_dir = sys.argv[1:5]
d = fitz.open(pdf)
import os; os.makedirs(img_dir, exist_ok=True)

def chars_in(page_raw, rect=None):
    lines = []
    for b in page_raw['blocks']:
        for l in b.get('lines', []):
            ch = []; sizes = []
            for sp in l['spans']:
                for c in sp['chars']:
                    cx = (c['bbox'][0]+c['bbox'][2])/2; cy = (c['bbox'][1]+c['bbox'][3])/2
                    if rect and not (rect[0]-1 <= cx <= rect[2]+1 and rect[1]-1 <= cy <= rect[3]+1):
                        continue
                    ch.append((c['bbox'][0], c['bbox'][2], c['c'], sp['size']))
                if sp['chars']: sizes.append(sp['size'])
            if ch:
                lines.append(dict(chars=ch, y=l['bbox'][1], y1=l['bbox'][3], x0=l['bbox'][0], x1=l['bbox'][2], size=max(sizes) if sizes else 10, font=l['spans'][0]['font']))
    return lines

def cell_text(raw, bbox):
    ls = chars_in(raw, bbox)
    ls.sort(key=lambda l: l['y'])
    # merge lines with same y
    out = []
    for l in ls:
        t = line_text(l['chars'])
        if t: out.append(t)
    return fixpar(' '.join(out)).strip()

def page_blocks(pn):
    p = d[pn-1]; h = p.rect.height
    raw = p.get_text('rawdict')
    tabs = p.find_tables().tables
    tboxes = [t.bbox for t in tabs]
    items = []
    for t in tabs:
        rows = []
        for r in t.rows:
            cells = [cell_text(raw, c) if c else '' for c in r.cells]
            cells = cells[::-1]  # RTL
            if any(cells): rows.append(cells)
        items.append(dict(y=t.bbox[1], kind='table', rows=rows))
    # images
    for i, info in enumerate(p.get_image_info(xrefs=True)):
        bb = info['bbox']
        if (bb[2]-bb[0]) < 120 or (bb[3]-bb[1]) < 60: continue
        if bb[1] < h*.05: continue
        fn = f'p{pn:03d}-{i+1}.png'
        pix = p.get_pixmap(clip=fitz.Rect(bb), dpi=150)
        pix.save(os.path.join(img_dir, fn))
        items.append(dict(y=bb[1], kind='img', file=fn, w=pix.width, h=pix.height))
    for l in chars_in(raw):
        if l['y'] < h*.055 or l['y'] > h*.925: continue
        cy = (l['y']+l['y1'])/2; cx=(l['x0']+l['x1'])/2
        if any(b[0]-2 <= cx <= b[2]+2 and b[1]-2 <= cy <= b[3]+2 for b in tboxes): continue
        t = line_text(l['chars'])
        if not t: continue
        items.append(dict(y=l['y'], y1=l['y1'], x0=l['x0'], x1=l['x1'], size=l['size'], font=l['font'], kind='line', text=t))
    # sort by y then right-first
    items.sort(key=lambda it: (round(it['y']/2.5), -it.get('x1', 0)))
    return items

toc = []
for ln in open(toc_f, encoding='utf-8'):
    ln = ln.strip()
    if not ln or ln.startswith('#'): continue
    parts = [x.strip() for x in ln.split('|')]
    toc.append(dict(page=int(parts[0]), title=parts[1], sub=parts[2] if len(parts) > 2 else ''))
secs = []
for i, s in enumerate(toc):
    last = toc[i+1]['page']-1 if i+1 < len(toc) else len(d)
    blocks = []
    prev = None
    for pn in range(s['page'], last+1):
        for it in page_blocks(pn):
            if it['kind'] != 'line':
                blocks.append([it['kind'], it.get('rows') or it.get('file'), pn] if it['kind']=='table' else ['img', it['file'], pn, it['w'], it['h']]); prev = None; continue
            sz = it['size']; t = it['text']
            k = 'h2' if sz >= 16.5 else 'h3' if sz >= 13 else ('label' if sz < 10 else ('small' if sz < 11.5 else 'p'))
            if re.match(r'^(القسم|المحور)\s*\d+$', t) and sz < 11: k = 'label'
            if prev and prev['k'] == k and prev['pn'] == pn and k in ('p', 'h2', 'h3', 'small') and it['y'] - prev['y1'] < sz*0.9 \
               and not re.match(r'^([٠-٩0-9]+[.\-)]\s|•|▪|■|◄|✓|☐|-\s)', t) and abs(it['x1'] - prev['x1']) < 25:
                blocks[-1][1] += ' ' + t
            else:
                blocks.append([k, t, pn])
            prev = dict(k=k, pn=pn, y1=it['y1'], x1=it['x1'])
    for b in blocks:
        if b[0] in ('p','h2','h3','small','label'): b[1] = fixpar(re.sub(r'\s{2,}', ' ', b[1])).strip()
    secs.append(dict(page=s['page'], printed=s['page'], title=s['title'], sub=s['sub'], last=last, blocks=blocks))
json.dump(secs, open(out_f, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('sections', len(secs), 'blocks', sum(len(s['blocks']) for s in secs))
