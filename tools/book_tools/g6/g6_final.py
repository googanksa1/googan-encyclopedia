import json, re, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from g6_clean import S, fixtext
NS = lambda x: re.sub(r'\s+', '', x)
CAPTION = re.compile(r'^(جدول|الشكل|أداة|مثال تطبيقي|خارطة التنفيذ|خطة الاستجابة|مصفوفة|جدول إيقاع|تكييف|خطة المكاسب|ملخص المؤشرات|الجدول الزمني|خطة التفعيل|الفروقات|التعهدات|خريطة القراءة|موازنة التدفقات)')
HEAD_IN = re.compile(r'\s(?=(?:1[0-8]|[1-9])\. (?:مقياس|خطة|قائمة|الأخطاء|مؤشرات|بروتوكول|مفاضلة|تكييف|المراجع|نموذج جوجان)[^\d]{8,})')
def split_par(t):
    """paragraph text -> list of blocks (p / h3 / check)"""
    out = []
    for piece in HEAD_IN.split(t):
        piece = piece.strip()
        if not piece: continue
        m = re.match(r'^((?:1[0-8]|[1-9])\. [^☐]{8,120}?)(?=\s(?:☐|[\u0621-\u064A]+ [\u0621-\u064A]+ ))', piece)
        hm = re.match(r'^((?:1[0-8]|[1-9])\. (?:مقياس|خطة|قائمة|الأخطاء|مؤشرات|بروتوكول|مفاضلة|تكييف|المراجع)[^☐]*?)(?=☐|$|\s(?:مصفوفة|خارطة|خطة المكاسب|التحول|تحويل|اختراق|الخلط|اتخاذ|التفويض|تحوّل)\s)', piece)
        if hm:
            out.append(['h3', hm.group(1).strip()]); piece = piece[hm.end():].strip()
            if not piece: continue
        if '☐' in piece:
            items = [x.strip() for x in piece.split('☐') if x.strip()]
            out.append(['check', items]); continue
        if CAPTION.match(piece) and len(piece) < 160:
            out.append(['cap', piece]); continue
        out.append(['p', piece])
    return out

def clean_table(rows):
    rows = [[fixtext(c) for c in r] for r in rows]
    blocks, cur = [], []
    def flush():
        nonlocal cur
        if cur:
            # drop empty columns
            n = max(len(r) for r in cur)
            cur = [r + [''] * (n - len(r)) for r in cur]
            keep = [j for j in range(n) if any(r[j] for r in cur)]
            cur = [[r[j] for j in keep] for r in cur]
            # merge continuation rows: anchor column = the one filled once per logical row
            head, body = cur[:1], cur[1:]
            anchor = None
            if len(cur[0]) >= 2 and len(body) >= 2:
                counts = [(sum(1 for r in body if r[j]), j) for j in range(len(cur[0]))]
                c, j = min((c, j) for c, j in counts if c >= 1) if any(c for c, _ in counts) else (0, None)
                if j is not None and body[0][j] and c <= 0.7 * len(body): anchor = j
            merged = list(head)
            for r in body:
                cont = (anchor is not None and not r[anchor]) or (anchor is None and not r[0] and any(r[1:]))
                if len(merged) > 1 and cont:
                    merged[-1] = [(a + ' ' + b).strip() for a, b in zip(merged[-1], r)]
                else: merged.append(r)
            merged = [[c.replace('( × 100', ') × 100').replace('([ ](', '([ ])').replace('( ×', ') ×') for c in r] for r in merged]
            if len(merged) >= 1 and len(merged[0]) >= 2: blocks.append(['table', merged])
            elif merged:
                for r in merged: blocks.extend(split_par(' '.join(x for x in r if x)))
        cur = []
    for r in rows:
        ne = [c for c in r if c]
        if not ne: continue
        if len(ne) == 1 and (len(ne[0]) > 70 or CAPTION.match(ne[0]) or re.match(r'^(1[0-8]|[1-9])\. ', ne[0])):
            flush(); blocks.extend(split_par(ne[0])); continue
        cur.append(r)
    flush()
    return blocks

