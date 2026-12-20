# دُكّان — DOKKAN

متجر ألعاب ومشاريع جمال أيمن. صفحات ثابتة، بدون أي مكتبة خارجية.

- `data/games/<slug>.json` — ملف بيانات لكل لعبة (الاسم، الوصف، التصنيف، اللينك، الغلاف، التقييم، الحجم، وقت اللعب، APK لو موجود).
- `data/projects/<slug>.json` — ملف لكل مشروع تاني.
- `data/site.json` — اسم المتجر والشعار واللينك.
- `python3 make_data.py` — يعيد كتابة ملفات البيانات من المصدر (للمرجع).
- `python3 covers.py` — يبني الأغلفة من الصور في `shots/`.
- `python3 build.py` — يبني كل صفحات HTML و`en/` و`sitemap.xml` و`robots.txt`.

عشان تضيف لعبة: حط ملف JSON في `data/games/`، غلاف في `covers/<slug>.webp`، وشغّل `python3 build.py`.

© جمال أيمن ٢٠٢٦
