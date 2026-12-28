"""Build the Excel companion of the book «الأسرار الستة للإدارة الناجحة — منظومة جوجان G6».

    python3 tools/book_tools/g6_toolkit_xlsx.py OUT.xlsx

One workbook, one sheet per model of the book's toolkit (16 models) plus a guide sheet, the
24-point readiness card and a summary dashboard. Input cells are pale yellow; formulas are locked
to nothing (the sheet is not protected) so a company can adapt every rule. Example values come
from the book's own worked examples (fictional training data) and are labelled as such.
"""
import sys
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter as L

NAVY, RED, SOFT, INPUT, OK, WARN, BAD = "1F2A37", "C62828", "F3F4F6", "FFF8DC", "D9F2E3", "FFF1C2", "FADBD8"
F = "Arial"
thin = Side(style="thin", color="C9CED6")
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
WRAP = Alignment(wrap_text=True, vertical="top", horizontal="right", readingOrder=2)
CENTER = Alignment(wrap_text=True, vertical="center", horizontal="center", readingOrder=2)

wb = Workbook()
SHEETS = []   # (sheet name, title, book page) for the guide


def sheet(name, title, sub, page, widths):
    ws = wb.create_sheet(name)
    ws.sheet_view.rightToLeft = True
    ws.sheet_view.showGridLines = False
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[L(i)].width = w
    n = len(widths)
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=n)
    c = ws.cell(1, 1, title); c.font = Font(name=F, size=15, bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor=NAVY); c.alignment = CENTER
    ws.row_dimensions[1].height = 30
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=n)
    c = ws.cell(2, 1, sub + f"  |  المرجع في الكتاب: صفحة {page}"); c.font = Font(name=F, size=10, color="444444"); c.alignment = WRAP
    ws.row_dimensions[2].height = 34
    ws.cell(3, 1, "← العودة إلى الدليل").hyperlink = "#'الدليل'!A1"
    ws.cell(3, 1).font = Font(name=F, size=10, color=RED, underline="single")
    SHEETS.append((name, title, page))
    return ws


def header(ws, row, labels):
    for j, t in enumerate(labels, 1):
        c = ws.cell(row, j, t); c.font = Font(name=F, bold=True, color="FFFFFF", size=11); c.fill = PatternFill("solid", fgColor=RED); c.alignment = CENTER; c.border = BOX
    ws.row_dimensions[row].height = 32
    ws.freeze_panes = ws.cell(row + 1, 1)


def put(ws, row, col, v, inp=False, fmt=None, bold=False, center=False):
    c = ws.cell(row, col, v)
    c.font = Font(name=F, size=11, bold=bold); c.border = BOX; c.alignment = CENTER if center else WRAP
    if inp: c.fill = PatternFill("solid", fgColor=INPUT)
    if fmt: c.number_format = fmt
    return c


