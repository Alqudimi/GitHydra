# 🔧 حل المشاكل — GitHydra Troubleshooting

دليل شامل لتشخيص كل مشكلة شائعة وحلها خطوة بخطوة.
**القاعدة الأولى:** عند أي مشكلة، شغّل `githydra doctor` أولًا — يكشف معظم
المشاكل فورًا ويعرض جدول PASS/WARN/FAIL.

---

## جدول التشخيص السريع

| الرسالة / العَرَض | السبب الغالب | الحل |
| --- | --- | --- |
| `command not found: githydra` | مجلد سكربتات pip ليس في PATH | استخدم `python -m githydra` أو أضف المجلد إلى PATH |
| `Not a git repository` | لست داخل مستودع | `githydra init` أو انتقل إلى مجلد المشروع |
| `ModuleNotFoundError: No module named 'google'` | إصدار قديم (أصلح في 3.2.0) | `pip install --upgrade githydra` |
| `ModuleNotFoundError: No module named 'flask'` | لوحة الويب غير مثبتة | `pip install githydra[web]` |
| `Please tell me who you are` | هوية git غير مضبوطة | `githydra config set` أو `git config --global user.name/email` |
| `AI service is disabled` | لا يوجد مفتاح GEMINI_API_KEY | عادي — AI اختياري تمامًا، أو اضبط المفتاح |
| `Permission denied (publickey)` | مفتاح SSH مفقود لـ GitHub | استخدم HTTPS remote أو أضف مفتاح SSH |
| `Authentication failed` | توكن منتهٍ/خاطئ | جدد توكن GitHub أو استخدم SSH |
| `nothing to commit` | لا تغييرات مُجهَّزة | `githydra stage add --all` أولًا |
| `error: Your local changes would be overwritten` | تغييرات غير ملتزَمة قبل pull | التزم أو `githydra stash save` ثم pull |

---

## مشاكل التثبيت

### `pip install githydra` يفشل أو بطيء
1. حدّث pip: `python -m pip install --upgrade pip`
2. جرّب: `pip install --user githydra` (إن منعك النظام)
3. على أنظمة Linux حديثة (Ubuntu 23+ / Fedora): لا تستخدم pip النظام — أنشئ بيئة:
   ```bash
   python3 -m venv ~/.venvs/githydra && source ~/.venvs/githydra/bin/activate
   pip install githydra
   ```
4. خلف Proxy؟: `pip install --proxy http://user:pass@proxy:port githydra`

### أمر `githydra` غير موجود بعد التثبيت الناجح
- مجلد `~/.local/bin` (أو ما يعادله) ليس في PATH:
  ```bash
  echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc && source ~/.bashrc
  ```
- أو شغّله مباشرة: `python -m githydra --version`
- على Windows: أعد فتح الطرفية بعد التثبيت، أو تحقق من إضافة مجلد Scripts لـ PATH.

### الإضافات لا تعمل بعد التثبيت
كل إضافة حزمة منفصلة:
```bash
pip install githydra[web]   # لوحة الويب (Flask)
pip install githydra[ai]    # ميزات AI (google-genai)
pip install githydra[dev]   # أدوات التطوير (pytest, ruff...)
```
تحقق بعدها: `githydra doctor` (يعرض حالة الإضافات في الجدول).

---

## مشاكل التشغيل

### 1. رسالة `Not a git repository. Use 'githydra init'...`
لست داخل مستودع Git. الحلول:
- أنشئ مستودعًا: `githydra init`
- أو انتقل إلى مجلد مشروعك: `cd /path/to/project`
- ملاحظة: GitHydra يبحث في المجلدات الأعلى أيضًا، فمن أي مجلد فرعي داخل مشروعك سيعمل.

### 2. فشل الالتزام: `Please tell me who you are`
يحتاج Git اسمك وبريدك قبل أول التزام:
```bash
githydra config set                # عبر الواجهة
# أو مباشرة:
git config --global user.name "اسمك"
git config --global user.email "بريدك@example.com"
```
أمر `githydra doctor` يفحص هذا البند تحديدًا ويعلّمه بـ FAIL أحمر.

