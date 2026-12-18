# Navro‘z to‘yxonasi bron tizimi

Python standart kutubxonasi va SQLite bilan ishlaydigan to‘yxona boshqaruv paneli.

## Ishga tushirish

Python 3.10 yoki yangiroq bo‘lishi kerak. Qo‘shimcha paket talab qilinmaydi.

```bash
python main.py
```

Brauzerda `http://127.0.0.1:8000` ni oching. Birinchi ishga tushishda `navroz.db` yaratiladi, migratsiyalar qo‘llanadi, zal/menyu seed ma’lumotlari kiritiladi.

Oddiy foydalanuvchi `http://127.0.0.1:8000/register` sahifasida hisob yaratadi, so‘ng kirib bron qiladi va faqat o‘z bronlarini ko‘radi. Admin uchun alohida kirish: `http://127.0.0.1:8000/admin/login`. Admin hisobining login va parolini `NAVROZ_ADMIN_USER` hamda `NAVROZ_ADMIN_PASSWORD` muhit o‘zgaruvchilari orqali belgilang. Parol berilmasa, birinchi ishga tushishda kuchli bir martalik parol yaratilib terminalga chiqariladi.

Admin nomi va paroli server sozlamalaridan boshqariladi; ochiq ro‘yxatdan o‘tish orqali admin huquqi berilmaydi. Sessiya `HttpOnly`, `SameSite=Strict` cookie ishlatadi va server qayta ishga tushganda bekor bo‘ladi. Admin parolini xavfsiz joyda saqlang.

Testlarni bajarish:

```bash
python -m unittest -v
```

## Ma’lumotlar modeli va migratsiya

- `rooms`: zal nomi va sig‘imi (Katta zal — 500, Kichik zal — 150).
- `menus`: menyu nomi va mehmon boshiga narx (namunaviy seed: 150 000, 250 000, 350 000 so‘m).
- `bookings`: mijoz, sana, zal, menyu, mehmonlar soni, hisoblangan jami, zaklad va holat.
- `payments`: zaklad, qoldiq yoki qaytarim bo‘yicha to‘lov yozuvlari.
- `users`: noyob login, PBKDF2 parol xeshi va `admin`/`customer` roli.
- Har bir foydalanuvchi bronida egasining `user_id` qiymati saqlanadi; mijoz faqat o‘z bronini bekor qila oladi.
- `schema_migrations`: qo‘llangan migratsiya versiyalari.

Yangi sxemaga ega bo‘lmagan eski `navroz.db` fayli aniqlansa, avvalgi bronlar Katta zal / Standart menyuga ko‘chadi va zaklad yozuvi yaratiladi. Mavjud DB faylini o‘zgartirishdan oldin nusxasini saqlang.

## Bajarilgan talablar

Loyiha doirasi va texnik topshiriq: [TZ.md](TZ.md).

- Har zal uchun oylik band/bo‘sh kalendar; bir sana va bitta zalga bir faol bron (SQLite partial unique index bilan).
- Bron tadbirdan kamida 30 kun oldin; sig‘imdan ortiq mehmon soni rad etiladi.
- Jami narx menyu narxi × mehmonlar soni; bron paytida 50% zaklad yozuvi yaratiladi.
- Boshqaruv jadvalidan zakladni hisobga olib qoldiqni olish va bronni yakunlash mumkin.
- Bekor qilinganda zaklad miqdorida qaytarim yozuvi yaratiladi, bron kalendarda bo‘shaydi.
- Namunaviy zallar va menyular birinchi ishga tushishda avtomatik kiritiladi.

## Tekshirilgan asosiy ssenariylar

1. Bron → 50% zaklad → to‘ydan keyingi qoldiq to‘lovi → bron yakunlanadi.
2. Bron → shu zal va kunga ikkinchi bron rad etiladi → bron bekor qilinib zaklad to‘liq qayd etiladi → sana qayta bron uchun bo‘shaydi.
3. Zal sig‘imi va 30 kun oldin bron qilish biznes qoidalari tekshiriladi.
