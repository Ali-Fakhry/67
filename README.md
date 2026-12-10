# علي فخري — موقع الأعمال والأنظمة الذكية ومساعد AI (AX Smart)

حزمة متكاملة خاصة بـ **علي فخري** (مدير شركة **AX Smart**)، تجمع بين واجهة الموقع الرئيسية (بالعربية `RTL` والإنجليزية `LTR` مع 4 مظاهر، وقسم الأسعار والمقايسات التفاعلي المكون من 51 بنداً، وحاسبة المقايسة الفورية، ووضع الفني/الإدارة)، وخادم `FastAPI` لربط المساعد الذكي بـ **Groq** أو **Gemini** بأمان عبر متغيرات البيئة.

## محتويات الحزمة

- `index.html` و `style.css` و `script.js`: واجهة الموقع الكاملة ودعم اللغتين وحاسبة المقايسات ووضع الفني/الإدارة.
- ملفات الهوية البصرية والشعارات في المسار الرئيسي مباشرةً (`ali-fakhry-portrait.png`، `ax-emblem.png`، `ax-smart-logo.png`).
- `ai_backend_server.py`: خادم `FastAPI` لنقاط النهاية `/health` و `/api/chat` مع دعم مزودي `groq` و `gemini`.
- `requirements.txt`: حزم Python المطلوبة.
- `test_ai_backend.py`: سكريبت اختبار للتحقق من `/health` و `/api/chat`.

## خطوات الرفع على GitHub

1. فك ضغط ملف `Ali-Fakhry-Complete-GitHub-Bundle.zip` داخل مجلد على جهازك.
2. افتح الطرفية (Terminal) داخل المجلد ونفّذ:

```bash
git init
git branch -M main
git add .
git commit -m "Initial commit: Ali Fakhry portfolio, pricing calculator & AI backend"
```

3. أنشئ مستودعاً جديداً (Repository) على حسابك في GitHub (يمكن جعله **Private** أو **Public**)، ثم ارفع الكود:

```bash
git remote add origin https://github.com/YOUR_GITHUB_USERNAME/YOUR_REPO_NAME.git
git push -u origin main
```

## تشغيل الخادم الخلفي واختباره

```bash
pip install -r requirements.txt
export GROQ_API_KEY="your_groq_key"
export GEMINI_API_KEY="your_gemini_key"
python ai_backend_server.py
```

اختبار الخادم:

```bash
python test_ai_backend.py --base-url "http://127.0.0.1:8000"
```

> **تنبيه أمني:** لا ترفع أي ملف `.env` أو مفاتيح `API_KEY` داخل الكود؛ استخدم متغيرات البيئة فقط على خادم التشغيل أو منصة الاستضافة.
