"""Full-text chapter pages for Googan's own books (books.py entries with "fulltext").

Each chapter is an indexable HTML page at /books/<slug>/text/<key>/ built from the book's contents
file (tools/content/books/<slug>.json, made by tools/book_tools). The flip-book reader stays the
exact printed version; these pages carry the same text so it can be read, searched and quoted.
"""
import re
import shutil
from pathlib import Path

HERE = Path(__file__).parent


def _slugify_id(i):
    return f"s{i}"


def render_blocks(blocks, esc, *, fig_base, reader, tool_note=None):
    """blocks -> (html, toc). Kinds: h2 h3 p cap check refs table img."""
    out, toc, n = [], [], 0
    pending_fig = None
    for i, b in enumerate(blocks):
        k = b[0]
        if k == "img":
            nxt = blocks[i + 1] if i + 1 < len(blocks) else None
            cap = nxt[1] if nxt and nxt[0] == "cap" and nxt[1].startswith("الشكل") else ""
            pending_fig = cap
            alt = cap or "شكل توضيحي من الكتاب"
            out.append(f'<figure class="bt-fig"><img src="{fig_base}{b[1]}" alt="{esc(alt)}" width="{b[3]}" height="{b[4]}" loading="lazy" decoding="async">'
                       f'{f"<figcaption>{esc(cap)}</figcaption>" if cap else ""}</figure>')
            continue
        if k == "cap":
            if pending_fig is not None and b[1] == pending_fig:
                pending_fig = None
                continue
            out.append(f'<p class="bt-cap">{esc(b[1])}</p>')
            continue
        pending_fig = None
        if k == "h2":
            n += 1
            out.append(f'<h2 id="{_slugify_id(n)}">{esc(b[1])}</h2>')
            toc.append((f"{_slugify_id(n)}", b[1]))
        elif k == "h3":
            n += 1
            out.append(f'<h3 id="{_slugify_id(n)}">{esc(b[1])}</h3>')
            m = re.match(r"^(\d{1,2})\. ", b[1])
            if tool_note and m:
                out.append(tool_note(int(m.group(1))))
        elif k == "p":
            out.append(f"<p>{esc(b[1])}</p>")
        elif k == "check":
            out.append('<ul class="bt-check">' + "".join(f"<li>{esc(x)}</li>" for x in b[1]) + "</ul>")
        elif k == "refs":
            out.append('<ul class="bt-refs" dir="ltr">' + "".join(f"<li>{esc(x)}</li>" for x in b[1]) + "</ul>")
        elif k == "table":
            rows = b[1]
            head, body = rows[0], rows[1:]
            th = "".join(f'<th scope="col">{esc(c)}</th>' for c in head)
            tb = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in body)
            out.append(f'<div class="table-wrap"><table><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table></div>')
    return "\n".join(out), toc