KEEP_LABEL = re.compile(r'^(القسم|المحور|جدول|الشكل|أداة|مثال تطبيقي|حالة تاريخية|محاكاة|السؤال التنفيذي|ملحق|الخاتمة|خريطة|تكريم|منظومة|خبرات|فريق الإعداد)')
GLOSS_EXTRA = [["هامش الربح التشغيلي", "Operating Margin (EBIT %)", "نسبة الربح الناتج عن النشاط الأساسي قبل الفوائد والضرائب إلى إجمالي المبيعات."],
               ["رأس المال العامل", "Working Capital", "السيولة المتاحة لتشغيل النشاط اليومي (الأصول المتداولة مطروحًا منها الالتزامات المتداولة)."],
               ["تحليل الحساسية", "Sensitivity Analysis", "اختبار أثر تغير المبيعات أو التكاليف على الربحية والسيولة عبر ثلاثة سيناريوهات."],
               ["التعاقب القيادي", "Succession Planning", "إعداد وتأهيل كوادر الصف الثاني لتولي المناصب الحرجة دون تعطل الأعمال."],
               ["ملكية المشكلة ومسؤولية حلها", "Management Time / Monkey Rule", "قاعدة Oncken & Wass التي تمنع عودة المشكلات التشغيلية إلى مكتب القائد التنفيذي."],
               ["قيادة التغيير", "Leading Change (Kotter)", "المنهجية ذات المراحل الثماني لإحداث تحول مؤسسي مستدام وكسر مقاومة التغيير."]]
REFS = [
 "Robinson, G. (2004). I'll Show Them Who's Boss: The Six Secrets of Successful Management. BBC Books. ISBN 978-0-563-52139-6. (المرجع الأساسي للحالات التاريخية والمفاهيم الستة؛ واعتُمد في قراءته على ترجمة عربية داخلية غير منشورة أعدّتها شركة جوجان — مكتب ترجمة معتمد.)",
 "Drucker, P. F. (2006). The Effective Executive: The Definitive Guide to Getting the Right Things Done. HarperBusiness. (Original work published 1967).",
 "Edmondson, A. C. (2018). The Fearless Organization: Creating Psychological Safety in the Workplace for Learning, Innovation, and Growth. John Wiley & Sons. ISBN 978-1-119-47724-2.",
 "Goffee, R., & Jones, G. (2000). Why Should Anyone Be Led by You? Harvard Business Review, 78(5), 62–70.",
 "Hammond, J. S., Keeney, R. L., & Raiffa, H. (1998). The Hidden Traps in Decision Making. Harvard Business Review, 76(5), 47–58.",
 "International Organization for Standardization (ISO). (2018). ISO 31000:2018 — Risk management — Guidelines.",
 "Kaplan, R. S., & Norton, D. P. (1992). The Balanced Scorecard — Measures That Drive Performance. Harvard Business Review, 70(1), 71–79.",
 "Kaplan, R. S., & Norton, D. P. (1996). The Balanced Scorecard: Translating Strategy into Action. Harvard Business School Press. ISBN 0-87584-651-3.",
 "Kotter, J. P. (2012). Leading Change (With a New Preface by the Author). Harvard Business Review Press. (Original work published 1996).",
 "OECD. (2023). G20/OECD Principles of Corporate Governance 2023. OECD Publishing.",
 "Oncken, W., Jr., & Wass, D. L. (1999). Management Time: Who's Got the Monkey? Harvard Business Review, 77(6), 178–186. (Original work published 1974).",
]
def fix_ref_line(t):
    t = t.strip()
    m = re.match(r'^([.,;—-]+)\s*(.*)$', t)
    if m: t = m.group(2) + m.group(1).replace('—', '')
    return t