def note(ws, row, text, n=6):
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=n)
    c = ws.cell(row, 1, text); c.font = Font(name=F, size=10, italic=True, color="555555"); c.alignment = WRAP
    ws.row_dimensions[row].height = 30 + 14 * (len(text) // 120)


def dv_list(ws, items, rng):
    dv = DataValidation(type="list", formula1='"' + ",".join(items) + '"', allow_blank=True)
    ws.add_data_validation(dv); dv.add(rng)


def rag(ws, rng, green, amber, red):
    ws.conditional_formatting.add(rng, FormulaRule(formula=[green], fill=PatternFill("solid", fgColor=OK)))
    ws.conditional_formatting.add(rng, FormulaRule(formula=[amber], fill=PatternFill("solid", fgColor=WARN)))
    ws.conditional_formatting.add(rng, FormulaRule(formula=[red], fill=PatternFill("solid", fgColor=BAD)))


STATUS = ["لم يبدأ", "قيد التنفيذ", "مكتمل", "متأخر"]

# ------------------------------------------------------------------ guide
g = wb.active; g.title = "الدليل"; g.sheet_view.rightToLeft = True; g.sheet_view.showGridLines = False
for col, w in zip("ABCD", (6, 46, 60, 16)):
    g.column_dimensions[col].width = w

# ------------------------------------------------------------------ 1. CEO self-assessment
ws = sheet("1 التقييم الذاتي", "1. نموذج التقييم الذاتي للرئيس التنفيذي", "قيّم كل بعد من 1 إلى 5 بدليل موثق. الأوزان استرشادية مقترحة من جوجان وليست معيارًا دوليًا، ويمكن تعديلها بشرط أن يبقى مجموعها 100%.", 93, [26, 12, 14, 16, 46, 14, 16])
header(ws, 5, ["البعد القيادي", "الوزن", "الدرجة (1–5)", "الناتج الموزون", "الدليل التوثيقي وإجراء التحسين", "مثال الكتاب", "ناتج المثال"])
dims = [("الوضوح الاستراتيجي", .20, 2.0), ("جودة وسرعة القرار", .20, 2.0), ("المساءلة والحوكمة", .20, 1.5), ("كفاءة الفريق التنفيذي", .15, 2.5), ("انضباط التنفيذ", .15, 2.0), ("التواصل القيادي", .10, 2.0)]
for i, (d, w, ex) in enumerate(dims):
    r = 6 + i
    put(ws, r, 1, d, bold=True); put(ws, r, 2, w, inp=True, fmt="0%", center=True); put(ws, r, 3, None, inp=True, fmt="0.0", center=True)
    put(ws, r, 4, f'=IF(C{r}="","",B{r}*C{r})', fmt="0.000", center=True); put(ws, r, 5, None, inp=True)
    put(ws, r, 6, ex, fmt="0.0", center=True); put(ws, r, 7, f"=B{r}*F{r}", fmt="0.000", center=True)
dv = DataValidation(type="decimal", operator="between", formula1="1", formula2="5", showErrorMessage=True, error="أدخل رقمًا من 1 إلى 5"); ws.add_data_validation(dv); dv.add("C6:C11")
put(ws, 12, 1, "مجموع الأوزان", bold=True); put(ws, 12, 2, "=SUM(B6:B11)", fmt="0%", center=True)
put(ws, 13, 1, "النتيجة الكلية (من 100)", bold=True); put(ws, 13, 4, '=IF(COUNT(C6:C11)<6,"أكمل الدرجات الست",SUM(D6:D11)/5*100)', fmt="0.0", center=True, bold=True)
put(ws, 13, 7, "=SUM(G6:G11)/5*100", fmt="0.0", center=True, bold=True)
put(ws, 14, 1, "تنبيه الأوزان", bold=True); put(ws, 14, 2, '=IF(ROUND(B12,4)=1,"✓ 100%","⚠ مجموع الأوزان لا يساوي 100%")')
ws.merge_cells("B14:E14")
note(ws, 16, "المعادلة كما في الكتاب: (مجموع النواتج الموزونة ÷ 5) × 100. مثال الكتاب (شركة افتراضية) يعطي 39.5 من 100. الكتاب لا يحدد شرائح تصنيف للنتيجة؛ استخدمها للمقارنة بين الأرباع، وانظر مقياس النضج في كل محور.", 7)
CEO_SCORE = "'1 التقييم الذاتي'!D13"

# ------------------------------------------------------------------ 2. gaps
ws = sheet("2 الفجوات", "2. نموذج تشخيص الفجوات الإدارية", "سجّل العرض الظاهر، ثم فرضية السبب، ثم الدليل المطلوب للتحقق قبل أي حكم، والمحور المعالج في G6.", 95, [18, 30, 30, 30, 16, 18, 14, 14])
header(ws, 5, ["المجال", "العرض الظاهر", "فرضية السبب المحتملة", "دليل التحقق المطلوب", "المحور المعالج", "المالك", "الموعد", "الحالة"])
areas = ["القيادة", "التخطيط", "الالتزام", "القرار", "التفويض", "التواصل"] + [""] * 6
ex = {0: ("تضارب توجيهات الإدارة", "تداخل صلاحيات الشركاء والرئيس التنفيذي", "محاضر اللجنة التنفيذية وسجل القرارات المعلقة", "G6-01")}
for i, a in enumerate(areas):
    r = 6 + i
    put(ws, r, 1, a, inp=not a, bold=bool(a))
    e = ex.get(i)
    for j in range(2, 9):
        put(ws, r, j, (e[j - 2] if e and j <= 5 else None), inp=True, fmt="dd/mm/yyyy" if j == 7 else None, center=j >= 5)
dv_list(ws, ["G6-01", "G6-02", "G6-03", "G6-04", "G6-05", "G6-06"], "E6:E17"); dv_list(ws, STATUS, "H6:H17")
note(ws, 19, "السطر الأول مثال من مصفوفة التشخيص السريع في الكتاب (صفحة 13). احذفه أو عدّله ببيانات شركتك.", 8)

# ------------------------------------------------------------------ 3. one-page strategy + priority matrix
ws = sheet("3 الخطة المختصرة", "3. نموذج الخطة الاستراتيجية المختصرة (صفحة واحدة)", "من 3 إلى 5 أولويات فقط. قاعدة الكتاب: لا تُعتمد أي مبادرة ما لم يُرفق بها تقدير الميزانية واسم المالك وتاريخ التسليم.", 97, [26, 24, 14, 14, 28, 18, 16, 14, 18])
header(ws, 5, ["الأولوية الاستراتيجية", "الهدف الكمي", "خط الأساس", "المستهدف", "المبادرة التنفيذية", "المالك (R)", "الميزانية (ر.س)", "الموعد", "جاهزة للاعتماد؟"])
for i in range(5):
    r = 6 + i
    put(ws, r, 1, f"{i + 1}. ", inp=True)
    for j in range(2, 9):
        put(ws, r, j, None, inp=True, fmt="#,##0" if j == 7 else ("dd/mm/yyyy" if j == 8 else None), center=j in (3, 4, 7, 8))
    put(ws, r, 9, f'=IF(E{r}="","",IF(AND(F{r}<>"",G{r}<>"",H{r}<>""),"✓ مكتملة","✗ ينقصها مالك/ميزانية/موعد"))', center=True)
put(ws, 11, 6, "إجمالي الميزانية", bold=True); put(ws, 11, 7, "=SUM(G6:G10)", fmt="#,##0", bold=True, center=True)
ws.conditional_formatting.add("I6:I10", FormulaRule(formula=['LEFT(I6,1)="✗"'], fill=PatternFill("solid", fgColor=BAD)))
ws.conditional_formatting.add("I6:I10", FormulaRule(formula=['LEFT(I6,1)="✓"'], fill=PatternFill("solid", fgColor=OK)))
ws.merge_cells("A13:I13"); c = ws.cell(13, 1, "مصفوفة الأولويات: الأثر مقابل الجهد والموارد (أداة 2-2)"); c.font = Font(name=F, bold=True, size=13, color=NAVY)
header(ws, 14, ["المبادرة المقترحة", "الأثر الاستراتيجي (1–5)", "التكلفة والتعقيد (1–5)", "التصنيف التنفيذي"])
ws.freeze_panes = "A6"
mx = [("إعادة تسعير العقود منخفضة الهامش", 5, 2), ("أتمتة خطوط الإنتاج الرئيسية", 5, 4), ("تطوير موقع تعريفي شكلي إضافي", 2, 3)] + [("", None, None)] * 5
for i, (a, imp, cost) in enumerate(mx):
    r = 15 + i
    put(ws, r, 1, a or None, inp=True); put(ws, r, 2, imp, inp=True, center=True); put(ws, r, 3, cost, inp=True, center=True)
    put(ws, r, 4, f'=IF(OR(B{r}="",C{r}=""),"",IF(B{r}<=2,"تأجيل / قائمة التوقف (Stop-Doing)",IF(AND(B{r}>=4,C{r}<=2),"أولوية قصوى — تنفيذ فوري (Quick Win)",IF(B{r}>=4,"مشروع استراتيجي رئيسي (Major Project)","تقييم إضافي قبل القرار"))))')
dv = DataValidation(type="whole", operator="between", formula1="1", formula2="5"); ws.add_data_validation(dv); dv.add("B15:C22")
note(ws, 24, "التصنيف قاعدة استرشادية مستنتجة من الأمثلة الثلاثة في الكتاب (صفحة 33): أثر مرتفع وتكلفة منخفضة = تنفيذ فوري؛ أثر مرتفع وتكلفة مرتفعة = مشروع رئيسي؛ أثر منخفض = تأجيل. عدّل العتبات في المعادلة بما يناسب شركتك.", 9)

# ------------------------------------------------------------------ 4. BSC
ws = sheet("4 بطاقة الأداء BSC", "4. بطاقة الأداء التنفيذي (BSC) بالمعادلات والمصادر", "أربعة منظورات (Kaplan & Norton). نسبة التقدم = (الفعلي − خط الأساس) ÷ (المستهدف − خط الأساس)، وتعمل للمؤشرات التي يُستهدف رفعها أو خفضها.", 99, [16, 24, 34, 24, 12, 12, 12, 12, 14])
put(ws, 4, 1, "عتبة الأخضر", bold=True); put(ws, 4, 2, 1.0, inp=True, fmt="0%", center=True); put(ws, 4, 3, "عتبة الأصفر (افتراض قابل للتعديل)", bold=True); put(ws, 4, 4, 0.7, inp=True, fmt="0%", center=True)
header(ws, 6, ["المنظور", "المؤشر", "المعادلة الحسابية", "المصدر ودورية التحديث", "خط الأساس", "المستهدف", "الفعلي", "نسبة التقدم", "الحالة"])
bsc = [("مالي", "هامش EBIT %", "(الربح التشغيلي ÷ المبيعات) × 100", "نظام ERP المالي — شهريًا قبل اليوم 5", 0.055, 0.12),
       ("العملاء", "التسليم بالموعد", "(الطلبات المسلمة بالموعد ÷ إجمالي الطلبات) × 100", "سجل الشحن والفواتير — أسبوعيًا", 0.68, 0.95),
       ("العمليات الداخلية", "نسبة الهدر", "(تكلفة الفاقد ÷ تكلفة الإنتاج) × 100", "تقرير مراقبة الجودة — شهريًا", 0.062, 0.025),
       ("التعلم والنمو", "جاهزية الصف الثاني", "(المناصب ببديل مؤهل ÷ المناصب الحرجة) × 100", "الموارد البشرية — ربع سنوي", 0.25, 0.85)] + [("", "", "", "", None, None)] * 8
for i, (p, k, f_, src, b, t) in enumerate(bsc):
    r = 7 + i
    put(ws, r, 1, p or None, inp=not p, bold=bool(p)); put(ws, r, 2, k or None, inp=True); put(ws, r, 3, f_ or None, inp=True); put(ws, r, 4, src or None, inp=True)
    for j, v in ((5, b), (6, t), (7, None)):
        put(ws, r, j, v, inp=True, fmt="0.0%", center=True)
    put(ws, r, 8, f'=IF(OR(E{r}="",F{r}="",G{r}="",F{r}=E{r}),"",(G{r}-E{r})/(F{r}-E{r}))', fmt="0%", center=True)
    put(ws, r, 9, f'=IF(H{r}="",IF(AND(B{r}<>"",G{r}=""),"غير مستوفى",""),IF(H{r}>=$B$4,"أخضر",IF(H{r}>=$D$4,"أصفر","أحمر")))', center=True)
dv_list(ws, ["مالي", "العملاء", "العمليات الداخلية", "التعلم والنمو"], "A7:A18")
rag(ws, "I7:I18", 'I7="أخضر"', 'I7="أصفر"', 'OR(I7="أحمر",I7="غير مستوفى")')
note(ws, 20, "خطوط الأساس والمستهدفات في الأسطر الأربعة الأولى من المثال المحلول في الكتاب (شركة افتراضية). أدخل القيم كنسب مئوية. يوصي الكتاب بـ 12 إلى 16 مؤشرًا على مستوى الشركة، لكل مؤشر مالك واحد.", 9)

# ------------------------------------------------------------------ 5. engagement + confidential survey
ws = sheet("5 التزام العاملين", "5. نموذج خطة تحسين التزام العاملين واستبيان الالتزام السري", "الاستبيان أداة تشخيص إداري استرشادية غير مقنّنة نفسيًا، طوعي وسري، ولا يُستخدم أداة عقاب. لا تُعرض نتيجة أي مجموعة تقل عن 5 مشاركين.", 101, [24, 30, 18, 14, 14, 12, 12, 12, 12])
header(ws, 5, ["السبب المشخّص", "التدخل المقترح", "المسؤول", "الموعد", "الحالة"])
for i, (a, b, c_) in enumerate([("ضعف المتابعة", "اجتماعات 1:1 شهرية موثقة", "مديرو الإدارات"), ("غياب الأمان النفسي", "ميثاق صراحة وجلسات استماع", "CEO / HR")] + [("", "", "")] * 4):
    r = 6 + i
    put(ws, r, 1, a or None, inp=True); put(ws, r, 2, b or None, inp=True); put(ws, r, 3, c_ or None, inp=True); put(ws, r, 4, None, inp=True, fmt="dd/mm/yyyy"); put(ws, r, 5, None, inp=True)
dv_list(ws, STATUS, "E6:E11")
ws.merge_cells("A13:I13"); c = ws.cell(13, 1, "تجميع الاستبيان السري (1 = لا أوافق بشدة … 5 = أوافق بشدة) — أدخل ردود مجموعة واحدة في كل عمود"); c.font = Font(name=F, bold=True, size=12, color=NAVY)
header(ws, 14, ["العبارة التقييمية", "المجموعة / الإدارة →", "", "", "", "", "", "", ""])
for j in range(2, 10):
    put(ws, 15, j, f"المجموعة {j - 1}", inp=True, center=True, bold=True)
put(ws, 15, 1, "اسم المجموعة", bold=True)
q = ["وضوح الدور: أعرف بوضوح ما هو متوقع مني وكيف يُقاس أدائي شهريًا.", "الأمان النفسي: أستطيع طرح المشكلات والأخطاء مبكرًا أمام مديري دون خوف.", "الثقة والعدالة: تفي الإدارة العليا بوعودها وتطبق معايير التقدير والمحاسبة بعدالة."]
note(ws, 16, "أدخل ردود كل عبارة في جدولها أسفل الورقة (من الصف 30): صف لكل مشارك دون اسم، وعمود لكل مجموعة. تظهر المتوسطات هنا تلقائيًا، ولا تظهر نتيجة أي مجموعة لديها أقل من 5 ردود.", 9)
put(ws, 18, 1, "النتيجة (متوسط من 5)", bold=True)
for qi, text in enumerate(q):
    r = 19 + qi
    put(ws, r, 1, text)
    start = 30 + qi * 40
    for j in range(2, 10):
        col = L(j)
        put(ws, r, j, f'=IF(COUNT({col}{start}:{col}{start + 39})=0,"",IF(COUNT({col}{start}:{col}{start + 39})<5,"أقل من 5 — تُدمج",AVERAGE({col}{start}:{col}{start + 39})))', fmt="0.0", center=True)
put(ws, 22, 1, "عدد المشاركين (العبارة الأولى)", bold=True)
for j in range(2, 10):
    put(ws, 22, j, f"=COUNT({L(j)}30:{L(j)}69)", center=True)
for qi, text in enumerate(q):
    start = 30 + qi * 40
    ws.merge_cells(start_row=start - 1, start_column=1, end_row=start - 1, end_column=9)
    c = ws.cell(start - 1, 1, f"ردود العبارة {qi + 1}: {text.split(':')[0]} (صف لكل مشارك، دون أي اسم)"); c.font = Font(name=F, bold=True, color=RED)
    for rr in range(start, start + 40):
        for j in range(2, 10):
            ws.cell(rr, j).fill = PatternFill("solid", fgColor=INPUT); ws.cell(rr, j).border = BOX
    dv = DataValidation(type="whole", operator="between", formula1="1", formula2="5"); ws.add_data_validation(dv); dv.add(f"B{start}:I{start + 39}")
ws.freeze_panes = "A6"

# ------------------------------------------------------------------ 6. hard decisions + closure saving
ws = sheet("6 القرارات الصعبة", "6. مصفوفة اتخاذ القرارات الصعبة وحاسبة صافي الوفر", "ثلاثة بدائل على الأقل (إصلاح مشروط / هيكلة / إغلاق أو تخارج منظم)، كل منها بأثره المالي ومخاطره القانونية. أي قرار يمس الموظفين يمر أولًا بمراجعة المستشار القانوني وفق نظام العمل الساري.", 103, [34, 18, 26, 16, 16, 30])
header(ws, 5, ["البديل التنفيذي", "الأثر المالي سنة 1 (ر.س)", "المخاطر التشغيلية والقانونية", "توافق مع الموارد", "مراجعة قانونية؟", "القرار والمبرر"])
for i, a in enumerate(["البديل أ: إصلاح داخلي مشروط بـ 60–90 يومًا", "البديل ب: إعادة هيكلة / دمج / إسناد خارجي", "البديل ج: إغلاق أو تخارج منظم"]):
    r = 6 + i
    put(ws, r, 1, a, bold=True); put(ws, r, 2, None, inp=True, fmt="#,##0;(#,##0)", center=True); put(ws, r, 3, None, inp=True); put(ws, r, 4, None, inp=True, center=True); put(ws, r, 5, None, inp=True, center=True); put(ws, r, 6, None, inp=True)
dv_list(ws, ["منخفضة", "متوسطة", "مرتفعة"], "C6:C8"); dv_list(ws, ["نعم", "لا", "تحتاج اعتماد المجلس"], "D6:D8"); dv_list(ws, ["تمت", "لم تتم"], "E6:E8")
put(ws, 9, 1, "أفضل أثر مالي بين البدائل", bold=True); put(ws, 9, 2, '=IF(COUNT(B6:B8)=0,"",INDEX(A6:A8,MATCH(MAX(B6:B8),B6:B8,0)))'); ws.merge_cells("B9:F9")
put(ws, 10, 1, "تنبيه الامتثال", bold=True); put(ws, 10, 2, '=IF(COUNTIF(E6:E8,"لم تتم")>0,"⚠ لا يُنفذ أي بديل قبل استيفاء المراجعة القانونية","")'); ws.merge_cells("B10:F10")
ws.merge_cells("A12:F12"); c = ws.cell(12, 1, "حاسبة صافي الوفر السنوي من إيقاف وحدة/خط خاسر (مثال الكتاب: شركة المدار الافتراضية)"); c.font = Font(name=F, bold=True, size=12, color=NAVY)
rows = [("الخسارة التشغيلية الشهرية للوحدة (ر.س)", 180000), ("عدد الأشهر", 12), ("إجمالي الخسارة السنوية المتجنبة", "=B13*B14"),
        ("يُخصم: تكاليف الإغلاق والتسويات العمالية", 320000), ("يُخصم: نقل المعدات وإعادة التأهيل", 240000), ("يُخصم: التزامات تعاقدية متبقية ومخزون راكد", 200000),
        ("إجمالي تكاليف الإغلاق", "=SUM(B16:B18)"), ("صافي الوفر في السنة الأولى", "=B15-B19")]
for i, (a, v) in enumerate(rows):
    r = 13 + i
    put(ws, r, 1, a, bold=isinstance(v, str)); put(ws, r, 2, v, inp=not isinstance(v, str), fmt="#,##0;(#,##0)", center=True, bold=isinstance(v, str))
put(ws, 21, 1, "اختبار التكلفة الغارقة", bold=True)
put(ws, 21, 2, "لو لم نكن نملك هذه الوحدة اليوم، هل كنا سنشتريها أو نؤسسها بهذه الأرقام؟"); ws.merge_cells("B21:F21")
put(ws, 22, 1, "الإجابة", bold=True); put(ws, 22, 2, None, inp=True); dv_list(ws, ["نعم", "لا"], "B22")
note(ws, 24, "القيم في الحاسبة من المثال المحلول في الكتاب (صفحة 89): 2,160,000 − 760,000 = 1,400,000 ر.س. وهي بيانات تدريبية افتراضية؛ استبدلها بأرقام شركتك.", 6)

# ------------------------------------------------------------------ 7. DOA
ws = sheet("7 تفويض الصلاحيات DOA", "7. مصفوفة تفويض الصلاحيات (DOA) وفاحص جهة الاعتماد", "نموذج استرشادي: يجب مواءمة السقوف مع النظام الأساسي للشركة والمسائل المحجوزة لمجلس الإدارة ونظام الشركات الساري، ولا تسقط المساءلة بالتفويض.", 105, [34, 20, 20, 20, 20])
header(ws, 5, ["البند / القرار", "مدير الإدارة", "المدير المالي / القطاع", "الرئيس التنفيذي", "مجلس الإدارة"])
put(ws, 6, 1, "مصروف تشغيلي مدرج بالموازنة — السقف الأعلى (ر.س)", bold=True)
for j, v in zip(range(2, 5), (50000, 150000, 500000)):
    put(ws, 6, j, v, inp=True, fmt="#,##0", center=True)
put(ws, 6, 5, '="أكثر من "&TEXT(D6,"#,##0")', center=True)
put(ws, 7, 1, "مصروف غير مدرج بالموازنة — السقف الأعلى (ر.س)", bold=True)
put(ws, 7, 2, "غير مخول", center=True); put(ws, 7, 3, "توصية", center=True); put(ws, 7, 4, 100000, inp=True, fmt="#,##0", center=True); put(ws, 7, 5, '="أكثر من "&TEXT(D7,"#,##0")', center=True)
for i, (a, v) in enumerate([("التعاقد مع الموردين السنويين", ("ترشيح فني", "تفاوض ومراجعة", "اعتماد حتى سقف محدد", "العقود الاستراتيجية")),
                            ("التعيينات والرواتب", ("فريق القسم ضمن الهيكل", "مراجعة HR/المالية", "مديرو الإدارات", "الرئيس التنفيذي والنواب")),
                            ("", ("", "", "", "")), ("", ("", "", "", ""))]):
    r = 8 + i
    put(ws, r, 1, a or None, inp=not a, bold=bool(a))
    for j, x in enumerate(v, 2):
        put(ws, r, j, x or None, inp=True, center=True)
ws.merge_cells("A13:E13"); c = ws.cell(13, 1, "فاحص جهة الاعتماد: أدخل المبلغ وحدد هل هو مدرج بالموازنة"); c.font = Font(name=F, bold=True, size=12, color=NAVY)
header(ws, 14, ["وصف المصروف", "المبلغ (ر.س)", "مدرج بالموازنة؟", "جهة الاعتماد المطلوبة", ""])
ws.freeze_panes = "A6"
for i in range(10):
    r = 15 + i
    put(ws, r, 1, None, inp=True); put(ws, r, 2, None, inp=True, fmt="#,##0", center=True); put(ws, r, 3, None, inp=True, center=True)
    put(ws, r, 4, f'=IF(OR(B{r}="",C{r}=""),"",IF(C{r}="نعم",IF(B{r}<=$B$6,"مدير الإدارة",IF(B{r}<=$C$6,"المدير المالي / القطاع",IF(B{r}<=$D$6,"الرئيس التنفيذي","مجلس الإدارة"))),IF(B{r}<=$D$7,"الرئيس التنفيذي (بتوصية المدير المالي)","مجلس الإدارة")))', center=True)
dv_list(ws, ["نعم", "لا"], "C15:C24")
note(ws, 26, "السقوف الافتراضية من الأداة (1-5) في الكتاب (صفحة 64) وهي أمثلة فقط. قاعدة تصعيد من الكتاب: أي مصروف يتجاوز الموازنة المعتمدة بأكثر من 10%، أو يتضمن التزامًا تعاقديًا يتجاوز سنة، أو يقع خارج حدود DOA يُصعّد فورًا للمستوى الأعلى.", 5)

# ------------------------------------------------------------------ 8. RACI
ws = sheet("8 مصفوفة RACI", "8. مصفوفة RACI لتوزيع المسؤوليات", "R منفذ، A مساءل (جهة واحدة فقط لكل نشاط)، C مستشار، I مطلع. يفحص العمود الأخير أن لكل نشاط مساءلًا واحدًا ومنفذًا واحدًا على الأقل.", 107, [36, 15, 15, 15, 15, 15, 15, 26])
roles = ["مجلس الإدارة", "الرئيس التنفيذي", "المدير المالي", "مدير التشغيل", "الموارد البشرية", "مدير القطاع"]
header(ws, 5, ["النشاط / القرار"] + roles + ["فحص المصفوفة"])
for j in range(2, 8):
    ws.cell(5, j).fill = PatternFill("solid", fgColor=RED)
acts = [("إعداد واعتماد الموازنة السنوية", ["A", "R", "R", "C", "", ""]), ("إدارة السيولة والتقارير الشهرية", ["I", "A", "R", "C", "", ""]), ("تنفيذ خطط الإنتاج والتسليم", ["I", "A", "I", "R", "", ""])] + [("", [""] * 6)] * 9
for i, (a, codes) in enumerate(acts):
    r = 6 + i
    put(ws, r, 1, a or None, inp=True)
    for j, cd in enumerate(codes, 2):
        put(ws, r, j, cd or None, inp=True, center=True)
    put(ws, r, 8, f'=IF(A{r}="","",IF(COUNTIF(B{r}:G{r},"A")<>1,"⚠ يجب مساءل واحد (A)",IF(COUNTIF(B{r}:G{r},"R")<1,"⚠ لا يوجد منفذ (R)","✓ سليمة")))', center=True)
dv_list(ws, ["R", "A", "C", "I"], "B6:G17")
ws.conditional_formatting.add("H6:H17", FormulaRule(formula=['LEFT(H6,1)="⚠"'], fill=PatternFill("solid", fgColor=BAD)))
ws.conditional_formatting.add("H6:H17", FormulaRule(formula=['LEFT(H6,1)="✓"'], fill=PatternFill("solid", fgColor=OK)))
note(ws, 19, "يمكنك تغيير أسماء الأدوار في صف العناوين. الأسطر الثلاثة الأولى من الأداة (2-5) في الكتاب (صفحة 64).", 8)

# ------------------------------------------------------------------ 9. monthly management report (exceptions)
ws = sheet("9 التقرير الشهري", "9. نموذج تقرير الإدارة العليا الشهري (الإدارة بالاستثناء)", "يُبرز التقرير ما يتجاوز عتبة الانحراف فقط. عتبة الكتاب الافتراضية ±5% عن الموازنة، ويمكن تعديلها.", 109, [30, 16, 16, 14, 14, 34, 16])
put(ws, 4, 1, "عتبة الاستثناء", bold=True); put(ws, 4, 2, 0.05, inp=True, fmt="0%", center=True)
header(ws, 6, ["البند / المؤشر", "الموازنة / المستهدف", "الفعلي", "الانحراف %", "استثناء؟", "الإجراء المطلوب والمسؤول والموعد", "حالة المبادرة"])
for i, a in enumerate(["الإيرادات", "الربح التشغيلي", "التدفق النقدي التشغيلي", "تكلفة المواد الخام للطن", "ذمم العملاء المتأخرة > 90 يومًا"] + [""] * 7):
    r = 7 + i
    put(ws, r, 1, a or None, inp=not a, bold=bool(a)); put(ws, r, 2, None, inp=True, fmt="#,##0.00", center=True); put(ws, r, 3, None, inp=True, fmt="#,##0.00", center=True)
    put(ws, r, 4, f'=IF(OR(B{r}="",C{r}="",B{r}=0),"",(C{r}-B{r})/ABS(B{r}))', fmt="+0.0%;-0.0%;0.0%", center=True)
    put(ws, r, 5, f'=IF(D{r}="","",IF(ABS(D{r})>$B$4,"نعم — يُصعّد","ضمن النطاق"))', center=True)
    put(ws, r, 6, None, inp=True); put(ws, r, 7, None, inp=True, center=True)
dv_list(ws, ["أخضر", "أصفر", "أحمر"], "G7:G18")
ws.conditional_formatting.add("E7:E18", FormulaRule(formula=['LEFT(E7,3)="نعم"'], fill=PatternFill("solid", fgColor=BAD)))
rag(ws, "G7:G18", 'G7="أخضر"', 'G7="أصفر"', 'G7="أحمر"')
put(ws, 20, 1, "عدد الاستثناءات هذا الشهر", bold=True); put(ws, 20, 2, '=COUNTIF(E7:E18,"نعم*")', center=True, bold=True)
note(ws, 22, "الكتاب يوصي بتقرير من صفحة إلى ثلاث صفحات: ملخص الأداء المالي مقابل الموازنة، أهم 3 مخاطر أو استثناءات، وحالة المبادرات الاستراتيجية (أخضر/أصفر/أحمر)، ويصدر قبل اليوم الخامس من الشهر.", 7)

# ------------------------------------------------------------------ 10. meeting minutes / decisions follow-up
ws = sheet("10 محضر الاجتماع", "10. نموذج محضر الاجتماع التنفيذي وجدول متابعة القرارات", "كل قرار له مالك فردي واحد وتاريخ استحقاق. يحسب الجدول أيام التأخير تلقائيًا ويبدأ به كل اجتماع.", 111, [14, 40, 22, 20, 14, 16, 14])
put(ws, 4, 1, "تاريخ الاجتماع", bold=True); put(ws, 4, 2, None, inp=True, fmt="dd/mm/yyyy")
header(ws, 6, ["رقم القرار", "نص القرار التنفيذي", "المستند المرجعي", "المالك (فرد واحد)", "تاريخ الاستحقاق", "الحالة", "أيام التأخير"])
for i in range(25):
    r = 7 + i
    put(ws, r, 1, f"EX-{i + 1:02d}", inp=True, center=True)
    for j in (2, 3, 4):
        put(ws, r, j, None, inp=True)
    put(ws, r, 5, None, inp=True, fmt="dd/mm/yyyy", center=True); put(ws, r, 6, None, inp=True, center=True)
    put(ws, r, 7, f'=IF(OR(E{r}="",F{r}="مكتمل"),"",MAX(0,TODAY()-E{r}))', center=True)
dv_list(ws, STATUS, "F7:F31")
ws.conditional_formatting.add("G7:G31", CellIsRule(operator="greaterThan", formula=["0"], fill=PatternFill("solid", fgColor=BAD)))
put(ws, 33, 1, "قرارات مفتوحة", bold=True); put(ws, 33, 2, '=COUNTA(B7:B31)-COUNTIF(F7:F31,"مكتمل")', center=True)
put(ws, 34, 1, "قرارات متأخرة", bold=True); put(ws, 34, 2, '=COUNTIF(G7:G31,">0")', center=True)
put(ws, 35, 1, "نسبة الإغلاق", bold=True); put(ws, 35, 2, '=IF(COUNTA(B7:B31)=0,"",COUNTIF(F7:F31,"مكتمل")/COUNTA(B7:B31))', fmt="0%", center=True)
note(ws, 37, "مؤشر الكتاب: نسبة إغلاق قرارات الاجتماعات في موعدها (مستهدف استرشادي ≥ 85–90%). القرار المعلق أكثر من 72 ساعة يُحسم في مراجعة القرارات الأسبوعية.", 7)

# ------------------------------------------------------------------ 11. board decisions register
ws = sheet("11 سجل قرارات المجلس", "11. سجل قرارات مجلس الإدارة / التنفيذية", "سجل رسمي بالقرار وصلاحيته النظامية وحالة تنفيذه ودليل إغلاقه.", 113, [16, 14, 26, 40, 16, 34])
header(ws, 5, ["رقم القرار", "التاريخ", "الصلاحية (النظام الأساسي/الجمعية/المجلس)", "ملخص القرار", "الحالة", "دليل الإغلاق الرسمي"])
for i in range(25):
    r = 6 + i
    put(ws, r, 1, f"BRD-{i + 1:02d}", inp=True, center=True); put(ws, r, 2, None, inp=True, fmt="dd/mm/yyyy", center=True)
    for j in (3, 4, 6):
        put(ws, r, j, None, inp=True)
    put(ws, r, 5, None, inp=True, center=True)
dv_list(ws, ["قيد التنفيذ", "منجز", "معلق", "ملغى"], "E6:E30")
put(ws, 32, 1, "قيد التنفيذ", bold=True); put(ws, 32, 2, '=COUNTIF(E6:E30,"قيد التنفيذ")', center=True)
put(ws, 33, 1, "منجز", bold=True); put(ws, 33, 2, '=COUNTIF(E6:E30,"منجز")', center=True)

# ------------------------------------------------------------------ 12. communication plan
ws = sheet("12 خطة التواصل", "12. نموذج خطة التواصل المؤسسي", "الرسالة ← الجمهور ← القناة ← المسؤول ← التوقيت ← تأكيد الفهم. يُقاس التواصل بنسبة الاستيعاب لا بعدد الرسائل.", 115, [20, 36, 22, 18, 16, 22, 14, 14])
put(ws, 4, 1, "مستهدف الاستيعاب", bold=True); put(ws, 4, 2, 0.85, inp=True, fmt="0%", center=True)
header(ws, 6, ["الجمهور", "الرسالة المعتمدة (3 نقاط)", "القناة", "المسؤول", "التوقيت / الدورية", "آلية تأكيد الفهم", "الاستيعاب المحقق", "الحالة"])
aud = [("مجلس الإدارة", "تقرير المجلس + عرض ربع سنوي", "الرئيس التنفيذي", "ربع سنوي", "محضر واعتماد رسمي"), ("المديرون التنفيذيون", "اجتماع اللجنة التنفيذية", "الرئيس التنفيذي", "أسبوعي/شهري", "سجل متابعة القرارات"),
       ("عموم الموظفين", "لقاء مفتوح + نشرة داخلية", "التواصل / CEO", "شهري", "استبيان وضوح سريع")] + [("", "", "", "", "")] * 5
for i, (a, ch, o, t, conf) in enumerate(aud):
    r = 7 + i
    put(ws, r, 1, a or None, inp=not a, bold=bool(a)); put(ws, r, 2, None, inp=True); put(ws, r, 3, ch or None, inp=True); put(ws, r, 4, o or None, inp=True); put(ws, r, 5, t or None, inp=True); put(ws, r, 6, conf or None, inp=True)
    put(ws, r, 7, None, inp=True, fmt="0%", center=True)
    put(ws, r, 8, f'=IF(G{r}="","",IF(G{r}>=$B$4,"تحقق","دون المستهدف"))', center=True)
ws.conditional_formatting.add("H7:H14", FormulaRule(formula=['H7="دون المستهدف"'], fill=PatternFill("solid", fgColor=BAD)))
ws.conditional_formatting.add("H7:H14", FormulaRule(formula=['H7="تحقق"'], fill=PatternFill("solid", fgColor=OK)))
note(ws, 16, "قاعدة الكتاب: لا تُعلن قرارًا لعموم الموظفين قبل مواءمة نوابك ومديري الإدارات. مستهدف الاستيعاب الاسترشادي في الكتاب لا يقل عن 85%.", 8)

# ------------------------------------------------------------------ 13. crisis management
ws = sheet("13 إدارة الأزمات", "13. نموذج إدارة الأزمات وخطة الاتصال أثناء الأزمة", "أدخل وقت رصد الأزمة، فتُحسب المواعيد القصوى لكل مرحلة. المهل من الكتاب ويمكن تعديلها.", 117, [26, 46, 22, 14, 20, 20, 14])
put(ws, 4, 1, "وقت رصد الأزمة", bold=True); put(ws, 4, 2, None, inp=True, fmt="dd/mm/yyyy hh:mm")
put(ws, 4, 3, "معيار التفعيل", bold=True); put(ws, 4, 4, None, inp=True); ws.merge_cells("D4:G4")
header(ws, 6, ["المرحلة", "الإجراء الإلزامي", "المتحدث / المالك", "المهلة (ساعات)", "الموعد الأقصى", "وقت الإنجاز الفعلي", "الحالة"])
ph = [("الاحتواء (0–2 ساعة)", "تشكيل خلية الأزمة (CEO، القانوني، التواصل)، والتحقق من الحقائق المؤكدة ومنع التصريحات الفردية.", "خلية الأزمة", 2),
      ("البيان الأول (2–12 ساعة)", "بيان داخلي للموظفين أولًا ثم للجهات المعنية/العملاء بالحقائق المؤكدة والإجراء المتخذ، مع موعد التحديث القادم.", "CEO / التواصل", 12),
      ("المعالجة (حتى 14 يومًا)", "تنفيذ البديل المعتمد (مثل تفعيل المورد الاحتياطي) وتحديث سجل المخاطر.", "مالك العملية", 14 * 24),
      ("ما بعد الأزمة (بعد 30 يومًا)", "تقرير مراجعة الأزمة والدروس المستفادة وتحديث قنوات الاستماع.", "مكتب الحوكمة", 30 * 24)]
for i, (a, b, o, h) in enumerate(ph):
    r = 7 + i
    put(ws, r, 1, a, bold=True); put(ws, r, 2, b); put(ws, r, 3, o, inp=True); put(ws, r, 4, h, inp=True, center=True)
    put(ws, r, 5, f'=IF($B$4="","",$B$4+D{r}/24)', fmt="dd/mm/yyyy hh:mm", center=True); put(ws, r, 6, None, inp=True, fmt="dd/mm/yyyy hh:mm", center=True)
    put(ws, r, 7, f'=IF(OR(E{r}="",F{r}=""),"",IF(F{r}<=E{r},"في الموعد","متأخر"))', center=True)
ws.conditional_formatting.add("G7:G10", FormulaRule(formula=['G7="متأخر"'], fill=PatternFill("solid", fgColor=BAD)))
note(ws, 12, "قاعدة الساعة الذهبية في الكتاب: اعترف بالواقع بصدق دون تهويل أو إنكار، وحدد ما تعرفه وما لا تعرفه بعد، واذكر الإجراء الجاري وموعد التحديث القادم.", 7)

# ------------------------------------------------------------------ 14. KPIs
ws = sheet("14 مؤشرات الأداء KPIs", "14. جدول مؤشرات الأداء الرئيسية (KPIs)", "لكل مؤشر معادلة ومصدر ومالك واحد. القيمة المفقودة تُسجل «غير مستوفى» كما في مثال الكتاب. حدد هل الأعلى أفضل أم الأقل أفضل.", 119, [28, 30, 22, 18, 12, 14, 12, 12, 12, 16])
header(ws, 5, ["المؤشر", "المعادلة", "المصدر", "المالك", "الدورية", "الاتجاه", "خط الأساس", "المستهدف", "الفعلي", "الحالة"])
kp = [("زمن حسم القرارات الحرجة (أيام)", "متوسط الأيام من رفع الطلب حتى الاعتماد", "سجل القرارات التنفيذية", "أمين سر اللجنة", "شهري", "الأقل أفضل", 28, 5),
      ("نسبة إغلاق قرارات الاجتماعات", "(القرارات المنفذة في موعدها ÷ الإجمالي) × 100", "محاضر اللجنة التنفيذية", "الرئيس التنفيذي", "شهري", "الأعلى أفضل", None, 0.85),
      ("جاهزية التعاقب القيادي", "نسبة المناصب الحرجة التي لها بديل مؤهل", "سجل الموارد البشرية", "مدير الموارد البشرية", "ربعي", "الأعلى أفضل", None, 0.75)] + [("", "", "", "", "", "", None, None)] * 13
for i, (a, f_, s_, o, fr, d, b, t) in enumerate(kp):
    r = 6 + i
    for j, v in enumerate((a, f_, s_, o, fr, d), 1):
        put(ws, r, j, v or None, inp=True, center=j >= 5)
    for j, v in ((7, b), (8, t), (9, None)):
        put(ws, r, j, v, inp=True, center=True, fmt="General")
    put(ws, r, 10, f'=IF(A{r}="","",IF(I{r}="","غير مستوفى",IF(F{r}="الأقل أفضل",IF(I{r}<=H{r},"محقق","غير محقق"),IF(I{r}>=H{r},"محقق","غير محقق"))))', center=True)
dv_list(ws, ["الأعلى أفضل", "الأقل أفضل"], "F6:F21"); dv_list(ws, ["أسبوعي", "شهري", "ربعي", "نصف سنوي", "سنوي"], "E6:E21")
rag(ws, "J6:J21", 'J6="محقق"', 'J6="غير مستوفى"', 'J6="غير محقق"')
note(ws, 23, "المستهدفات في الأسطر الثلاثة الأولى من لوحة المحور الأول في الكتاب (قيم استرشادية افتراضية للمعايرة). أدخل النسب كنسب مئوية (85% مثلًا).", 10)

# ------------------------------------------------------------------ 15. 90-day plan
ws = sheet("15 خطة 90 يومًا", "15. نموذج خطة التحول المؤسسي 90 يومًا", "أدخل تاريخ البدء فتُحسب نوافذ المراحل. لا انتقال لمرحلة قبل اجتياز بوابتها.", 121, [24, 14, 14, 40, 22, 28, 16])
put(ws, 4, 1, "تاريخ بدء التحول", bold=True); put(ws, 4, 2, None, inp=True, fmt="dd/mm/yyyy")
header(ws, 6, ["المرحلة", "من", "إلى", "الأولويات والمخرجات", "المسؤول", "بوابة الانتقال الإلزامية", "الحالة"])
st = [("الأيام 1–30: التشخيص والحسم", 0, 29, "ميثاق الصلاحيات ومصفوفة DOA وإيقاف النزيف التشغيلي", "توقيع المجلس + تعميم الصلاحيات"),
      ("الأيام 31–60: الهيكلة والمواءمة", 30, 59, "إطلاق BSC والنبض الأسبوعي واجتماعات 1:1", "اعتماد 12 مؤشرًا بعتباتها"),
      ("الأيام 61–90: القياس والتصحيح", 60, 89, "تشغيل لوحة المؤشرات والتقييم الربعي", "مراجعة النتائج الفعلية مقابل المستهدف")]
for i, (a, s0, s1, out, gate) in enumerate(st):
    r = 7 + i
    put(ws, r, 1, a, bold=True)
    put(ws, r, 2, f'=IF($B$4="","",$B$4+{s0})', fmt="dd/mm/yyyy", center=True); put(ws, r, 3, f'=IF($B$4="","",$B$4+{s1})', fmt="dd/mm/yyyy", center=True)
    put(ws, r, 4, out, inp=True); put(ws, r, 5, None, inp=True); put(ws, r, 6, gate, inp=True); put(ws, r, 7, None, inp=True, center=True)
dv_list(ws, ["لم تبدأ", "جارية", "اجتازت البوابة"], "G7:G9")
put(ws, 11, 1, "المراحل المجتازة", bold=True); put(ws, 11, 2, '=COUNTIF(G7:G9,"اجتازت البوابة")&" من 3"', center=True)
put(ws, 12, 1, "اليوم الحالي من الخطة", bold=True); put(ws, 12, 2, '=IF($B$4="","",TODAY()-$B$4+1)', center=True)

# ------------------------------------------------------------------ 16. monthly CEO checklist
ws = sheet("16 قائمة التحقق الشهرية", "16. قائمة التحقق الشهرية للرئيس التنفيذي", "أجب عن كل سؤال وسجّل دليل الإثبات. تُحسب نسبة الاستيفاء تلقائيًا.", 123, [24, 56, 14, 34, 16])
header(ws, 5, ["مجال المراجعة", "السؤال التنفيذي", "الحالة", "دليل الإثبات", "تاريخ الإجراء التصحيحي"])
ck = [("السيولة والموازنة", "هل التدفق النقدي والهوامش ضمن الخطة؟"), ("القرارات المعلقة", "هل أُغلقت جميع قرارات المحاضر السابقة، ولا يوجد قرار معلق أكثر من 72 ساعة؟"),
      ("الكفاءات والحوكمة", "هل التزم الجميع بحدود DOA واجتماعات 1:1؟"), ("المخاطر", "هل حُدّث سجل المخاطر ومؤشرات KRI (ISO 31000)؟"),
      ("مؤشرات الأداء", "هل صدرت لوحة المؤشرات الشهرية قبل اليوم الخامس؟"), ("التواصل", "هل صدرت الرسالة الأسبوعية وعُقد اللقاء الشهري المفتوح؟")] + [("", "")] * 4
for i, (a, qq) in enumerate(ck):
    r = 6 + i
    put(ws, r, 1, a or None, inp=not a, bold=bool(a)); put(ws, r, 2, qq or None, inp=not qq); put(ws, r, 3, None, inp=True, center=True); put(ws, r, 4, None, inp=True); put(ws, r, 5, None, inp=True, fmt="dd/mm/yyyy", center=True)
dv_list(ws, ["مستوفى", "جزئي", "غير مستوفى"], "C6:C15")
rag(ws, "C6:C15", 'C6="مستوفى"', 'C6="جزئي"', 'C6="غير مستوفى"')
put(ws, 17, 1, "نسبة الاستيفاء", bold=True); put(ws, 17, 3, '=IF(COUNTA(C6:C15)=0,"",(COUNTIF(C6:C15,"مستوفى")+0.5*COUNTIF(C6:C15,"جزئي"))/COUNTA(C6:C15))', fmt="0%", center=True, bold=True)
note(ws, 18, "«جزئي» يُحسب نصف نقطة في هذا الملف (اختيار من الملف وليس من الكتاب).", 5)
CHECK = "'16 قائمة التحقق الشهرية'!C17"

# ------------------------------------------------------------------ readiness card (24)
ws = sheet("بطاقة الجاهزية 24", "بطاقة الجاهزية النهائية لمجلس الإدارة والرئيس التنفيذي (24 نقطة تحقق)", "قبل اعتماد إغلاق دورة التحول السنوية، يراجع رئيس المجلس والرئيس التنفيذي هذه النقاط للتحقق من رسوخ منظومة G6.", 127, [6, 80, 14, 34])
header(ws, 5, ["#", "نقطة التحقق", "متحققة؟", "الدليل"])
pts = ["وجود وصف مكتوب ومعتمد لصلاحيات رئيس المجلس مقابل الرئيس التنفيذي دون تداخل.", "التزام جميع الشركاء والملاك بتوجيه الملاحظات عبر مجلس الإدارة فقط.",
       "وجود خطة تعاقب قيادي محدثة للمناصب الستة الحرجة في الشركة.", "قدرة كل مدير قطاع على تسمية الأولويات الخمس الكبرى للشركة بدقة.",
       "ربط جميع المبادرات الرأسمالية بمؤشرات عائد وجدول زمني معتمد.", "تفعيل بطاقة الأداء المتوازن بأربع ركائز (مالي، عملاء، عمليات، تعلّم).",
       "صدور لوحة المؤشرات الشهرية قبل اليوم الخامس من كل شهر ميلادي.", "وجود عتبات إنذار مبكر (Leading Indicators) للمبيعات والجودة والسيولة.",
       "تطبيق جلسات الدروس المستفادة بدون لوم لتعزيز الأمان النفسي.", "ارتفاع نسبة الإبلاغ المبكر عن الأعطال والمخاطر قبل تفاقمها.",
       "ربط نظام الحوافز والمكافآت بالنتائج القابلة للقياس لا بساعات التواجد.", "إجراء مراجعة ربع سنوية لمعدلات دوران الكفاءات وأسبابها الجذرية.",
       "خلو محفظة الشركة من خطوط إنتاج أو عقود خاسرة غير مبررة استراتيجيًا.", "فحص القرارات الاستراتيجية الكبرى أمام مصائد التحيز السلوكي.",
       "وجود سجل مخاطر محدث ومفعل وفق إطار ISO 31000:2018.", "حسم أي قرار أزمة أو تعثر تشغيلي خلال مهلة لا تتجاوز 14 يومًا.",
       "تطبيق مصفوفة تفويض الصلاحيات (DOA) ماليًا وإداريًا دون تجاوزات.", "التزام المديرين بقاعدة عدم رفع المشكلات دون بديلين مقترحين للحل.",
       "انخفاض الاعتمادات التشغيلية اليومية المرفوعة لمكتب الرئيس التنفيذي بنسبة ≥ 70%.", "رفع تقرير أداء موحد ومختصر لمجلس الإدارة يركز على الاستثناءات والقرارات.",
       "انتظام الرسالة القيادية الأسبوعية واللقاء الشهري المفتوح (Town Hall).", "تطابق رسائل القيادة العليا مع سياسات الموارد البشرية والمكافآت.",
       "قياس نسبة استيعاب الموظفين لقرارات التغيير بنسبة لا تقل عن 85%.", "توثيق كافة مراجعات G6 في سجل الحوكمة المؤسسية للمقارنة السنوية."]
for i, p in enumerate(pts):
    r = 6 + i
    put(ws, r, 1, i + 1, center=True); put(ws, r, 2, p); put(ws, r, 3, None, inp=True, center=True); put(ws, r, 4, None, inp=True)
dv_list(ws, ["نعم", "لا"], "C6:C29")
rag(ws, "C6:C29", 'C6="نعم"', 'FALSE', 'C6="لا"')
put(ws, 31, 2, "النقاط المتحققة", bold=True); put(ws, 31, 3, '=COUNTIF(C6:C29,"نعم")&" / 24"', center=True, bold=True)
put(ws, 32, 2, "نسبة الجاهزية", bold=True); put(ws, 32, 3, '=COUNTIF(C6:C29,"نعم")/24', fmt="0%", center=True, bold=True)
READY = "'بطاقة الجاهزية 24'!C32"

# ------------------------------------------------------------------ summary dashboard
ws = sheet("لوحة الملخص", "لوحة الملخص التنفيذي لمنظومة G6", "تجمع هذه الورقة أهم النتائج من الأوراق الأخرى تلقائيًا. لا تُدخل فيها بيانات.", 0, [44, 22, 40])
header(ws, 5, ["المؤشر", "القيمة", "المصدر"])
rows = [("نتيجة التقييم الذاتي للرئيس التنفيذي (من 100)", f"={CEO_SCORE}", "1 التقييم الذاتي", "0.0"),
        ("مبادرات الخطة المختصرة الجاهزة للاعتماد", "=COUNTIF('3 الخطة المختصرة'!I6:I10,\"✓*\")&\" من \"&COUNTA('3 الخطة المختصرة'!E6:E10)", "3 الخطة المختصرة", None),
        ("مؤشرات BSC في المنطقة الحمراء أو غير المستوفاة", "=COUNTIF('4 بطاقة الأداء BSC'!I7:I18,\"أحمر\")+COUNTIF('4 بطاقة الأداء BSC'!I7:I18,\"غير مستوفى\")", "4 بطاقة الأداء BSC", None),
        ("أنشطة RACI تحتاج تصحيحًا", "=COUNTIF('8 مصفوفة RACI'!H6:H17,\"⚠*\")", "8 مصفوفة RACI", None),
        ("استثناءات التقرير الشهري", "='9 التقرير الشهري'!B20", "9 التقرير الشهري", None),
        ("قرارات تنفيذية متأخرة", "='10 محضر الاجتماع'!B34", "10 محضر الاجتماع", None),
        ("نسبة إغلاق القرارات التنفيذية", "='10 محضر الاجتماع'!B35", "10 محضر الاجتماع", "0%"),
        ("مؤشرات KPIs غير محققة أو غير مستوفاة", "=COUNTIF('14 مؤشرات الأداء KPIs'!J6:J21,\"غير*\")", "14 مؤشرات الأداء KPIs", None),
        ("نسبة استيفاء قائمة التحقق الشهرية", f"={CHECK}", "16 قائمة التحقق الشهرية", "0%"),
        ("نسبة الجاهزية النهائية (24 نقطة)", f"={READY}", "بطاقة الجاهزية 24", "0%")]
for i, (a, f_, src, fmt) in enumerate(rows):
    r = 6 + i
    put(ws, r, 1, a, bold=True); put(ws, r, 2, f_, fmt=fmt, center=True, bold=True); put(ws, r, 3, src)
    ws.cell(r, 3).hyperlink = f"#'{src}'!A1"; ws.cell(r, 3).font = Font(name=F, color=RED, underline="single")
SHEETS.pop()   # the dashboard is listed first in the guide, separately

# ------------------------------------------------------------------ guide sheet content
g.merge_cells("A1:D1"); c = g.cell(1, 1, "ملف أدوات «الأسرار الستة للإدارة الناجحة — منظومة جوجان G6»"); c.font = Font(name=F, size=16, bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor=NAVY); c.alignment = CENTER
g.row_dimensions[1].height = 34
intro = ["إصدار مجاني من شركة جوجان لخدمات الأعمال يرافق الكتاب (ردمك 978-603-07-4645-3). الكتاب والملف على مكتبة جوجان: https://library.bloggoogan.com/books/six-secrets-of-successful-management/",
         "طريقة الاستخدام: 1) ابدأ بورقة «1 التقييم الذاتي» ثم «2 الفجوات» لتعرف أي المحاور أولى بالبدء. 2) املأ الخلايا الصفراء فقط؛ الخلايا البيضاء معادلات تُحسب تلقائيًا. 3) راجع «لوحة الملخص» في الاجتماع الشهري للقيادة التنفيذية. 4) احفظ نسخة كل ربع سنة للمقارنة.",
         "تنبيه: الأوزان والسقوف والعتبات والأمثلة في هذا الملف استرشادية، والأمثلة المعبأة من الحالات الافتراضية في الكتاب لأغراض التدريب. تُعاير وفق بيانات كل منشأة، وتُراجع مصفوفة الصلاحيات وقرارات الموظفين قانونيًا مع النظام الأساسي ونظام الشركات ونظام العمل الساريين.",
         "للاستشارات الإدارية وإعادة الهيكلة وتحسين الأداء: https://googanconsult.com/"]
for i, t in enumerate(intro):
    r = 2 + i
    g.merge_cells(start_row=r, start_column=1, end_row=r, end_column=4)
    c = g.cell(r, 1, t); c.font = Font(name=F, size=11, color="333333", bold=(i == 2)); c.alignment = WRAP; g.row_dimensions[r].height = 46
hr = 7
for j, t in enumerate(["#", "الورقة", "ما الذي تفعله", "صفحة الكتاب"], 1):
    c = g.cell(hr, j, t); c.font = Font(name=F, bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor=RED); c.alignment = CENTER; c.border = BOX
what = {"1 التقييم الذاتي": "بطاقة فاعلية الرئيس التنفيذي بستة أبعاد موزونة ونتيجة من 100", "2 الفجوات": "العرض الظاهر ← فرضية السبب ← دليل التحقق ← المحور المعالج",
        "3 الخطة المختصرة": "الخطة في صفحة واحدة مع فحص المالك والميزانية والموعد، ومصفوفة الأثر مقابل الجهد", "4 بطاقة الأداء BSC": "المنظورات الأربعة بنسبة تقدم وحالة أخضر/أصفر/أحمر",
        "5 التزام العاملين": "خطة تحسين الالتزام وتجميع الاستبيان السري مع قاعدة الحد الأدنى 5 مشاركين", "6 القرارات الصعبة": "مقارنة البدائل الثلاثة وحاسبة صافي الوفر من إيقاف وحدة خاسرة",
        "7 تفويض الصلاحيات DOA": "سقوف الصلاحيات وفاحص يحدد جهة الاعتماد لأي مبلغ", "8 مصفوفة RACI": "توزيع R/A/C/I مع فحص المساءل الواحد",
        "9 التقرير الشهري": "تقرير الاستثناءات: الانحراف عن الموازنة والتصعيد التلقائي", "10 محضر الاجتماع": "متابعة القرارات بمالك وموعد وأيام تأخير",
        "11 سجل قرارات المجلس": "سجل قرارات المجلس وصلاحيتها وحالة تنفيذها", "12 خطة التواصل": "الجمهور والرسالة والقناة وقياس الاستيعاب مقابل 85%",
        "13 إدارة الأزمات": "مراحل الأزمة ومواعيدها القصوى من وقت الرصد", "14 مؤشرات الأداء KPIs": "سجل المؤشرات بالمعادلة والمالك والحالة",
        "15 خطة 90 يومًا": "نوافذ 30/60/90 يومًا وبوابات الانتقال", "16 قائمة التحقق الشهرية": "مراجعة شهرية للرئيس التنفيذي بنسبة استيفاء",
        "بطاقة الجاهزية 24": "24 نقطة تحقق قبل إغلاق دورة التحول السنوية"}
allrows = [("لوحة الملخص", "أهم النتائج من كل الأوراق تلقائيًا", "")] + [(n, what.get(n, ""), p) for n, t, p in SHEETS]
for i, (n, w, p) in enumerate(allrows):
    r = hr + 1 + i
    put(g, r, 1, i, center=True); c = put(g, r, 2, n, bold=True); c.hyperlink = f"#'{n}'!A1"; c.font = Font(name=F, bold=True, color=RED, underline="single")
    put(g, r, 3, w); put(g, r, 4, p or "", center=True)
wb.move_sheet("لوحة الملخص", offset=-(len(wb.sheetnames) - 2))
wb.properties.title = "أدوات منظومة جوجان G6 — الأسرار الستة للإدارة الناجحة"
wb.properties.creator = "شركة جوجان لخدمات الأعمال"
wb.save(sys.argv[1])
print("saved", sys.argv[1], len(wb.sheetnames), "sheets")
