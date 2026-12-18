# “Navro‘z” to‘yxonasi bron tizimi — texnik topshiriq

## 1. Loyiha maqsadi

“Navro‘z” to‘yxonasining 500 kishilik katta va 150 kishilik kichik zaliga buyurtmalarni qabul qilish, bandlikni ko‘rsatish, menyu bo‘yicha narxni hisoblash va to‘lov yozuvlarini boshqarish uchun web-ilova.

## 2. Foydalanuvchi rollari va huquqlari

| Rol | Huquqlar |
|---|---|
| Mehmon (tizimga kirmagan) | Kirish va ro‘yxatdan o‘tish sahifalarini ko‘rish. Bronlar va boshqaruv ma’lumotlariga kira olmaydi. |
| Mijoz (ro‘yxatdan o‘tgan) | Tizimga kirish, zallar bandligini ko‘rish, yangi bron yaratish, o‘z bronlari va hisoblangan summalarni ko‘rish, o‘zining faol bronini bekor qilish. Boshqa mijozlar ma’lumotlari va admin amallariga kira olmaydi. |
| Admin | Alohida admin kirishi; barcha bronlarni ko‘rish, bron kiritish, mijoz bronini bekor qilish/qaytarimni qayd etish, tadbirdan keyingi qoldiq to‘lovini qayd etish va bronni yakunlash. Admin akkaunti ochiq ro‘yxatdan o‘tish orqali yaratilmaydi. |

## 3. Funksional talablar — user story’lar

### Mijoz akkaunti va kirish

- Mijoz sifatida men login va parol bilan ro‘yxatdan o‘ta olishim kerak.
- Mijoz sifatida men o‘z akkauntimga kirib, tizimdan xavfsiz chiqishim kerak.
- Admin sifatida men mijozlardan alohida kirish sahifasi orqali boshqaruv paneliga kira olishim kerak.
- Admin sifatida men mijoz roliga admin huquqi berilmasligini ta’minlashim kerak.

### Kalendar va bron

- Mijoz sifatida men katta va kichik zallarning oylik band/bo‘sh kunlarini alohida ko‘ra olishim kerak.
- Mijoz sifatida men kamida 30 kun oldingi sana uchun bo‘sh zalga bron so‘rovi yubora olishim kerak.
- Mijoz sifatida men zal sig‘imidan oshmaydigan mehmonlar sonini tanlay olishim kerak.
- Mijoz sifatida men menyu variantini tanlab, mehmonlar soniga qarab jami narx va 50% zakladni ko‘ra olishim kerak.
- Mijoz sifatida men bron paytida zaklad to‘lovi qayd etilishini ko‘ra olishim kerak.
- Mijoz sifatida men o‘z bronlarimni ko‘rib, faol bronimni bekor qila olishim kerak.
- Admin sifatida men barcha mijozlar bronlarini, holatini, menyusini va to‘lov summalarini ko‘ra olishim kerak.
- Admin sifatida men tadbirdan keyin qoldiq to‘lovini qayd etib, bronni yakunlay olishim kerak.
- Tizim sifatida men bir zalga bir kunda ikkinchi faol bronni rad etishim kerak.
- Tizim sifatida men tadbir sanasi o‘tgan faol bronni avtomatik bekor qilib, zaklad summasini qaytarim sifatida qayd etishim kerak.

### Narx va to‘lov

- Tizim jami summani `menyu narxi × mehmonlar soni` formulasi bilan hisoblashi kerak.
- Tizim bron vaqtida zakladni jami summaning 50 foizi sifatida hisoblashi va to‘lov yozuvini saqlashi kerak.
- Tizim bekor qilishda bron uchun qabul qilingan summani qaytarim yozuvi sifatida saqlashi kerak.
- Admin sifatida men qaytarim va qoldiq to‘lov holatini boshqaruv panelida ko‘ra olishim kerak.

## 4. API endpointlar / ekranlar tuzilishi

Ilova hozircha server-render qilingan sahifalar va HTML formalar orqali ishlaydi, alohida JSON REST API yo‘q.

| HTTP usuli va yo‘l | Ruxsat | Vazifasi |
|---|---|---|
| `GET /register` | Ommaviy | Mijoz ro‘yxatdan o‘tish sahifasi |
| `POST /register` | Ommaviy | Mijoz akkauntini yaratish; faqat `customer` roli |
| `GET /login`, `POST /login` | Ommaviy | Mijoz kirishi |
| `GET /admin/login`, `POST /admin/login` | Ommaviy | Admin uchun alohida kirish |
| `GET /` | Mijoz | Kalendar, bron formasi va faqat o‘z bronlari |
| `GET /admin` | Admin | Umumiy kalendar va boshqaruv jadvali |
| `POST /book` | Mijoz yoki admin | Bron yaratish va 50% zaklad yozuvi |
| `POST /cancel` | Bron egasi yoki admin | Faol bronni bekor qilish va qaytarimni qayd etish |
| `POST /balance` | Admin | Qoldiq to‘lovini qayd etish va bronni yakunlash |
| `GET /logout` | Kirgan foydalanuvchi | Sessiyadan chiqish |

