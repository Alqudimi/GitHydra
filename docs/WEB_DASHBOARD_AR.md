# 🌐 دليل لوحة الويب — GitHydra Web Dashboard

لوحة تحكم محلية تعمل في متصفحك وتعرض مستودعك بيانياً: الحالة، الفروع،
الالتزامات، التجهيز، الـ Stashes، الـ Remotes، والوسوم — مع واجهة عربية/إنجليزية
التصميم وعمليات بنقرة واحدة.

---

## التثبيت والتشغيل

لوحة الويب **إضافة اختيارية** — الحزمة الأساسية تبقى خفيفة بدونها:

```bash
pip install "githydra[web]"        # أو: pip install githydra[web,ai]
githydra web                        # http://127.0.0.1:5000
```

الخيارات الكاملة:

```bash
githydra web --port 8080               # تغيير البورت
githydra web --no-browser              # عدم فتح المتصفح تلقائيًا (سيرفرات)
githydra web --host 0.0.0.0            # السماح بالوصول من الشبكة (حذر!)
githydra web --debug                   # وضع التصحيح (تطوير فقط!)
```

> **ملاحظة:** قبل الإصدار 3.2.0 كان أمر `web` معطوبًا تمامًا عند التثبيت من
> PyPI (لوحة الويب لم تكن تُشحن مع الحزمة) — أُصلح في 3.2.0 بنقلها داخل
> حزمة `githydra.web`.

## الصفحات

| الصفحة | الرابط | المحتوى |
| --- | --- | --- |
| لوحة المعلومات | `/` | ملخص المستودع الحي |
| الفروع | `/branches` | عرض/إنشاء/تبديل/حذف الفروع |
| الالتزامات | `/commits` | تاريخ الالتزامات بترقيم |
| التجهيز | `/stage` | الملفات المُجهَّزة/المعدلة/غير المتتبَّعة + عمليات |
| Stash | `/stash` | عرض وحفظ واسترجاع |
| Remotes | `/remotes` | المستودعات البعيدة وروابطها |
| الوسوم | `/tags` | الوسوم والالتزامات المقابلة |
| التحليلات | `/analytics` | رسوم النشاط والمساهمين |
| أدوات AI | `/ai-tools` | توليد رسائل التزام/مراجعة كود (تحتاج إضافة `[ai]`) |
| الإعدادات | `/settings` | معلومات المستودع |

## واجهة API (JSON)

كل عمليات اللوحة متاحة كـ API محلي — مفيدة للسكربتات:

| النقطة | الطريقة | الوظيفة |
| --- | --- | --- |
| `/api/git/status` | GET | الحالة الحالية (فرع، مُجهَّز، معدل، غير متتبَّع) |
| `/api/git/branches` | GET | قائمة الفروع |
| `/api/git/branches/create` | POST | إنشاء فرع `{"name": "...", "checkout": false}` |
| `/api/git/branches/switch` | POST | تبديل فرع `{"name": "..."}` |
| `/api/git/branches/delete` | POST | حذف فرع `{"name": "..."}` |
| `/api/git/commits?limit=20` | GET | آخر الالتزامات |
| `/api/git/commit` | POST | التزام `{"message": "..."}` |
| `/api/git/stage/files` | GET | ملفات التجهيز |
| `/api/git/stage/add` | POST | تجهيز `{"files": [...]}` أو كل شيء `{}` |
| `/api/git/stage/reset` | POST | إلغاء تجهيز `{"files": [...]}` أو `{}` |
| `/api/git/stash` | GET | قائمة الـ Stashes |
| `/api/git/stash/save` | POST | حفظ `{"message": "..."}` |
| `/api/git/remotes` | GET | قائمة الـ Remotes |
| `/api/git/tags` | GET | قائمة الوسوم |
| `/api/analytics/...` | GET | بيانات التحليلات |
| `/api/ai/commit-message` | POST | توليد رسالة التزام (إضافة `[ai]`) |
| `/api/ai/review-code` | POST | مراجعة كود |
| `/api/ai/detect-bugs` | POST | كشف أخطاء |

مثال:

```bash
curl http://127.0.0.1:5000/api/git/status
curl -X POST http://127.0.0.1:5000/api/git/branches/create \
     -H "Content-Type: application/json" \
     -d '{"name": "feature-web"}'
```

## 🔒 الأمان (اقرأ هذا)

لوحة الويب تتحكم في مستودعك، لذلك صُممت افتراضياتها للأمان:

1. **الربط على 127.0.0.1 فقط** — لا يمكن لأي جهاز آخر على الشبكة الوصول إليها
   إلا إذا اخترت صراحة `--host 0.0.0.0`.
2. **وضع التصحيح مغلق افتراضيًا** — فلا يحتوي الاستجابة على Werkzeug debugger
   الذي يسمح بتنفيذ أوامر من النظام.
3. **مصادقة اختيارية بالتوكن** — فعّلها عند أي وصول عبر الشبكة:

```bash
export GITHYDRA_WEB_TOKEN="توكن-سري-طويل"
githydra web --host 0.0.0.0
# الآن كل طلب API يحتاج التوكن:
curl -H "X-GitHydra-Token: توكن-سري-طويل" http://SERVER:5000/api/git/status
# أو: http://SERVER:5000/api/git/status?token=توكن-سري-طويل
```

بدون توكن صحيح: رسالة `401 Unauthorized`. الصفحات تبقى مفتوحة (لا تعرض
بيانات حساسة) ويمكن استخدامها للعرض.

### قواعد عملية

- استخدام شخصي على جهازك؟ `githydra web` كفاية.
- عرض لشبكة منزلية/عمل موثوقة؟ فعّل التوكن.
- عرض على الإنترنت؟ لا تفعل — استخدم SSH/GitHub بدلًا من ذلك.

## حل المشاكل

- **`ImportError: flask`** → `pip install "githydra[web]"`
- **البورت مشغول** → `githydra web --port 8080`
- **صفحة لا تستجيب خارج الجهاز** → فعلت `--host 0.0.0.0`؟ افحص جدار الحماية
  (`sudo ufw allow 5000` مثلًا) ثم فعّل التوكن.
- المزيد: [دليل حل المشاكل](TROUBLESHOOTING_AR.md)