out = []
for si, s in enumerate(S):
    if si == 0: continue   # rights + index pages: shown as book info instead
    blocks = []; refs = []
    for b in s['blocks']:
        k = b[0]
        if k == 'img':
            blocks.append(['img', b[1], b[2], b[3], b[4]]); continue
        if k == 'table':
            blocks.extend(clean_table(b[1])); continue
        t = fixtext(b[1])
        if not t: continue
        if k == 'small' and re.match(r'^[.,(]?[A-Z]', t) and re.search(r'\(\d{4}\)', t + ' ' ) or (k == 'small' and refs and re.match(r'^[.,]?[A-Za-z]', t) and not re.search('[\u0621-\u064A]', t)):
            t = fix_ref_line(t)
            if refs and not re.match(r'^([A-Z][A-Za-z\-]+, [A-Z]\.|OECD\.|International|[A-Z][a-z]+, [A-Z]\. ?[A-Z]?\.)', t):
                refs[-1] += ' ' + t
            else: refs.append(t)
            continue
        if refs:
            blocks.append(['refs', refs]); refs = []
        if k == 'label':
            if KEEP_LABEL.match(t) and len(t) > 6: blocks.append(['cap', t])
            continue
        if k == 'h2':
            if blocks and blocks[-1][0] == 'h2': blocks[-1][1] += ' ' + t
            else: blocks.append(['h2', t])
            continue
        if k == 'h3': blocks.append(['h3', t]); continue
        if k == 'small':
            blocks.append(['cap' if len(t) < 140 else 'p', t]); continue
        blocks.extend(split_par(t))
    if refs: blocks.append(['refs', refs])
    for b in blocks:
        if b[0] == 'refs':
            nr = []
            for x in b[1]:
                m = re.match(r'^([A-Za-z]+)[^()]*?\((\d{4})\)', x)
                hit = next((R for R in REFS if m and R.startswith(m.group(1)) and '(' + m.group(2) + ')' in R), None) if m else None
                if hit and 'المرجع الأساسي' in hit: hit = hit.split(' (المرجع الأساسي')[0]
                nr.append(hit or x)
            b[1] = nr
    # section-specific patches
    if s['page'] == 15:
        for b in blocks:
            if b[0] == 'table' and 'المصطلح العربي' in b[1][0][0] if b[1] and b[1][0] else False:
                b[1] = [r for r in b[1] if len(r) == 3] + GLOSS_EXTRA
        blocks = [b for b in blocks if not (b[0] == 'table' and b[1] and b[1][0][0] == '' )]
    if s['page'] == 137:
        blocks = [b for b in blocks if b[0] in ('img', 'cap', 'h2')][:3] + [['h3', 'أولًا: المرجع الأساسي'], ['refs', REFS[:1]], ['h3', 'ثانيًا: المراجع الأكاديمية والمهنية الدولية'], ['refs', REFS[1:]]] + \
                 [b for b in blocks if b[0] == 'h3' and 'ثالثًا' in b[1]][:1] + [b for b in blocks if b[0] == 'p' and re.match(r'^[123]\. ', b[1])]
    # drop "توقيعات الاعتماد" and blank-form lines
    blocks = [b for b in blocks if not (b[0] in ('p', 'cap') and re.search(r'_{6,}', b[1]))]
    # dedupe tables whose text already appeared
    seen = ''; nb = []
    for b in blocks:
        if b[0] == 'table':
            txt = NS(''.join(''.join(r) for r in b[1]))
            if len(txt) > 40 and txt in seen: continue
            # near-duplicate: >85% of rows already seen
            rows = [NS(''.join(r)) for r in b[1]]
            if len(rows) > 1 and sum(1 for r in rows if r and r in seen) >= 0.85 * len(rows): continue
            seen += txt + '|' + '|'.join(rows)
        elif b[0] in ('p', 'h3', 'cap'): seen += NS(b[1])
        nb.append(b)
    out.append(dict(page=s['page'], printed=s['page'], title=s['title'], sub=s['sub'], last=s['last'], blocks=nb))