Asosiy ekranlar: ro‘yxatdan o‘tish, mijoz kirishi, admin kirishi, mijoz kabineti, admin boshqaruv paneli.

## 5. MVP chegarasi

### MVP’da bajariladi

- Mijoz va admin rollari, alohida admin kirishi va mijoz ro‘yxatdan o‘tishi.
- Katta/kichik zal kalendari va bandlikni tekshirish.
- 30 kunlik oldindan bron qoidasi, zal sig‘imi tekshiruvi, bir zal/sana uchun bitta faol bron.
- Namunaviy menyu narxlari, jami va 50% zaklad hisob-kitobi.
- Bron, zaklad, qoldiq va qaytarim yozuvlarini SQLite’da saqlash.
- Mijozning o‘z bronlarini ko‘rishi/bekor qilishi; adminning barcha bronlarni boshqarishi.
- O‘tgan tadbir bronlarini avtomatik bekor qilish va zaklad qaytarimini qayd etish.

### Keyingi bosqichga qoldiriladi

- Haqiqiy to‘lov integratsiyasi (hozirgi MVP to‘lovni hisobga oladi va yozadi, pulni bank orqali o‘tkazmaydi).
- Admin tomonidan menyu, narx, zal va sig‘imlarni web-paneldan tahrirlash.
- Bronni o‘zgartirish, qisman to‘lov/qaytarim, to‘lov kvitansiyasi va fiskal hujjatlar.
- Email/SMS/Telegram xabarnomalari va mijoz telefonini tasdiqlash.
- Parolni tiklash, adminlar uchun ko‘p bosqichli kirish, rollar auditi.
- Oylik hisobotlar, eksport, qidiruv va filtrlash.
- Ommaviy internetga joylash, HTTPS/reverse proxy, zaxira nusxa va server darajasidagi monitoring.

## 6. Texnologiyalar steki va tanlov sababi

- **Python 3** — server logikasi uchun; yengil prototipni tez yuritish mumkin.
- **`http.server` (standart kutubxona)** — kichik MVP’da tashqi paketlarsiz web so‘rovlarini qabul qilish uchun. Kengaytirilgan production xizmat uchun keyinchalik Flask/FastAPI kabi framework ko‘rib chiqiladi.
- **SQLite** — bitta serverli prototip uchun o‘rnatish oson, tranzaksiyalar va unikal cheklovlarni qo‘llaydi.
- **HTML/CSS** — sahifalar serverda chiqariladi; kalendar va formalar mobil ekranlarga moslangan.
- **PBKDF2-HMAC-SHA256** — parollarni ochiq matnda saqlamaslik uchun xeshlash.
- **`unittest`** — Python ichidagi standart test vositasi; bron, sig‘im, to‘lov, qaytarim va avtomatik bekor qilish ssenariylarini tekshiradi.

## 7. Ma’lumotlarni saqlash va muhim qoidalar

Asosiy jadvallar: `users`, `rooms`, `menus`, `bookings`, `payments`, `schema_migrations`. Bron zal va menyuga ulanadi; mijoz bronida `user_id` egani belgilaydi. DB’dagi unikal indeks bir zal/sana uchun bir vaqtning o‘zida bittadan faol bronni ta’minlaydi. Hozirgi menyu narxlari namunaviy seed ma’lumotidir; ishga tushirishdan oldin buyurtmachi haqiqiy narxlarni tasdiqlaydi.

## 8. Buyurtmachiga beriladigan aniqlashtiruvchi savollar

1. Menyularning aniq nomlari va bir mehmon uchun narxlari qanday? Narxga xizmat haqi va soliq kiradimi?
2. Bitta bron bir kunni egallaydimi yoki zalni kun davomida bir necha vaqt/smenaga bron qilish mumkinmi?
3. Zakladni qaysi usulda haqiqiy qabul qilamiz va bekor qilinganda qaytarim muddati/qoidasi qanday bo‘ladi?
4. Tadbir sanasi o‘tib ketgan bron avtomatik bekor bo‘lib zaklad qaytariladimi, yoki admin tasdig‘i kerakmi?
5. Mijoz akkaunti uchun telefon raqami tasdig‘i, adminning qo‘shimcha akkauntlari va kimga xabarnoma yuborish talabi bormi?
