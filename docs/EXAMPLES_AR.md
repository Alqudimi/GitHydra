# 🧪 أمثلة عملية — GitHydra Examples

وصفات واقعية جاهزة للنسخ، من المبتدئ إلى المتقدم. كل وصفة مكتملة بنفسها.

---

## المستوى 1: مبتدئ

### مثال 1: إنشاء أول مشروع Git في حياتك

```bash
# 1. مجلد المشروع
mkdir first-project && cd first-project

# 2. مستودع + حماية أساسية
githydra init
githydra ignore template python    # ملف .gitignore جاهز

# 3. التحقق من كل شيء
githydra doctor
# ✅ مطلوب: Repository وuser.name وuser.email = PASS
# (إن فشلا: githydra config set ثم اضبط الاسم والبريد)

# 4. أول ملف
echo "print('مرحباً')" > app.py

# 5. تجهيز + التزام
githydra stage add --all
githydra commit -m "feat: أول ملف في مشروعي"

# 6. عرض التاريخ
githydra log
```

### مثال 2: الاستكشاف بلا خوف (القائمة التفاعلية)

```bash
githydra interactive
# جرّب: 1 = عمليات المستودع، 2 = الملفات، 3 = الالتزامات...
# كل خيار يطبع الأمر المكافئ — هكذا تتعلم Git أثناء الاستخدام
```

### مثال 3: ماذا يحدث في مستودع موجود؟

```bash
cd my-existing-project
githydra status       # ماذا تغيّر؟
githydra doctor      # هل هناك مشاكل؟ (ملفات كبيرة؟ هوية؟ remote؟)
githydra stats overview   # معلومات عامة عن المشروع
```

---

## المستوى 2: يوم عمل نموذجي

### مثال 4: صباح المبرمج — روتين البداية

```bash
cd my-project
githydra sync pull          # آخر التحديثات
githydra branch create feature-login --checkout   # فرع المهمة
githydra status             # نقطة البداية نظيفة؟
```

### مثال 5: الظهر — إنهاء المهمة

```bash
# ... بعد ساعات من البرمجة ...
githydra status                    # ماذا أنجزت؟
githydra stage add --interactive   # تجهيز انتقائي ملفًا ملفًا
githydra commit -m "feat: add login form validation"
githydra sync push
```

### مثال 6: المساء — قبل الإغلاق

```bash
githydra status
# لم تنتهِ؟ احفظ وضعك الحالي:
githydra stash save -m "WIP: login half done"
githydra sync push    # ارفع ما التزمت به فقط
```

### مثال 7: استرجاع وضع يوم أمس

```bash
githydra stash list         # ماذا عندي محفوظ؟
githydra stash apply        # استرجاع
```

---

## المستوى 3: سير عمل الفروع (Feature Workflow)

### مثال 8: ميزة كاملة من البداية للدمج

```bash
githydra sync pull
githydra branch create feature-search --checkout

# ... العمل: تعديلات كثيرة على مدى أيام ...

githydra stage add --all
githydra commit -m "feat: add search with fuzzy matching"
githydra sync push

# الدمج:
githydra branch switch main
githydra sync pull
githydra branch merge feature-search
githydra branch delete feature-search
githydra sync push
```

### مثال 9: تعارض دمج — الحل بهدوء

```bash
githydra branch merge feature-x
# Conflict!

githydra conflicts list    # أي الملفات متعارضة؟
githydra conflicts show    # تفاصيل كل تعارض

# الحل كله من طرفك:
githydra conflicts ours
# أو من طرفهم:
githydra conflicts theirs
# أو يدويًا: حرّر الملفات ثم:
githydra stage add --all
githydra commit -m "feat: merge feature-x resolving conflicts"

# التراجع عن كل شيء:
# githydra conflicts abort
```

---

## المستوى 4: الإصدارات والنشر

### مثال 10: إصدار نسخة جديدة بمستند كامل

