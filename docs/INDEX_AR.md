# 🗺️ خريطة التوثيق — GitHydra Documentation Index

**الإصدار الحالي:** 3.2.0 | **الترخيص:** MIT | **المطور:** Abdulaziz Mohammed Alqudimi (abodx1234freey@gmail.com)

هذه الصفحة هي نقطة البداية لكل توثيق GitHydra. اختر الدليل المناسب لاحتياجك.

## ابدأ من هنا / Getting Oriented

| أنت... | ابدأ بهذا الدليل |
| --- | --- |
| مستخدم جديد تمامًا | [QUICKSTART.md](../QUICKSTART.md) ثم [USER_GUIDE_AR.md](USER_GUIDE_AR.md) |
| تريد التثبيت فقط | [INSTALLATION_AR.md](INSTALLATION_AR.md) |
| مستخدم يومي يريد مرجعًا سريعًا | [CHEATSHEET_AR.md](CHEATSHEET_AR.md) |
| واجهت مشكلة | [TROUBLESHOOTING_AR.md](TROUBLESHOOTING_AR.md) |
| لديك سؤال | [FAQ_AR.md](FAQ_AR.md) |
| مطور تريد المساهمة | [DEVELOPER_GUIDE_AR.md](DEVELOPER_GUIDE_AR.md) + [CONTRIBUTING_AR.md](CONTRIBUTING_AR.md) |
| نموذج ذكاء اصطناعي (ChatGPT/DeepSeek...) | [llms.txt](../llms.txt) في جذر المستودع |

## الوثائق بالتفصيل

### 1. البداية والتثبيت
- **[QUICKSTART.md](../QUICKSTART.md)** — أول ٥ دقائق مع GitHydra (ثنائي اللغة).
- **[INSTALLATION_AR.md](INSTALLATION_AR.md)** — تثبيت مفصّل: pip، المصدر، venv، الإضافات `[web]` و`[ai]`، كل أنظمة التشغيل.

### 2. الاستخدام اليومي
- **[USER_GUIDE_AR.md](USER_GUIDE_AR.md)** — دليل المستخدم الشامل لكل مجموعة أوامر.
- **[API_REFERENCE_AR.md](API_REFERENCE_AR.md)** — مرجع كامل لكل أمر وكل خيار.
- **[CHEATSHEET_AR.md](CHEATSHEET_AR.md)** — ورقة سريعة للطباعة بكل الأوامر.
- **[EXAMPLES_AR.md](EXAMPLES_AR.md)** — وصفات عملية جاهزة للنسخ (مستوى: مبتدئ/متوسط/متقدم).

### 3. المشاكل والأسئلة
- **[FAQ_AR.md](FAQ_AR.md)** — أكثر من 30 سؤالًا شائعًا بأجوبة مفصلة.
- **[TROUBLESHOOTING_AR.md](TROUBLESHOOTING_AR.md)** — تشخيص خطوة بخطوة لكل رسالة خطأ.

### 4. الميزات المتقدمة
- **[WEB_DASHBOARD_AR.md](WEB_DASHBOARD_AR.md)** — لوحة الويب المحلية وأمانها.
- **[AI_FEATURES_AR.md](AI_FEATURES_AR.md)** — ميزات الذكاء الاصطناعي (إعداد Gemini، الاستخدام، الخصوصية).
- **[PROJECT_MANAGEMENT_AR.md](PROJECT_MANAGEMENT_AR.md)** — إدارة القضايا والمعالم واللوحات.
- **[TEAM_COLLABORATION_AR.md](TEAM_COLLABORATION_AR.md)** — سير العمل الجماعي والمراجعات.
- **[CLOUD_INTEGRATION_AR.md](CLOUD_INTEGRATION_AR.md)** — ربط GitHub (المصادقة، النسخ الاحتياطي، الإصدارات).
- **[TEMPLATES.md](TEMPLATES.md)** — قوالب إنشاء المشاريع (Python، JS، PHP...).

### 5. للمطورين والمساهمين
- **[DEVELOPER_GUIDE_AR.md](DEVELOPER_GUIDE_AR.md)** — بنية الكود، الاختبارات، التغليف.
- **[CONTRIBUTING_AR.md](CONTRIBUTING_AR.md)** — كيف تساهم (خطوات مفصلة).
- **[CONTRIBUTING.md](../CONTRIBUTING.md)** — نسخة إنجليزية مختصرة.
- **[SECURITY.md](../SECURITY.md)** — سياسة الأمان والإبلاغ عن الثغرات (خاص، ليس Issue عام).
- **[CODE_OF_CONDUCT.md](../CODE_OF_CONDUCT.md)** — ميثاق السلوك.
- **[CHANGELOG.md](../CHANGELOG.md)** — سجل التغييرات الكامل.

### 6. للنماذج اللغوية والأنظمة الآلية
- **[llms.txt](../llms.txt)** — ملف تعريف كامل بصيغة نصية مبسطة مخصصة لنماذج الذكاء
  الاصطناعي (ChatGPT، DeepSeek، Claude، Gemini...) تشرح كل شيء عن المشروع: الأوامر،
  البنية، متغيرات البيئة، الاختبارات، وعناصر التوصية.

## الملفات المهمة في جذر المستودع

| الملف | الغرض |
| --- | --- |
| `README.md` | نظرة عامة ثنائية اللغة مع كل الشروحات السريعة |
| `QUICKSTART.md` | البداية السريعة |
| `CHANGELOG.md` | سجل التغييرات (يمكن توليده بأمر `githydra changelog generate`) |
| `SECURITY.md` | سياسة الأمان |
| `CONTRIBUTING.md` | دليل المساهمة (EN) |
| `CODE_OF_CONDUCT.md` | ميثاق السلوك |
| `llms.txt` | تعريف المشروع لنماذج الذكاء الاصطناعي |
| `pyproject.toml` | تعريف الحزمة الحديث (PEP 621) |
| `.github/workflows/ci.yml` | فحوصات الجودة الآلية (lint + اختبارات + بناء) |
| `.github/workflows/python-publish.yml` | النشر الآلي إلى PyPI عند دفع وسم إصدار |

## مسار التعلم المقترح

1. ثبّت: `pip install githydra` ← [دليل التثبيت](INSTALLATION_AR.md)
2. تحقق: `githydra doctor`
3. جوّل: `githydra interactive`
4. اعمل: `status` → `stage add --all` → `commit -m` → `sync push`
5. تعمّق: [دليل المستخدم](USER_GUIDE_AR.md) ثم [الأمثلة](EXAMPLES_AR.md)
6. ساهم: [دليل المطور](DEVELOPER_GUIDE_AR.md)

## تحتاج مساعدة؟

- افتح Issue: https://github.com/Alqudimi/GitHydra/issues
- بريد المطور: abodx1234freey@gmail.com
- قبل الإبلاغ عن خطأ شغّل `githydra doctor` وأرفق مخرجاته.