json.dump(out, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(out), sum(len(s['blocks']) for s in out))
# ---- last-mile phrase repairs on the whole contents file
REP = [("المؤشرات الاستباقية تتنبأ بالأداء المستقبلي مثل — Leading( )سرعة إغلاق القرارات", "المؤشرات الاستباقية (Leading — تتنبأ بالأداء المستقبلي مثل سرعة إغلاق القرارات)"),
       ("Arrow Ford Dealer( )ويلز –", "(Arrow Ford Dealer) – ويلز،"), ("– Old Manor Hotel( )اسكتلندا", "(Old Manor Hotel) – اسكتلندا."),
       ("County( )إيبكس – Linen", "(County Linen) – إيبكس."), ("— Simulated Outcomes( )افتراضية", "(افتراضية — Simulated Outcomes)"),
       ("G6( )Enterprise Rollout", "(G6 Enterprise Rollout)")]
txt = json.dumps(out, ensure_ascii=False)
for a, b in REP:
    txt = txt.replace(json.dumps(a, ensure_ascii=False)[1:-1], json.dumps(b, ensure_ascii=False)[1:-1])
out = json.loads(txt)
for s in out:
    s['blocks'] = [b for b in s['blocks'] if not (b[0] == 'cap' and b[1].startswith('.') and 'Original' in b[1])]
