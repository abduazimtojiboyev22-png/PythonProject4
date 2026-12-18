# Navro‘z to‘yxonasi bron tizimi

Python standart kutubxonasi va SQLite bilan ishlaydigan to‘yxona boshqaruv paneli.

## Ishga tushirish

Python 3.10 yoki yangiroq bo‘lishi kerak. Qo‘shimcha paket talab qilinmaydi.

```bash
python main.py
```

Brauzerda `http://127.0.0.1:8000` ni oching. Birinchi ishga tushishda `navroz.db` yaratiladi, sxema migratsiyalari qo‘llanadi va zal/menyu ma’lumotlari seed qilinadi. Admin panel lokal ishga tushadigan prototip; login/rol nazorati hozircha mavjud emas.

Admin kirish: `http://127.0.0.1:8000/login`. Lokal sinov login-paroli: `admin` / `navroz2026`. Ishga tushirishdan oldin `NAVROZ_ADMIN_USER` va `NAVROZ_ADMIN_PASSWORD` muhit o‘zgaruvchilari orqali ularni almashtiring. Sessiya cookie’si `HttpOnly` va `SameSite=Strict`; server qayta ishga tushganda sessiyalar tugaydi.

Testlarni bajarish:

```bash
python -m unittest -v
```

## Ma’lumotlar modeli va migratsiya

- `rooms`: zal nomi va sig‘imi (Katta zal — 500, Kichik zal — 150).
- `menus`: menyu nomi va mehmon boshiga narx (namunaviy seed: 150 000, 250 000, 350 000 so‘m).
- `bookings`: mijoz, sana, zal, menyu, mehmonlar soni, hisoblangan jami, zaklad va holat.
- `payments`: zaklad, qoldiq yoki qaytarim bo‘yicha to‘lov yozuvlari.
- `schema_migrations`: qo‘llangan migratsiya versiyalari.

Yangi sxemaga ega bo‘lmagan eski `navroz.db` fayli aniqlansa, avvalgi bronlar Katta zal / Standart menyuga ko‘chadi va zaklad yozuvi yaratiladi. Mavjud DB faylini o‘zgartirishdan oldin nusxasini saqlang.

## Bajarilgan talablar

- Har zal uchun oylik band/bo‘sh kalendar; bir sana va bitta zalga bir faol bron (SQLite partial unique index bilan).
- Bron tadbirdan kamida 30 kun oldin; sig‘imdan ortiq mehmon soni rad etiladi.
- Jami narx menyu narxi × mehmonlar soni; bron paytida 50% zaklad yozuvi yaratiladi.
- Boshqaruv jadvalidan zakladni hisobga olib qoldiqni olish va bronni yakunlash mumkin.
- Bekor qilinganda zaklad miqdorida qaytarim yozuvi yaratiladi, bron kalendarda bo‘shaydi.
- Namunaviy zallar va menyular birinchi ishga tushishda avtomatik kiritiladi.

## Текшерилген негизги сценарийлер

1. Bron → 50% zaklad → to‘ydan keyingi qoldiq to‘lovi → bron yakunlanadi.
2. Bron → shu zal va kunga ikkinchi bron rad etiladi → bron bekor qilinib zaklad to‘liq qayd etiladi → sana qayta bron uchun bo‘shaydi.
3. Zal sig‘imi va 30 kun oldin bron qilish biznes qoidalari tekshiriladi.