```bash
# 1. كل شيء ملتزم؟
githydra status

# 2. سجل تغييرات مجمّع تلقائيًا:
githydra changelog generate
# (يقرأ رسائل feat:/fix:/... ويولّد CHANGELOG.md مرتبًا)

# 3. وسم الإصدار:
githydra tag create v1.2.0

# 4. رفع الكود والوسم معًا:
githydra sync push
```

### مثال 11: إعداد مشروع احترافي من الصفر

```bash
mkdir saas-app && cd saas-app
githydra init
githydra ignore template python    # أساسيات Python
githydra ignore template vscode      # + إعدادات المحرر
githydra ignore template macos       # + ملفات macOS
githydra ignore add ".env.local" "logs/"   # + خصوصيات مشروعك
githydra ignore list                 # مراجعة نهائية

githydra doctor   # ✅ كل شيء PASS؟
```

---

## المستوى 5: الفرق والمشاريع

### مثال 12: فحص فريق كامل قبل الاجتماع

```bash
githydra stats contributors     # من أنجز ماذا؟
githydra stats activity          # متى كان النشاط؟
githydra analytics               # تقرير أسبوعي شامل
```

### مثال 13: لوحة مشروع

```bash
githydra project init
githydra project issue-create
githydra project milestone-create
githydra project issues          # ما المفتوح؟
githydra project board           # عرض اللوحة
```

### مثال 14: استعادة كارثة

```bash
# حذفتُ التزامًا مهمًا بالخطأ!
githydra reflog show     # سجل كل حركة لـ HEAD
# لاحقت: "a1b2c3d HEAD@{3}: commit: أهم التزام"
git reset --hard a1b2c3d    # استعادة (توثيق توثيق توثيق)

# أو من الواجهة:
githydra reset
```

### مثال 15: التكامل مع GitHub

```bash
githydra cloud connect-github     # ربط حسابك
githydra cloud repos              # مستودعاتك
githydra cloud backup             # نسخة احتياطية
githydra cloud releases           # الإصدارات
```

---

## المستوى 6: الأتمتة والسكربتات

### مثال 16: فحص صحة دوري في CI/CD

```yaml
# في GitHub Actions أو أي CI:
- name: Git repo health check
  run: |
    pip install githydra
    githydra doctor || (echo "::error::Repository health check failed" && exit 1)
```

`doctor` يعيد رمز خروج 1 عند وجود فشل — مثالي للأتمتة.

### مثال 17: توليد CHANGELOG في every release

```bash
# قبل كل إصدار:
githydra changelog generate --output CHANGELOG.md
githydra stage add --all
githydra commit -m "docs: update changelog for release"
```

### مثال 18: قراءة حالة المستودع في سكربت

```bash
#!/bin/bash
if githydra status -s | grep -q "^??"; then
    echo "توجد ملفات غير متتبَّعة!"
    githydra ignore list
fi
```

---

## عادات ذهبية (خلاصة كل الأمثلة)

1. **ابدأ يومك بـ `doctor` + `pull`، واختمه بـ `status` + `push`.**
2. **فرع لكل ميزة**، والدمج بعد اكتمالها.
3. **رسائل التزام بمعيار Conventional Commits** — كي يستفيد `changelog generate`.
4. **`.gitignore` من اليوم الأول** — `ignore template` يوفر دقائقك الأولى.
5. **قبل أي أمر مدمر: `status` ثم `stash save`** — شبكة الأمان.
6. **`reflog show` هو آلة الزمن** — لا شيء يضيع فعلًا.

---

روابط ذات صلة:
- [البطاقة السريعة](CHEATSHEET_AR.md) — كل الأوامر
- [مرجع الأوامر الكامل](API_REFERENCE_AR.md)
- [حل المشاكل](TROUBLESHOOTING_AR.md)
- [الأسئلة الشائعة](FAQ_AR.md)