### 3. لوحة الويب لا تفتح في المتصفح
- تأكد من التثبيت: `pip install githydra[web]`
- العنوان الصحيح: `http://127.0.0.1:5000` (أو البورت الذي اخترته)
- خادم بعيد؟ اربط بالصريح: `githydra web --host 0.0.0.0 --port 8080` ثم افتح
  `http://SERVER_IP:8080` — وتأكد من جدار الحماية، وفعّل `GITHYDRA_WEB_TOKEN` للتوكن.
- لا يفتح المتصفح تلقائيًا (سيرفر بلا واجهة)؟: أضف `--no-browser`.

### 4. `githydra web` يعطي `ImportError: flask`
الحزمة الأساسية لا تشمل Flask عمدًا (لتبقى خفيفة):
```bash
pip install "githydra[web]"
```

### 5. أوامر AI تظهر `AI service is disabled`
هذا **طبيعي** بدون مفتاح — كل شيء آخر يعمل. لتفعيلها:
```bash
pip install "githydra[ai]"
export GEMINI_API_KEY="مفتاحك"     # احصل عليه من Google AI Studio
```
وتذكر: `doctor` سيعرض "WARN" للإضافة غير المثبتة — تحذير وليس خطأ.

### 6. مخرجات الألوان مشوهة (Windows غالبًا)
- ويندوز 10+: فعّل VT في الطرفية، أو استخدم Windows Terminal.
- `cmd` القديم: `colorama` مثبتة ضمن الحزمة وتحل معظم الحالات تلقائيًا.

### 7. القائمة التفاعلية لا تقبل خيارًا معينًا
الخيارات المقبولة: 0–9 و a–h. أدخل الحرف/الرقم ثم Enter. للخروج: 0.
إن بدا أن خيارًا لا يستجيب، حدّث الحزمة — قبل 3.2.0 كان خيار `h` (القوالب)
لا يمكن الوصول إليه بسبب خطأ في قائمة التحقق (أُصلح).

---

## مشاكل Git نفسها (كيف يساعدك GitHydra في حلها)

### 1. حذفتُ التزامًا بالخطأ (`reset --hard`)
```bash
githydra reflog show     # ابحث عن الالتزام المفقود
git reset --hard HEAD@{n}  # n = رقم العملية من reflog
```

### 2. تغييراتي اختفت بعد `pull`
```bash
githydra stash list      # ربما في stash
githydra reflog show     # أو في reflog
```

### 3. تعارض دمج (merge conflict)
```bash
githydra conflicts list          # الملفات المتعارضة
githydra conflicts show          # عرض التفاصيل
githydra conflicts ours          # قبول نسختك (أو theirs لنسختهم)
githydra conflicts abort         # أو إلغاء الدمج كله
```

### 4. المستودع ثقيل وبطيء
```bash
githydra repair gc             # جمع القمامة
githydra repair prune          # حذف الكائنات غير المستخدمة
githydra doctor                # يكشف الملفات المتتبَّعة الأكبر من 10MB
```
إن ظهرت ملفات ضخمة في doctor: انقلها خارج التتبّع (أو إلى Git LFS) وأزلها من الفهرس.

### 5. أرسلت تغييرات ثم ندمت قبل المشاركة
```bash
githydra status
githydra reset                # أمر إرشادي آمن
```

---

## جمع معلومات للإبلاغ عن خطأ

عند فتح [Issue](https://github.com/Alqudimi/GitHydra/issues) أرفق:

1. **مخرجات كاملة** لـ:
   ```bash
   githydra --version
   githydra doctor
   python --version
   git --version
   ```
2. **الأمر الذي فشل** ورسالة الخطأ كاملة.
3. **نظام التشغيل** (Windows/macOS/Linux + الإصدار).
4. **الملف اللوجي** المناسب: `~/.githydra/logs/githydra_YYYYMMDD.log`
   (خذ مقطع اليوم، وتجنّب نشر أي توكنات).

## مشكلة غير مذكورة هنا؟

- راجع [الأسئلة الشائعة](FAQ_AR.md) — 35 سؤالًا شاملًا.
- راجع [مرجع الأوامر](API_REFERENCE_AR.md) للتحقق من صيغة الأمر.
- أو افتح Issue وصفيًا بالخطوات.