def build_fulltext(bk, secs, root, *, page, banner, crumbs, esc, icon, short, site, cat_name):
    """Write the chapter pages. Returns (urls, chapters) where chapters = [(url, title, desc, first_page, last_page)]."""
    base = f"/books/{bk['slug']}/"
    read = base + "read/"
    fig_dir = HERE / "content" / "books" / f"{bk['slug']}-figs"
    if fig_dir.exists():
        shutil.copytree(fig_dir, root / bk["slug"] / "fig", dirs_exist_ok=True)
    chapters = []
    for key, title, desc, idx in bk["fulltext"]:
        idx = list(idx)
        chapters.append((f"{base}text/{key}/", title, desc, secs[idx[0]]["page"], secs[idx[-1]]["last"], key, idx))
    files = bk.get("files", [])
    xlsx = next((f for f, _ in files if f.endswith(".xlsx")), None)
    bt = bk.get("short_title", bk["title"])

    def tool_note(n):
        if not xlsx or not 1 <= n <= 16:
            return ""
        return (f'<p class="bt-tool">{icon("doc")}هذا النموذج جاهز للتعبئة في <a href="{base}files/{xlsx}" download>ملف Excel المرافق</a> '
                f'(الورقة رقم {n})، بمعادلات تُحسب تلقائيًا.</p>')

    urls = []
    for ci, (url, title, desc, p0, p1, key, idx) in enumerate(chapters):
        parts, toc = [], []
        for si in idx:
            s = secs[si]
            html, t = render_blocks(s["blocks"], esc, fig_base=f"{base}fig/", reader=read, tool_note=tool_note if key == "toolkit" else None)
            first_h2 = next((b for b in s["blocks"] if b[0] == "h2"), None)
            head = ""
            if len(idx) > 1 and not first_h2:
                head = f'<h2 id="sec{si}">{esc(s["title"] + (": " + s["sub"] if s.get("sub") else ""))}</h2>'
                toc.append((f"sec{si}", s["title"]))
            pages = f'{s["page"]}' if s["page"] == s["last"] else f'{s["page"]}–{s["last"]}'
            src = f'<p class="bt-src">{icon("book")}<a href="{read}#p={s["page"]}">اقرأ هذا الجزء مصوّرًا كما في الكتاب المطبوع (صفحة {pages})</a></p>'
            parts.append(f'<section class="bt-sec">{head}{html}{src}</section>')
            toc += [x for x in t if len(idx) == 1 or True]
        toc_h = ""
        h3toc = [x for x in toc if x[0].startswith("sec")] or toc
        if len(h3toc) >= 3:
            lis = "".join(f'<li><a href="#{i}">{esc(x)}</a></li>' for i, x in h3toc[:40])
            toc_h = f'<details class="toc" open><summary>محتويات هذا الفصل {icon("down")}</summary><ol>{lis}</ol></details>'
        prev_ = chapters[ci - 1] if ci else None
        next_ = chapters[ci + 1] if ci + 1 < len(chapters) else None
        pager = '<nav class="bt-pager" aria-label="فصول الكتاب">' + \
            (f'<a class="bt-prev" href="{prev_[0]}"><small>الفصل السابق</small>{esc(prev_[1])}</a>' if prev_ else "<span></span>") + \
            (f'<a class="bt-next" href="{next_[0]}"><small>الفصل التالي</small>{esc(next_[1])}</a>' if next_ else "<span></span>") + "</nav>"
        ch_list = "".join(f'<li{" aria-current=\"page\"" if c[0] == url else ""}><a href="{c[0]}">{esc(c[1])}</a></li>' for c in chapters)
        dl = f'<a class="btn" href="{base}{bk["slug"]}.pdf" download>{icon("book")}حمّل الكتاب PDF</a>'
        if xlsx:
            dl += f'<a class="btn ghost" href="{base}files/{xlsx}" download>{icon("doc")}ملف Excel للنماذج</a>'
        side = f"""<aside class="art-side"><div class="side-box bt-book"><a href="{base}"><img src="{base}pages/001.webp" alt="غلاف كتاب {esc(bt)}" width="160" height="226" loading="lazy"></a>
<p><strong><a href="{base}">{esc(bt)}</a></strong><br><small>ردمك {esc(bk.get("isbn", ""))}</small></p><p class="bt-dl">{dl}</p></div>
<div class="side-box"><h2>فصول الكتاب</h2><ol class="bt-chs">{ch_list}</ol></div>
<div class="cta"><p class="cta-title">تطبيق المنظومة في شركتك</p><p>لإعادة هيكلة الأعمال وتحسين الأداء ومراجعة الحوكمة والصلاحيات مع مستشاري جوجان.</p><a class="btn" href="{bk['consult_url']}">الاستشارات الإدارية وإعادة الهيكلة</a></div></aside>"""
        cr = crumbs([(short, "/"), ("مكتبة الكتب", "/books/"), (cat_name, f"/books/c/{bk['category']}/"), (bt, base), (title, None)])
        body = banner(esc(title), esc(desc), cr) + f"""<div class="wrap art-grid bk-grid"><article class="art-main">
<p class="bt-from">{icon("book")}من كتاب <a href="{base}">{esc(bk["title"])}</a> — صفحات {p0}–{p1}. النص منقول من الكتاب كما هو؛ والجداول والأشكال بصيغتها الأصلية في <a href="{read}#p={p0}">النسخة المصوّرة</a> و<a href="{base}{bk["slug"]}.pdf">ملف PDF</a>.</p>
{toc_h}<div class="prose bt-text">{"".join(parts)}</div>{pager}</article>{side}</div>"""
        full = site + url
        ld = [{"@context": "https://schema.org", "@graph": [
            {"@type": "Chapter", "@id": full + "#chapter", "name": title, "description": desc, "url": full, "inLanguage": "ar",
             "pageStart": p0, "pageEnd": p1, "position": ci + 1, "isAccessibleForFree": True,
             "isPartOf": {"@type": "Book", "@id": site + base + "#book", "name": bk["title"], "isbn": bk.get("isbn"), "url": site + base},
             "author": {"@type": "Organization", "name": bk["authors_ar"], "url": bk.get("credit_url")}},
            {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": site + u} for i, (n, u) in enumerate(
                [(short, "/"), ("مكتبة الكتب", "/books/"), (cat_name, f"/books/c/{bk['category']}/"), (bt, base), (title, url)])]}]}]
        d = root / bk["slug"] / "text" / key
        d.mkdir(parents=True, exist_ok=True)
        d.joinpath("index.html").write_text(page(f"{title} | {bt}", desc, url, body, ld=ld, og_type="article", cls="is-article",
                                                 og_image=site + base + "pages/001.webp"), encoding="utf-8")
        urls.append(url)
    return urls, chapters