json.dump(out, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
# ---- form noise in the toolkit: blank header fields, quarter tick boxes, repeated approval notes
for s in out:
    nb, seenp = [], set()
    for b in s['blocks']:
        if b[0] == 'check':
            b[1] = [x for x in b[1] if '___' not in x and not re.match(r'^Q\d', x)]
            if not b[1]: continue
        if b[0] in ('p', 'cap') and ('___' in b[1] or b[1].startswith('توقيعات الاعتماد') or b[1].startswith('المثال التطبيقي المحلول ومعايير الاعتماد') or re.match(r'^(Q\d|نموذج العمل التنفيذي رقم)', b[1])):
            continue
        if b[0] == 'p' and b[1].startswith('توصية الاعتماد والحوكمة'):
            if 'appr' in seenp: continue
            seenp.add('appr')
        if b[0] == 'table':
            b[1] = [r for r in b[1] if not any('___' in c or c.startswith('توصية الاعتماد') or c.startswith('توقيعات الاعتماد') for c in r)]
            b[1] = [[re.sub(r'نموذج العمل التنفيذي رقم \(\d+\)\s*', '', c) for c in r] for r in b[1]]
            b[1] = [r for r in b[1] if any(c.strip() for c in r)]
            if len(b[1]) < 2: continue
        if b[0] == 'p' and b[1] in seenp: continue
        if b[0] == 'p': seenp.add(b[1])
        nb.append(b)
    s['blocks'] = nb
json.dump(out, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
# ---- toolkit chapter: one clean entry per model (the printed forms stay in the reader/PDF, the fillable ones in Excel)
MODELS = [("نموذج التقييم الذاتي للرئيس التنفيذي", "ستة أبعاد قيادية بأوزان استرشادية: الوضوح الاستراتيجي 20%، وجودة وسرعة القرار 20%، والمساءلة والحوكمة 20%، وكفاءة الفريق التنفيذي 15%، وانضباط التنفيذ 15%، والتواصل القيادي 10%. تُعطى كل بعد درجة من 1 إلى 5، والنتيجة = (مجموع النواتج الموزونة ÷ 5) × 100؛ وفي المثال المحلول (شركة افتراضية) بلغت 39.5%."),
          ("نموذج تشخيص الفجوات الإدارية", "يربط كل مجال (القيادة، التخطيط، الالتزام، القرار والتفويض والتواصل) بالعرض الظاهر وسببه الجذري والنموذج المعالج في G6. والمثال المحلول يقرن كل فرضية بدليل الإثبات المطلوب، مثل مقارنة جدول المصنع بأوامر البيع لـ 60 يومًا قبل الحكم على سبب تأخر التسليم."),
          ("نموذج الخطة الاستراتيجية المختصرة", "الأولوية، والهدف الكمي، والمبادرة، والمالك والميزانية في صفحة واحدة. والمثال المحلول يضيف خط الأساس والمستهدف والقيود الحاكمة، مثل رفع هامش الربح التشغيلي من 5.5% إلى 12% خلال 12 شهرًا مع مراجعة شهرية لحساسية أسعار المواد الخام."),
          ("بطاقة الأداء التنفيذي (BSC)", "المنظورات الأربعة (المالي، والعملاء، والعمليات الداخلية، والتعلم والنمو) بهدف ومؤشر ومستهدف لكل منها. والمثال المحلول يذكر المعادلات ومصادر البيانات: هامش EBIT، والتسليم بالموعد، ونسبة الهدر، وجاهزية الصف الثاني."),
          ("نموذج خطة تحسين التزام العاملين", "السبب المشخّص والتدخل المقترح والمسؤول والموعد، مثل اجتماعات 1:1 شهرية موثقة لضعف المتابعة، وميثاق صراحة وجلسات استماع لغياب الأمان النفسي، مع ضوابط سرية الاستبيان (دمج أي فريق أقل من 5 أفراد وحذف التعليقات الكاشفة)."),
          ("مصفوفة اتخاذ القرارات الصعبة", "مقارنة البدائل (إصلاح، هيكلة، إغلاق أو تخارج) بأثرها المالي ومخاطرها القانونية. وفي المثال المحلول رُفض الإبقاء على خط خاسر (خسارة 2,160,000 ر.س) واعتُمد الإغلاق المنظم بوفر صافٍ 1,400,000 ر.س بعد تكلفة إغلاق 760,000 ر.س ومراجعة نظام العمل."),
          ("مصفوفة تفويض الصلاحيات (DOA)", "سقف كل مستوى (مدير الإدارة، الرئيس التنفيذي، مجلس الإدارة) لكل نوع قرار. والمثال المحلول: مشتريات تشغيلية ضمن الموازنة حتى 75,000 ر.س للمدير و300,000 ر.س للرئيس التنفيذي، وما يتجاوز ذلك أو يقع خارج الموازنة للمجلس."),
          ("مصفوفة RACI لتوزيع المسؤوليات", "المنفذ (R) والمساءل (A، جهة واحدة) والمستشار (C) والمبلَّغ (I) لكل نشاط، مطبقة في المثال على مبادرة أتمتة خطوط التغليف."),
          ("نموذج تقرير الإدارة العليا الشهري", "الملخص التنفيذي والاستثناءات التي تتجاوز 5% والإجراء المطلوب. وفي المثال: تأخر تحصيل الذمم 11.4% مقابل عتبة 8% (إجراء خلال 7 أيام)، وانحراف تكلفة المواد +2.1% ضمن النطاق فلا يُصعّد."),
          ("نموذج محضر الاجتماع التنفيذي", "البند والقرار المتخذ والمالك الفردي وتاريخ التسليم، مع ترقيم القرارات وربطها بالمستند المرجعي وموعد التحقق."),
          ("سجل قرارات مجلس الإدارة / التنفيذية", "رقم القرار وتاريخه وملخصه وحالته، مع ذكر الصلاحية النظامية (النظام الأساسي أو الجمعية العامة) ودليل الإغلاق الرسمي."),
          ("نموذج خطة التواصل المؤسسي", "الجمهور والرسالة والقناة والتوقيت وآلية تأكيد الفهم. وفي المثال: لقاء عام وتعميم لمصفوفة الصلاحيات الجديدة مع استبيان فهم من 5 أسئلة."),
          ("نموذج إدارة الأزمات", "المراحل بمهلها: الاحتواء (0–2 ساعة) بالتحقق من الحقائق ومنع التصريح الفردي، ثم البيان والمعالجة خلال 12 ساعة. والمثال سيناريو توقف مورد رئيس وتفعيل المورد الاحتياطي خلال 14 يومًا."),
          ("جدول مؤشرات الأداء الرئيسية (KPIs)", "المؤشر والمعادلة والمصدر والمالك والمستهدف، مع عتبة الإنذار ومعالجة البيانات المفقودة: القيمة المفقودة تُسجل «غير مستوفى»."),
          ("نموذج خطة التحول المؤسسي 90 يومًا", "الأيام 1–30 للتشخيص والحسم وDOA، والأيام 31–60 للاستراتيجية والهيكلة و1:1، والأيام 61–90 للوحة المؤشرات والتقييم الربعي، ولكل مرحلة اعتمادية مسبقة وبوابة انتقال إلزامية."),
          ("قائمة التحقق الشهرية للرئيس التنفيذي", "أسئلة المراجعة الشهرية: السيولة والموازنة، والقرارات المعلقة، والكفاءات والحوكمة، مع دليل الإثبات وتاريخ الإجراء التصحيحي.")]
for s in out:
    if s['page'] == 92:
        head = []
        for b in s['blocks']:
            if b[0] == 'h3': break
            head.append(b)
        nb = [b for b in head if b[0] != 'img']
        for i, (t, d) in enumerate(MODELS):
            pg = 93 + 2 * i
            nb += [['h3', f'{i + 1}. {t}'], ['p', d], ['p', f'القالب الفارغ في صفحة {pg} من الكتاب، ومثاله المحلول في صفحة {pg + 1}.']]
        s['blocks'] = nb
json.dump(out, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
ROLES = [["الدور القيادي", "المحاور ذات الأولوية القصوى", "الأدوات الأساسية للتطبيق الفوري", "الإيقاع المقترح للمتابعة"],
         ["رئيس وأعضاء مجلس الإدارة", "المحور 1 (القيادة والقرار) + المحور 5 (التفويض والحوكمة)", "ميثاق صلاحيات الشركاء + مصفوفة DOA + تقرير المجلس الموحد", "اجتماع ربع سنوي + مراجعة شهرية للاستثناءات"],
         ["الرئيس التنفيذي / المدير العام", "جميع المحاور الستة (G6-01 إلى G6-06) + دراسة الحالة", "بطاقة الأداء المتوازن + سجل القرارات الحرجة + خطة 7/30/90 يومًا", "مراجعة أسبوعية للقرارات + لقاء شهري 1:1"],
         ["المدير المالي (CFO)", "المحور 2 (التحكم بالمستقبل) + المحور 4 (القرارات الحاسمة)", "موازنة المبادرات + اختبار الحساسية + سجل المخاطر ISO 31000", "لوحة نبض أسبوعية + إغلاق شهري منضبط"],
         ["مدير الموارد البشرية", "المحور 3 (الالتزام والأمان النفسي) + المحور 6 (التواصل)", "مقياس الأمان النفسي + خطة التعاقب + استبيان استيعاب التغيير", "مراجعة دوران الكفاءات شهريًا + تقييم فصلي"],
         ["مديرو الإدارات والصف الثاني", "المحور 3 (المساءلة) + المحور 5 (آلية Oncken & Wass)", "مصفوفة RACI + نموذج رفع المشكلة مع بديلين + قائمة التحقق", "جلسات ميدانية أسبوعية + التزام بمؤشرات القسم"]]
for s in out:
    if s['page'] == 14:
        s['blocks'] = [(['table', ROLES] if b[0] == 'table' else b) for b in s['blocks']]
json.dump(out, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
