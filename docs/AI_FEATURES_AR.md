# 🤖 دليل ميزات الذكاء الاصطناعي — GitHydra AI Features

GitHydra يوفر ميزات ذكاء اصطناعي **اختيارية تمامًا**: توليد رسائل التزام، مراجعة
الكود، وكشف الأخطاء — مدعومة بنماذج Google Gemini.

## الفلسفة: الذكاء الاصطناعي اختياري 100%

- الحزمة الأساسية تعمل **دون أي مفتاح API ودون أي حزمة AI** — هذا أحد مبادئ
  التصميم (وكان عطلًا حرجًا قبل 3.2.0 إذ كان غياب حزمة AI يوقف الأداة كلها!).
- لا شيء يُرسل لأي مكان إلا إذا طلبت أنت ذلك صراحة بأمر AI.
- بلا مفتاح، أوامر AI تظهر رسالة توضيحية لطيفة وتخرج بأمان.

## التثبيت والإعداد

### 1. ثبّت الإضافة

```bash
pip install "githydra[ai]"     # يثبت google-genai
```

> ملاحظة تاريخية: قبل 3.2.0 كانت الحزمة تعلن `google-generativeai` بينما الكود
> يستورد `from google import genai` (وهي من حزمة `google-genai` المختلفة) —
> أي أن التكامل لم يكن سيعمل أصلًا. صُحّح في 3.2.0.

### 2. احصل على مفتاح Gemini

1. افتح Google AI Studio: https://aistudio.google.com/apikey
2. أنشئ مفتاح API (مجاني للاستخدام الخفيف).
3. صدّره كمتغير بيئة:

```bash
export GEMINI_API_KEY="مفتاحك-هنا"          # Linux/macOS
setx GEMINI_API_KEY "مفتاحك-هنا"             # Windows (ثم أعد فتح الطرفية)
```

### 3. تحقق

```bash
githydra doctor    # صف "Extra: AI (google-genai)" يجب أن يكون PASS
```

## الميزات

### 1. توليد رسالة التزام

يقرأ تغييراتك المُجهَّزة ويقترح رسالة بصيغة Conventional Commits:

```bash
githydra stage add --all
githydra ai generate-commit
# مثال مخرجات: "feat: add export command with csv support"
```

تلميح: راجع الرسالة قبل الاعتماد — الأتمتة تقترح وأنت تقرر.

### 2. مراجعة الكود

```bash
githydra ai review-code
```

تقييم للجودة، أخطاء محتملة، اقتراحات تحسين، ونقاط أمنية.

### 3. كشف الأخطاء

```bash
githydra ai detect-bugs
```

قائمة أخطاء محتملة مع مستوى الخطورة (عالٍ/متوسط/منخفض).

### عبر لوحة الويب

```bash
githydra web    # ثم صفحة /ai-tools
# أو API:
curl -X POST http://127.0.0.1:5000/api/ai/commit-message
```

## الإعدادات

| المتغير | الافتراضي | الوظيفة |
| --- | --- | --- |
| `GEMINI_API_KEY` | (غير مضبوط = AI معطل) | تفعيل الميزات |
| `GEMINI_MODEL` | `gemini-1.5-flash` | اختيار نموذج آخر |

## الخصوصية بالتفصيل

| ما يُرسل | متى | إلى أين |
| --- | --- | --- |
| محتوى diff المُجهَّز (حتى 2000 حرف) | أمر `ai generate-commit` فقط | Google Gemini API |
| الكود تلتمراجعه (حتى 3000 حرف) | أمر `ai review-code` فقط | Google Gemini API |
| الكود المفحوص (حتى 3000 حرف) | أمر `ai detect-bugs` فقط | Google Gemini API |
| **أي شيء آخر** | **لا شيء يُرسل إطلاقًا** | — |

- سجلات GitHydra المحلية في `~/.githydra/logs/` **لا تحتوي على مفتاحك**.
- المفتاح يُقرأ من متغير البيئة فقط ولا يُكتب في أي ملف.
- ميزات Git الأساسية كلها تعمل بلا مفتاح وبلا إنترنت.

## بيان JSON للنماذج (للتكامل الآلي)

أوامر AI قابلة للبرمجة عبر API المحلي للوحة الويب (انظر
[دليل لوحة الويب](WEB_DASHBOARD_AR.md)):

```json
// POST /api/ai/review-code  {"code": "def add(a, b): return a+b"}
// الاستجابة:
{
  "success": true,
  "data": {
    "review": "The function is clean. Consider type hints...",
    "score": 7
  }
}
```

## حل المشاكل

| المشكلة | الحل |
| --- | --- |
| `AI service is disabled` | طبيعي بلا مفتاح؛ أو صدّر `GEMINI_API_KEY` |
| doctor يعطي WARN للإضافة | `pip install "githydra[ai]"` |
| خطأ 401/403 من Gemini | تحقق من صلاحية المفتاح في AI Studio |
| خطأ مهلة | مشكلة شبكة؛ أعد المحاولة |
| النتائج ضعيفة | جرّب `GEMINI_MODEL=gemini-1.5-pro` |

المزيد: [دليل حل المشاكل](TROUBLESHOOTING_AR.md)