def chapters_html(chapters, esc, icon):
    lis = "".join(f'<li><a href="{u}"><span class="bk-ch">{esc(t)}</span><b>{esc(d)}</b><small>صفحات {a}–{b}</small></a></li>' for u, t, d, a, b, *_ in chapters)
    return (f'<div class="wrap bk-contents bt-full"><h2>اقرأ الكتاب نصًّا على الموقع</h2><p class="bk-hint">كل فصل في صفحة مستقلة بنص الكتاب نفسه، '
            f'تقرؤها على الجوال دون تكبير، ويمكن البحث في نصها بالكلمات.</p><ol class="bk-chs">{lis}</ol></div>')


def guide_g6(bk, chapters, esc, icon):
    """Usage guide, Excel explanation, notes and related links for «الأسرار الستة». Facts here come from the book itself."""
    base = f"/books/{bk['slug']}/"
    ch = {c[5]: c[0] for c in chapters}
    x = f"{base}files/googan-g6-executive-toolkit.xlsx"
    roles = [("رئيس وأعضاء مجلس الإدارة", "المحور 1 (القيادة والقرار) والمحور 5 (التفويض والحوكمة)", "ميثاق صلاحيات الشركاء، ومصفوفة DOA، وتقرير المجلس الموحد", "اجتماع ربع سنوي ومراجعة شهرية للاستثناءات"),
             ("الرئيس التنفيذي / المدير العام", "المحاور الستة كلها ودراسة الحالة", "بطاقة الأداء المتوازن، وسجل القرارات الحرجة، وخطة 7/30/90 يومًا", "مراجعة أسبوعية للقرارات ولقاء شهري 1:1"),
             ("المدير المالي (CFO)", "المحور 2 (التحكم بالمستقبل) والمحور 4 (القرارات الحاسمة)", "موازنة المبادرات، واختبار الحساسية، وسجل المخاطر ISO 31000", "لوحة نبض أسبوعية وإغلاق شهري منضبط"),
             ("مدير الموارد البشرية", "المحور 3 (الالتزام والأمان النفسي) والمحور 6 (التواصل)", "مقياس الأمان النفسي، وخطة التعاقب، واستبيان استيعاب التغيير", "مراجعة دوران الكفاءات شهريًا وتقييم فصلي"),
             ("مديرو الإدارات والصف الثاني", "المحور 3 (المساءلة) والمحور 5 (آلية Oncken & Wass)", "مصفوفة RACI، ونموذج رفع المشكلة مع بديلين، وقائمة التحقق", "جلسات ميدانية أسبوعية والتزام بمؤشرات القسم")]
    role_rows = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in roles)
    sheets = [("لوحة الملخص", "تجمع النتائج من الأوراق كلها تلقائيًا للاجتماع الشهري."), ("1 التقييم الذاتي", "ستة أبعاد بأوزان استرشادية، ونتيجة من 100 بمعادلة الكتاب: (مجموع النواتج الموزونة ÷ 5) × 100."),
              ("2 الفجوات", "العرض الظاهر، ثم فرضية السبب، ثم دليل التحقق، ثم المحور المعالج G6-01 إلى G6-06."), ("3 الخطة المختصرة", "خمس أولويات بحد أقصى، ويرفض الملف أي مبادرة ينقصها مالك أو ميزانية أو موعد؛ ومعها مصفوفة الأثر مقابل الجهد."),
              ("4 بطاقة الأداء BSC", "المنظورات الأربعة، ونسبة التقدم من خط الأساس إلى المستهدف، وحالة أخضر/أصفر/أحمر بعتبات تعدّلها."), ("5 التزام العاملين", "خطة تحسين الالتزام وتجميع الاستبيان السري، ولا تظهر نتيجة أي مجموعة أقل من 5 مشاركين."),
              ("6 القرارات الصعبة", "مقارنة البدائل الثلاثة، وتنبيه إن لم تكتمل المراجعة القانونية، وحاسبة صافي الوفر من إيقاف وحدة خاسرة."), ("7 تفويض الصلاحيات DOA", "سقوف الصرف لكل مستوى، وفاحص يحدد جهة الاعتماد لأي مبلغ مدرج أو غير مدرج بالموازنة."),
              ("8 مصفوفة RACI", "توزيع R/A/C/I مع فحص أن لكل نشاط مساءلًا واحدًا ومنفذًا على الأقل."), ("9 التقرير الشهري", "الإدارة بالاستثناء: نسبة الانحراف عن الموازنة وتصعيد تلقائي فوق ±5%."),
              ("10 محضر الاجتماع", "قرار ومالك فرد واحد وتاريخ استحقاق، مع حساب أيام التأخير ونسبة الإغلاق."), ("11 سجل قرارات المجلس", "رقم القرار وصلاحيته النظامية وحالته ودليل إغلاقه."),
              ("12 خطة التواصل", "الجمهور والرسالة والقناة والمسؤول، وقياس الاستيعاب مقابل مستهدف 85%."), ("13 إدارة الأزمات", "المواعيد القصوى لكل مرحلة تُحسب من وقت رصد الأزمة."),
              ("14 مؤشرات الأداء KPIs", "المؤشر ومعادلته ومصدره ومالكه، والقيمة المفقودة تُسجل «غير مستوفى»."), ("15 خطة 90 يومًا", "نوافذ 30/60/90 يومًا من تاريخ البدء وبوابات الانتقال."),
              ("16 قائمة التحقق الشهرية", "أسئلة المراجعة الشهرية للرئيس التنفيذي ونسبة الاستيفاء."), ("بطاقة الجاهزية 24", "النقاط الأربع والعشرون قبل إغلاق دورة التحول السنوية.")]
    sheet_lis = "".join(f"<li><b>{esc(a)}</b>: {esc(b)}</li>" for a, b in sheets)
    lib = "https://library.bloggoogan.com"
    enc = "https://www.bloggoogan.com"
    return f"""<div class="wrap narrow prose bt-guide">
<h2 id="how">كيف تستخدم هذا الكتاب؟</h2>
<p>صُمم الكتاب ليكون مرجع عمل داخل مجالس الإدارة ومكاتب الرؤساء التنفيذيين، لا كتاب قراءة نظرية. يمر كل محور من محاوره الستة بالدورة نفسها: <strong>التشخيص ← القرار ← التنفيذ ← القياس ← التصحيح</strong>. وفي كل محور ثمانية عشر بندًا ثابتًا، منها المشكلة وأعراضها، والتأصيل العلمي، ونموذج جوجان بمواصفاته الاثنتي عشرة، وحالة تاريخية، ومحاكاة بالريال السعودي، وأدوات ومؤشرات، وخطة 7 و30 و90 يومًا، وبروتوكول تدخل طارئ في أول 48 ساعة.</p>
<ol>
<li><strong>ابدأ بالتشخيص لا بالقراءة من الصفحة الأولى.</strong> املأ نموذج التقييم الذاتي للرئيس التنفيذي (صفحة 93) ومصفوفة التشخيص السريع (صفحة 13)، فهما يحددان المحور الأولى بالبدء في شركتك.</li>
<li><strong>اقرأ المحاور ذات الأولوية لدورك</strong> بحسب الجدول التالي، وهو من الكتاب نفسه (صفحة 14).</li>
<li><strong>طبّق خطة 7 أيام ثم 30 ثم 90 يومًا</strong> في نهاية كل محور، وسجّل القرارات في محضر الاجتماع وسجل القرارات.</li>
<li><strong>استخدم ملف Excel المرافق</strong> بدل طباعة النماذج: الخلايا الصفراء للإدخال، والبيضاء معادلات تُحسب تلقائيًا، و«لوحة الملخص» تجمع النتائج للاجتماع الشهري.</li>
<li><strong>اختم الدورة السنوية ببطاقة الجاهزية</strong> (24 نقطة تحقق، صفحة 127)، واحفظ نسخة من الملف كل ربع سنة للمقارنة.</li>
</ol>
<div class="table-wrap"><table><thead><tr><th scope="col">الدور القيادي</th><th scope="col">المحاور ذات الأولوية</th><th scope="col">الأدوات الأساسية للتطبيق الفوري</th><th scope="col">الإيقاع المقترح للمتابعة</th></tr></thead><tbody>{role_rows}</tbody></table></div>
<p>يميّز الكتاب بين أربعة أنواع من المحتوى ويضع وسمها أمام الفقرات: <strong>(A)</strong> حالات تاريخية موثقة من المرجع الأساسي (Robinson, 2004)، و<strong>(B)</strong> تأصيل علمي من مراجع دولية، و<strong>(C)</strong> نماذج جوجان الاسترشادية، و<strong>(D)</strong> محاكاة تدريبية بشركات افتراضية. فلا تعامل أرقام النوع (D) نتائجَ حقيقية.</p>

<h2 id="excel">ملف Excel المرافق: النماذج الستة عشر جاهزة للتعبئة</h2>
<p class="dl-box"><a class="btn" href="{x}" download>{icon("doc")}حمّل ملف Excel مجانًا</a></p>
<p>يضم الملف ورقة لكل نموذج من نماذج حقيبة الأدوات، وورقة لبطاقة الجاهزية، ولوحة ملخص، ودليلًا بروابط إلى كل ورقة. الأوراق من اليمين إلى اليسار، وأُعد الملف لبرنامج Excel وجُرّبت معادلاته في LibreOffice:</p>
<ul>{sheet_lis}</ul>
<p>الأمثلة المعبأة في بعض الأوراق مأخوذة من الأمثلة المحلولة في الكتاب، وهي لشركات افتراضية لأغراض التدريب؛ احذفها وضع أرقام شركتك. وللاطلاع على الأدوات المالية المكمّلة (تقييم المشاريع، والموازنة النقدية، والنسب المالية) راجع <a href="{enc}/2026/11/free-excel-financial-tools.html">أدوات جوجان المالية المجانية</a>.</p>

<h2 id="notes">ملاحظات مهمة قبل التطبيق</h2>
<ul>
<li><strong>الأوزان والسقوف والعتبات استرشادية.</strong> أوزان بطاقة تقييم الرئيس التنفيذي مقترحة من جوجان وليست معيارًا دوليًا، وكل النسب والمستهدفات في المحاكاة تُعاير وفق بيانات كل منشأة، كما ينص الكتاب.</li>
<li><strong>مصفوفة الصلاحيات (DOA) لا تُنسخ كما هي.</strong> تُوائم مع النظام الأساسي للشركة والمسائل المحجوزة لمجلس الإدارة ونظام الشركات السعودي ولائحة حوكمة الشركات، ولا تسقط المساءلة بالتفويض.</li>
<li><strong>قرارات الموظفين وإعادة الهيكلة</strong> تمر أولًا بمراجعة المستشار القانوني المختص وفق نظام العمل الساري، مع احترام الإشعارات والمستحقات.</li>
<li><strong>استبيان الالتزام أداة استرشادية غير مقنّنة نفسيًا</strong>، طوعي وسري، تُجمع نتائجه للمجموعات من 5 أفراد فأكثر، ولا يُستخدم أداة عقاب.</li>
<li><strong>قراءة النص على الموقع وقراءة الكتاب المصوّر:</strong> صفحات الفصول تنقل نص الكتاب ليُقرأ ويُبحث فيه؛ أما الجداول والأشكال بتنسيقها الأصلي فمرجعها النسخة المصوّرة وملف PDF.</li>
</ul>

<h2 id="studies">صلة الكتاب بالدراسات الاقتصادية ودراسات الجدوى</h2>
<p>قرارات المحور الرابع ودراسة الحالة، مثل إيقاف خط إنتاج خاسر أو تمويل توسع من التدفقات النقدية، تحتاج أرقامًا مدروسة قبل الحسم. هذه موارد مجانية مكمّلة:</p>
<ul>
<li><a href="{enc}/2026/11/free-feasibility-financial-model.html">النموذج المالي لدراسة الجدوى (Excel مجاني)</a> لتقدير جدوى خط إنتاج أو توسع جديد.</li>
<li><a href="{enc}/2026/11/investment-appraisal-excel.html">حاسبة تقييم المشاريع الاستثمارية</a>: صافي القيمة الحالية ومعدل العائد الداخلي وفترة الاسترداد.</li>
<li><a href="{enc}/2026/11/monthly-cash-budget-excel.html">الموازنة النقدية الشهرية</a> لحماية السيولة أثناء التحول.</li>
<li><a href="/books/from-idea-to-successful-business/">كتاب «من الفكرة إلى المشروع الناجح»</a> من جوجان: دليل تأسيس المشاريع ودراسات الجدوى.</li>
<li>دراسات علمية مترجمة في <a href="{lib}/studies/f/management/">الإدارة</a> و<a href="{lib}/studies/f/hr/">الموارد البشرية</a> و<a href="{lib}/studies/f/finance/">التمويل</a> و<a href="{lib}/studies/f/economics/">الاقتصاد</a>.</li>
<li>أدلة <a href="{enc}/topics/management/">الإدارة وإعادة الهيكلة</a> و<a href="{enc}/topics/financial-analysis/">التحليل المالي</a> و<a href="{enc}/topics/feasibility/">دراسات الجدوى</a> في موسوعة جوجان.</li>
</ul>
<div class="cta inline"><p class="cta-title">هل تريد تطبيق المنظومة مع مستشار؟</p><p>تقدم شركة جوجان لخدمات الأعمال خدمة إعادة هيكلة الأعمال وتحسين الأداء، وخدمة دراسات الجدوى لمشاريع الاستثمار والتوسع.</p>
<a class="btn" href="{bk['consult_url']}">إعادة هيكلة الأعمال وتحسين الأداء</a> <a class="btn ghost" href="{bk['feas_url']}">دراسات الجدوى لمشاريع الاستثمار</a></div>
</div>"""
