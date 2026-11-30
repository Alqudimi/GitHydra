# ⚡ البطاقة السريعة — GitHydra Cheatsheet

كل أوامر GitHydra في ورقة واحدة — للطباعة والحفظ.
`[ ]` = اختياري، `<>` = مطلوب منك.

---

## البداية

```bash
pip install githydra          # التثبيت
githydra --version            # الإصدار
githydra doctor               # فحص صحة شامل (ابدأ هنا!)
githydra interactive           # القائمة التفاعلية الكاملة
githydra --help               # كل الأوامر
githydra <command> --help     # مساعدة أمر محدد
```

## المستودع

```bash
githydra init [path] [--bare]       # مستودع جديد
githydra status [-s]                # حالة شاملة/مختصرة
githydra sync clone <url> [--depth 1]
githydra repair info                # معلومات المستودع
githydra repair fsck                # فحص السلامة
githydra repair gc [--aggressive]   # جمع القمامة
githydra repair prune                # تنظيف الكائنات
githydra repair index                # إصلاح الفهرس
```

## التجهيز والالتزام

```bash
githydra stage add --interactive    # تجهيز تفاعلي انتقائي
githydra stage add --all            # تجهيز كل شيء
githydra stage remove --all          # إلغاء التجهيز
githydra stage diff                 # فروق المُجهَّز
githydra commit -m "feat: وصف"      # التزام
githydra commit --amend -m "..."    # تعديل آخر التزام
githydra commit -a -m "..."         # تجهيز + التزام معًا
githydra notes add                   # ملاحظة على التزام
```

## التاريخ

```bash
githydra log [--graph] [--limit 20]
githydra reflog show                # سجل المراجع (الإنقاذ!)
githydra blame <file>               # من كتب كل سطر
githydra compare branches <a> <b>
githydra compare with-remote
```

## الفروع

```bash
githydra branch list [-a]                   # عرض
githydra branch create <name> [--checkout]  # إنشاء
githydra branch switch <name>               # تبديل
githydra branch delete <name> [-f]          # حذف
githydra branch merge <name> [--no-ff]      # دمج
```

## البعيد والمزامنة

```bash
githydra remote list -v
githydra remote add <name> <url>
githydra sync push [--set-upstream]
githydra sync pull [--rebase]
githydra sync fetch
```

## العمليات المتقدمة

```bash
githydra stash save [-m "وصف"]      # حفظ مؤقت
githydra stash list                 # العرض
githydra stash apply                # الاسترجاع
githydra tag create v1.0.0          # وسم
githydra tag list
githydra reset                      # استرجاع تفاعلي آمن
githydra revert <commit>            # التزام معاكس
githydra cherry-pick <commit>
githydra rebase start/continue/abort
githydra conflicts list/show/ours/theirs/abort
```

## الوحدات الفرعية وأشجار العمل

```bash
githydra submodule add <url> [path]
githydra submodule update / status / sync / deinit / foreach
githydra worktree add <path> [branch]
githydra worktree list / remove / prune / lock / unlock / move
```

## التنقيح

```bash
githydra bisect start
githydra bisect good [commit]
githydra bisect bad [commit]
githydra bisect reset
```

## الرقع والباقات

```bash
githydra patch create / apply / format
githydra bundle create <file> / verify <file>
githydra archive [--format zip|tar|tar.gz]
githydra clean [-f]                  # حذف غير المتتبَّع
```

## الإحصاءات والتحليلات

```bash
githydra stats overview              # نظرة عامة
githydra stats contributors          # المساهمون
githydra stats activity              # النشاط
githydra stats files                 # الملفات
githydra stats languages             # اللغات
githydra analytics                   # تقارير أسبوعية وتحليل فريق وبصيرة كود
```

## 🆕 الصحة والإنتاجية (جديد 3.2.0)

```bash
githydra doctor                      # فحص شامل: git + مستودع + إضافات
githydra changelog generate          # CHANGELOG.md مجمّع حسب نوع الالتزام
githydra changelog generate --all    # كل التاريخ
githydra changelog generate -o <file> -l <limit>
githydra ignore list                 # عرض .gitignore
githydra ignore add "*.log" build/  # إضافة (بدون تكرار)
githydra ignore remove "*.log"       # حذف
githydra ignore template             # عرض القوالب الجاهزة
githydra ignore template python      # تطبيق قالب (python/node/java/vscode/
                                     #   jetbrains/macos/windows/linux)
```

## الإعدادات

```bash
githydra config list / set
githydra alias add <name> <command>
githydra alias list
```

## المشاريع والفرق والسحابة

```bash
githydra project init / issues / milestone-create / board
githydra team contributors / activity / pr-list / review / workflow
githydra cloud connect-github / repos / sync / backup / issues / releases
githydra template list / add / create / export / import
```

## الويب والذكاء الاصطناعي

```bash
pip install githydra[web] && githydra web [--port 5000] [--host 127.0.0.1] [--no-browser]
pip install githydra[ai]  && export GEMINI_API_KEY=...
githydra ai generate-commit          # اقتراح رسالة التزام
githydra ai review-code              # مراجعة جودة
githydra ai detect-bugs              # كشف أخطاء
```

---

## متغيرات البيئة

| المتغير | الوظيفة |
| --- | --- |
| `GEMINI_API_KEY` | تفعيل ميزات AI (اختياري تمامًا) |
| `GEMINI_MODEL` | تغيير نموذج Gemini (افتراضي gemini-1.5-flash) |
| `GITHYDRA_WEB_TOKEN` | فرض مصادقة كل طلبات `/api/*` في لوحة الويب |

## مسارات مهمة

| المسار | المحتوى |
| --- | --- |
| `~/.githydra/logs/` | سجلات يومية بكل العمليات |
| `~/.githydra/` | الإعدادات والأسماء المستعارة |
| `CHANGELOG.md` | سجل التغييرات (مولّد أو يدوي) |
