import json, re, collections, sys
S = json.load(open('g6.json'))
AR = re.compile(r'[\u0621-\u064A]+')
# ---- corpus for ligature repair
cnt = collections.Counter()
def texts():
    for s in S:
        for b in s['blocks']:
            if b[0] == 'table':
                for r in b[1]:
                    for c in r: yield c
            elif b[0] != 'img': yield b[1]
for t in texts():
    cnt.update(AR.findall(t))
cache = {}
def variants(w):
    out = []
    # lam-alef swap: internal "ال" -> "لا"
    for m in re.finditer('ال', w):
        if m.start() == 0: continue
        if m.start() in (1,) and w[0] in 'وبفكل': continue
        out.append(w[:m.start()] + 'لا' + w[m.end():])
    # hamza/letter swaps
    for i in range(len(w)-1):
        a, b = w[i], w[i+1]
        if (b in 'أإ' and a not in 'اأإ') or (a in 'أإ' and b not in 'اأإ'):
            out.append(w[:i] + b + a + w[i+2:])
    return out
def fixword(w):
    if w in cache: return cache[w]
    best = w
    n = cnt[w]
    for v in variants(w):
        if w in ('ثالث','الأصلي') : continue
        if cnt[v] >= max(2, 3 * n):
            best = v if cnt[v] > cnt.get(best, 0) or best == w else best
    cache[w] = best
    return best
MANUAL = {'الصالحيات': 'الصلاحيات', 'صالحيات': 'صلاحيات', 'خالل': 'خلال', 'والأخالقية': 'والأخلاقية', 'الأخالقية': 'الأخلاقية', 'إغالق': 'إغلاق', 'لإغالق': 'لإغلاق', 'مالحظة': 'ملاحظة', 'العالمات': 'العلامات', 'لإلدارة': 'للإدارة', 'الإغالق': 'الإغلاق', 'التنفيي': 'التنفيذي', 'التنفيذة': 'التنفيذية', 'الدقية': 'الدقيقة', 'الوطنة': 'الوطنية', 'العائل ة': 'العائلية', 'والنما ج': 'والنماذج', 'لغإلاق': 'لإغلاق', 'الكريم ن': 'الكريمين', 'المأثلة': 'الأمثلة', 'المأان': 'الأمان', 'الصألي': 'الأصلي', 'السأاسي': 'الأساسي', 'بالساتثناء': 'بالاستثناء', 'مشكلتا': 'مشكلات'}
def fixtext(t):
    for k, v in MANUAL.items():
        t = re.sub(r'(?<![\u0621-\u064A])' + re.escape(k) + r'(?![\u0621-\u064A])', v, t)
    t = AR.sub(lambda m: fixword(m.group(0)), t)
    t = t.replace('الملموس عاد خلال', 'الملموس عادةً خلال')
    # parentheses & numbering
    t = re.sub(r'(^|\s)(\d{1,2})\( ', r'\1\2) ', t)
    t = re.sub(r'المحور G6-0(\d)\( (\d)\)', r'المحور \2 (G6-0\1)', t)
    t = t.replace('Delegation of DOA( Authority)', 'Delegation of Authority (DOA)')
    t = re.sub(r'& ([A-Za-z]+)\( \)([A-Za-z]+)', r'(\1 & \2)', t)
    t = re.sub(r'([A-Za-z]+)\( \)([A-Za-z]+) &', r'(\1 & \2)', t)
    t = re.sub(r'([A-Za-z]+)\( \)([A-Za-z][A-Za-z ]*[A-Za-z])', r'(\1 \2)', t)
    t = re.sub(r'\(([A-Z][^()]*?) \)(\d{4}(?:/\d{4})?(?:, \d{4})?)', r'(\1, \2)', t)
    t = re.sub(r';([A-Z][^()]*?\d{4})\( \)([A-Z][^()]*?\d{4})', r'(\2; \1)', t)
    t = re.sub(r',([A-Z][a-z]+)\( \)(\d{4})', r'(\1, \2)', t)
    t = re.sub(r'\(\.([A-Z][^()]*?)\)', r'(\1.)', t)          # (.Hammond et al) -> (Hammond et al.)
    t = re.sub(r'\(\.Hammond et al\)', '(Hammond et al.)', t)
    t = t.replace('(.Hammond et al)', '(Hammond et al.)').replace('.Hammond et al', 'Hammond et al.')
    t = re.sub(r'%(\d+(?:\.\d+)?)', r'\1%', t)               # %20 -> 20%
    t = re.sub(r'(\d)([\u0621-\u064A])', r'\1 \2', t) if False else t
    t = re.sub(r'\s+([،,.:؛])', r'\1', t)
    t = re.sub(r'([\u0621-\u064A])([ً])', r'\1\2', t)
    return re.sub(r'\s{2,}', ' ', t).strip()
