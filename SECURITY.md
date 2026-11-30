# Security Policy / سياسة الأمان

## Supported Versions / الإصدارات المدعومة

| Version | Supported          |
| ------- | ------------------ |
| 3.2.x   | ✅ Yes / نعم        |
| < 3.2   | ❌ No / لا          |

We fix security issues only in the latest release.
نُصلح مشاكل الأمان في الإصدار الأخير فقط.

## Reporting a Vulnerability / الإبلاغ عن ثغرة

**Please do not open a public GitHub issue for security problems.**

If you discover a security vulnerability in GitHydra, report it privately:

- **Email:** abodx1234freey@gmail.com
- **Or use GitHub's private vulnerability reporting:**
  [Report a vulnerability](https://github.com/Alqudimi/GitHydra/security/advisories/new)

يرجى عدم فتح Issue عام لمشاكل الأمان. إذا اكتشفت ثغرة أمنية في GitHydra أبلغ عنها
بشكل خاص عبر البريد أعلاه أو عبر الإبلاغ الخاص في GitHub.

You will receive a response within 72 hours. Please include:

1. The affected version (`githydra --version`)
2. Steps to reproduce the issue
3. The potential impact

سوف نرد خلال 72 ساعة. يرجى إرفاق: الإصدار المتأثر، خطوات إعادة إنتاج المشكلة، والأثر المحتمل.

## Security Design Notes / ملاحظات أمنية في التصميم

- The web dashboard binds to **127.0.0.1 only** by default; debug mode is
  **off** by default. Exposing it to a network requires an explicit `--host 0.0.0.0`
  and is done at your own risk.
- Setting the `GITHYDRA_WEB_TOKEN` environment variable forces every `/api/*`
  request to authenticate with that token.
- GitHydra never sends your repository data anywhere. AI features are optional
  (`pip install githydra[ai]` + `GEMINI_API_KEY`) and only run when you
  explicitly call them.
- We recommend never committing secrets; the built-in `.gitignore` templates
  (`githydra ignore template python`) already exclude `.env` files.
