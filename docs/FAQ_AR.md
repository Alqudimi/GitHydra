# ❓ الأسئلة الشائعة — GitHydra FAQ

مجموعة شاملة من الأسئلة التي يطرحها المستخدمون (المبتدئون والمطورون) مع أجوبة
مفصلة. إن لم تجد سؤالك: راجع [دليل حل المشاكل](TROUBLESHOOTING_AR.md) أو
[افتح Issue](https://github.com/Alqudimi/GitHydra/issues).

---

## الأسئلة العامة

### 1. ما هو GitHydra بالضبط؟
أداة سطر أوامر مبنية بـ Python تغلف Git كاملًا في واجهة طرفية جميلة وموجَّهة:
قوائم تفاعلية، جداول ملوّنة، أشرطة تقدم، ورسائل مساعدة بالعربية والإنجليزية.
هي **لا تستبدل Git** ولا تغيّر مستودعك — إنها واجهة ودية فوق Git القياسي.

### 2. لماذا أستخدم GitHydra بدلًا من git مباشرة؟
- **لا حاجة لحفظ الخيارات**: القائمة التفاعلية تعرض كل العمليات مصنّفة.
- **تعلم أثناء العمل**: كل عملية في القائمة تطبع الأمر المكافئ لها.
- **تجربة بصرية**: جداول وألوان وأشرطة تقدم بدل نص رمادي.
- **أدوات إضافية**: فحص صحة (`doctor`)، توليد سجل تغييرات (`changelog`)،
  إدارة `.gitignore` (`ignore`)، إحصائيات، تحليلات، لوحة ويب محلية.

### 3. هل GitHydra مجاني؟
نعم، مرخّص بترخيص MIT — استخدمه وعدّله ووزّعه بحرية (مع إبقاء إشعار الترخيص).

### 4. من مطور GitHydra؟
**Abdulaziz Mohammed Alqudimi** — abodx1234freey@gmail.com —
[Alqudimi/GitHydra](https://github.com/Alqudimi/GitHydra)

### 5. هل يعمل على Windows / macOS / Linux؟
نعم على الأنظمة الثلاثة. المتطلبات الوحيدة: Python ≥ 3.8 و Git ≥ 2.20.
انظر [دليل التثبيت](INSTALLATION_AR.md).

### 6. هل يعدّل GitHydra مستودعاتي بطريقة غير قياسية؟
لا. GitHydra ينفّذ أوامر Git القياسية نفسها عبر GitPython. أي أداة Git أخرى
(VS Code، GitHub Desktop، git CLI) ترى مستودعك بشكل طبيعي تمامًا.

### 7. ما الفرق بين Git و GitHub و GitHydra؟
- **Git**: نظام إدارة الإصدارات المحلي على جهازك.
- **GitHub**: خدمة سحابية لاستضافة مستودعات Git.
- **GitHydra**: واجهة استخدام لـ Git على جهازك (يمكنها أيضًا التحدث مع GitHub
  عبر أمر `cloud`).

---

## التثبيت والتحديث

### 8. كيف أثبّت GitHydra؟
```bash
pip install githydra
```
للإضافات:
```bash
pip install githydra[web]    # لوحة الويب
pip install githydra[ai]     # ميزات الذكاء الاصطناعي
pip install githydra[web,ai] # كلاهما
```

### 9. كيف أتأكد أن التثبيت نجح؟
```bash
githydra --version
githydra doctor
```
أمر `doctor` يفحص كل شيء: وجود git، إصداره، هوية المستخدم، المستودع، والإضافات.

### 10. كيف أحدّث GitHydra؟
```bash
pip install --upgrade githydra
```

### 11. حصلت على خطأ `command not found: githydra`؟
Script directory ليس في PATH. جرّب:
```bash
python -m githydra --version   # تشغيل مباشر بدون سكربت
```
أو أضف مجلد `bin` الخاص بـ pip إلى PATH، أو استخدم `python -m pip show githydra`
لمعرفة مكان التثبيت. التفاصيل في [دليل حل المشاكل](TROUBLESHOOTING_AR.md).

### 12. هل يمكن تثبيت نسخة قديمة محددة؟
```bash
pip install githydra==3.1.0
```
لكن ننصح بأحدث إصدار — قبل 3.2.0 كان هناك خلل حرج يوقف التشغيل عند غياب
مكونات اختيارية.

---

## الاستخدام اليومي

### 13. ما أول أمر يجب أن أجربه؟
```bash
githydra
```
بدون أي أمر تُفتح القائمة التفاعلية تلقائيًا. أو ابدأ بـ:
```bash
githydra doctor    # فحص شامل للبيئة
githydra status    # حالة المستودع الحالي
```

### 14. كيف أنشئ مستودعًا جديدًا؟
```bash
mkdir my-project && cd my-project
githydra init
githydra ignore template python   # .gitignore جاهز للبيثون
githydra doctor                    # تحقق أن كل شيء سليم
```

### 15. كيف أجهّز الملفات وأعمل التزامًا (commit)؟
```bash
githydra stage add --all
githydra commit -m "feat: وصف التغيير"
```
أو من القائمة التفاعلية: الفئة 2 (الملفات والتجهيز) ← "Stage all files"
ثم الفئة 3 ← "Create commit".

### 16. كيف أكتب رسالة التزام جيدة؟
استخدم صيغة Conventional Commits — يتعرف عليها GitHydra تلقائيًا:
```
feat: ميزة جديدة
fix: إصلاح خطأ
docs: توثيق
refactor: تحسين داخلي
test: اختبارات
chore: مهام صيانة
```
بهذه الصيغة يستطيع أمر `githydra changelog generate` تجميع الالتزامات حسب
النوع تلقائيًا.

### 17. كيف أنشئ فرعًا وأبدأ العمل عليه؟
```bash
githydra branch create feature-x --checkout   # إنشاء + تبديل فوري
# ... العمل ...
githydra branch merge feature-x               # دمج بعد الانتهاء
```

### 18. كيف أرفع عملي إلى GitHub؟
```bash
githydra remote add origin https://github.com/USER/REPO.git
githydra sync push
```

### 19. ماذا يفعل `githydra doctor` بالضبط؟
يفحص 14 بندًا ويعرض جدول PASS/WARN/FAIL:
- وجود git وإصداره (تحذير إن كان أقل من 2.20)
- صلاحية المستودع الحالي
- ضبط `user.name` و`user.email` (فشل = لا يمكن الالتزام)
- ملفات غير ملتزَم بها أو غير متتبَّعة (تحذير)
- وجود Remote (تحذير إن غاب)
- ملفات متتبَّعة أكبر من 10MB (تحذير)
- وجود `.gitignore` (تحذير إن غاب)
- تثبيت الإضافات الاختيارية web/ai (تحذير)
**رمز الخروج** 0 عند عدم وجود فشل، و1 إن وُجد فشل — لذلك يصلح للسكربتات الآلية.

### 20. كيف أولّد سجل تغييرات للمشروع؟
```bash
githydra changelog generate                      # منذ آخر وسم
githydra changelog generate --all                # كل التاريخ
githydra changelog generate -o docs/CHANGES.md    # مسار مخصص
```
يولّد ملف Markdown مجمّعًا حسب نوع الالتزام (✨ Added / 🐛 Fixed / 📚 Documentation...).

### 21. كيف أدير ملف `.gitignore`؟
```bash
githydra ignore list                # عرض الإدخالات
githydra ignore add "*.log" build/  # إضافة (بدون تكرار)
githydra ignore remove build/       # حذف
githydra ignore template             # عرض القوالب الجاهزة
githydra ignore template python     # تطبيق قالب كامل
```
القوالب الجاهزة: python، node، java، vscode، jetbrains، macos، windows، linux.

### 22. ما فائدة الأسماء المستعارة (aliases)؟
اختصارات لأوامرك المتكررة:
```bash
githydra alias add st status
githydra alias list
```

### 23. أين تُحفظ السجلات؟
في `~/.githydra/logs/githydra_YYYYMMDD.log` — ملف لكل يوم بكل العمليات.

---

## لوحة الويب والذكاء الاصطناعي

### 24. كيف أشغّل لوحة الويب؟
```bash
pip install githydra[web]
githydra web                 # http://127.0.0.1:5000
```
التفاصيل الكاملة في [دليل لوحة الويب](WEB_DASHBOARD_AR.md).

### 25. لماذا لوحة الويب تعمل على 127.0.0.1 فقط؟
قرار أمني مقصود. لوحة GitHydra تتحكم في مستودعك **بدون مصادقة افتراضيًا**،
وإظهارها على الشبكة يعني أن أي جهاز مجاور يمكنه إنشاء التزامات في مستودعك.
إن أردت ذلك رغمًا (على شبكة موثوقة):
```bash
githydra web --host 0.0.0.0
```
وأفضل من ذلك فعّل المصادقة بوضع توكن: `GITHYDRA_WEB_TOKEN=secret` ثم مرر
`X-GitHydra-Token: secret` مع كل طلب API.

### 26. هل أحتاج مفتاح Gemini لاستخدام GitHydra؟
لا إطلاقًا. كل أوامر Git الأساسية تعمل 100% بدون أي مفتاح. ميزات AI فقط
اختيارية تمامًا: `pip install githydra[ai]` + `GEMINI_API_KEY`.
انظر [دليل ميزات AI](AI_FEATURES_AR.md).

### 27. هل يرسل GitHydra بياناتي لأي مكان؟
لا. لا توجد أي قياسات أو تتبّع. أوامر AI فقط (إن فعّلتها أنت) ترسل المحتوى
الذي تطلب مراجعته إلى Google Gemini، وأنت من يقرر تفعيلها.

---

## التغليف والتطوير

### 28. كيف أشارك في تطوير GitHydra؟
راجع [دليل المساهمة](CONTRIBUTING_AR.md) و[دليل المطور](DEVELOPER_GUIDE_AR.md):
ثبّت `pip install -e ".[dev,web,ai]"`، شغّل `pytest` و`ruff`، ثم أرسل Pull Request.

### 29. كيف تُختبر الجودة في المشروع؟
عند كل push وpull request يعمل GitHub Actions تلقائيًا:
- **ruff** للفحص الساكن (حاليًا: صفر أخطاء)
- **pytest** على Python 3.9 و3.10 و3.11 و3.12 (أكثر من 40 اختبارًا)
- **بناء الحزمة** والتحقق منها بـ twine

### 30. كيف يُنشر الإصدار على PyPI؟
آليًا: عند دفع وسم بصيغة `vX.Y.Z` (مطابق تمامًا لإصدار الحزمة) يعمل workflow
النشر: يبني الحزمة، يتحقق منها، ويرفعها بـ twine مع `--skip-existing`.

### 31. أين تعريف الحزمة؟
في `pyproject.toml` (معيار PEP 621 الحديث) — بديلًا عن setup.py القديم.
المتطلبات الأساسية في `dependencies`، والإضافات في `optional-dependencies`.

### 32. كيف أضيف أمرًا جديدًا إلى GitHydra؟
أنشئ `githydra/src/commands/<name>.py` بأمر Click، وسجّله في
`githydra/__main__.py`، وأضفه للقائمة التفاعلية، واكتب له اختبارات، ووثّقه في
README وUSER_GUIDE وAPI_REFERENCE. التفاصيل في [CONTRIBUTING.md](../CONTRIBUTING.md).

---

## أسئلة الأمان

### 33. وجدت ثغرة أمنية — ماذا أفعل؟
**لا تفتح Issue عامًا.** أرسل تقريرًا خاصًا إلى abodx1234freey@gmail.com أو عبر
[الإبلاغ الخاص في GitHub](https://github.com/Alqudimi/GitHydra/security/advisories/new).
الرد خلال 72 ساعة. التفاصيل في [SECURITY.md](../SECURITY.md).

### 34. هل يمكن أن يفقد GitHydra بياناتي؟
الأوامر المدمّرة (reset، clean، branch delete بالقوة...) تطلب تأكيدًا صريحًا.
ومع ذلك: Git نفسه هو شبكة الأمان النهائية — reflog وstashes يمكنها استرجاع
معظم الأخطاء. راجع `githydra reflog show` بعد أي حادثة.

### 35. هل يخزن GitHydra أي كلمات مرور؟
لا. توكنات GitHub (لأمر cloud) تبقى في إعدادات git القياسية على جهازك، ومفاتيح
API تُقرأ من متغيرات البيئة ولا تُكتب أبدًا في ملفات.
