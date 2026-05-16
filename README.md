# 🏰 QORONG'U QAL'A — Matnli RPG O'yini

> Python terminal asosida ishlaydigan full-feature RPG.  
> Versiya 1.0 | Python 3.10+

---

## 📋 Loyiha haqida

**Qorong'u Qal'a** — shimoliy tog'lar orasidagi sirli qal'ada yashayotgan
Qorong'u Sehrgarni mag'lub etish haqidagi 6 xonali RPG sarguzashti.
O'yinchi qahramon yaratadi, dushmanlar bilan jangga kiradi, buyumlar yig'adi
va oxir-oqibat yakuniy boss bilan to'qnashadi.

---

## 🚀 Ishga tushirish

```bash
python3 qorongu_qala.py
```

**Talablar:**
- Python 3.10 yoki undan yuqori
- Tashqi kutubxonalar **talab qilinmaydi** (faqat standart `random`, `json`, `os`, `time`, `datetime`)

---

## 🎮 O'yin tuzilmasi

### Qahramon sinflari

| Sinf      | HP  | Hujum | Himoya | Maxsus xususiyat                        |
|-----------|-----|-------|--------|-----------------------------------------|
| ⚔️ Jangchi | 130 |  18   |   12   | Yuqori HP va mudofaa, dastlab qalqon    |
| 🧙 Sehrgar | 85  |  30   |    5   | Eng kuchli hujum, ammo past HP          |
| 🏹 Kamonchi| 105 |  20   |    8   | Muvozanatli, dastlab elf yoyi           |

### Xonalar (6 ta)

| # | Xona               | Dushmanlar               | Mukofot                   |
|---|-------------------|--------------------------|---------------------------|
| 1 | 🏚️ Kirish Zali      | Skvelet + Goblin         | Davolovchi Iksir          |
| 2 | ⛓️ Yerosti Zindoni  | Goblin + Arvoh           | Temir Qilich              |
| 3 | 📚 Sehrli Kutubxona | Qorong'u Elf + Arvoh     | Sehrli Tosh               |
| 4 | 🗻 Tog' G'ori       | Troll + Bo'ri-odam       | Zirh + Eliksir            |
| 5 | 🐲 Ajdar Ini        | Ajdar Bolasi             | Eliksir + Olov Duosi      |
| 6 | 👑 Taxt Zali        | **Qorong'u Sehrgar** 👑  | *(yakuniy boss)*          |

### Buyumlar tizimi (9 ta buyum)

| Buyum            | Tur      | Effekt                          |
|-----------------|----------|---------------------------------|
| ⚔️ Temir Qilich   | Qurol    | +15 hujum (passiv)              |
| 🛡️ Eman Qalqon    | Zirh     | +10 himoya (passiv)             |
| 🧪 Davolovchi Iksir| Dori    | 40 HP tiklaydi (sarflanadi)     |
| ⚗️ Hayot Eliksiri  | Dori    | 80 HP tiklaydi (sarflanadi)     |
| 💎 Sehrli Tosh    | Maxsus   | 30 maxsus zarar (1 marta)       |
| 🏹 Elflar Yoyi    | Qurol    | +12 hujum (passiv)              |
| 🥋 Zanjirli Zirh  | Zirh     | +15 himoya (passiv)             |
| 📜 Olov Duosi     | Maxsus   | 50 olov zarari (1 marta)        |
| 🪙 Omadli Tanga   | Maxsus   | Dushman hujumini blok qiladi    |

---

## ⚔️ Jang tizimi

Har bir turda 4 ta harakat mavjud:

1. **Hujum** — tasodifiy ±20% variance, 15% kritik (×1.9), 5% miss
2. **Inventar** — jang davomida dori ishlatish
3. **Qochish** — 50% muvaffaqiyat ehtimoli
4. **Maxsus zarba** — `special` turdagi buyum mavjud bo'lganda

Dushmanlarda ham kritik (10%) va miss (8%) tizimi bor.

### Daraja oshishi (Level Up)

```
Kerakli XP = joriy_daraja × 60
Har darajada: +20 max HP, +25 HP tiklash, +3 hujum, +1 himoya
```

---

## 💾 Natijalarni saqlash

O'yin yakunida avtomatik ikki fayl yaratiladi:

- **`rpg_natija_YYYYMMDD_HHMMSS.txt`** — inson o'qiydigan batafsil hisobot
- **`rpg_natija_YYYYMMDD_HHMMSS.json`** — tuzilmali JSON ma'lumot (API integratsiyasi uchun qulay)

Har ikki faylda: o'yinchi statistikasi, o'yin davomiyligi, barcha harakatlar jurnali.

---

## 🏗️ Kod arxitekturasi

```
qorongu_qala.py
│
├── C                — ANSI rang konstantalari
├── clr() / slow() / bar()  — yordamchi funksiyalar
│
├── Item             — buyum ma'lumotlari (key, tur, qiymat)
├── make_item()      — buyumlar fabrikasi
│
├── Hero             — qahramon holati + amallar
│   ├── strike()     — zarba hisoblash
│   ├── gain_exp()   — XP + daraja oshishi
│   └── use_item()   — inventardan buyum ishlatish
│
├── Enemy            — dushman holati + amallar
├── make_enemy()     — dushmanlar fabrikasi
│
├── Room             — xona metama'lumoti
├── build_rooms()    — 6 ta xona ro'yxatini yaratish
│
├── CombatEngine     — turn-based jang mantiqini boshqarish
│   ├── run()        — asosiy jang sikli
│   └── _handle_victory()  — g'alaba mukofotlari
│
└── Game             — asosiy o'yin kontrolleri
    ├── run()        — bosh o'yin sikli
    ├── _play_room() — xona o'yini
    ├── _main_menu() — asosiy navigatsiya
    └── _save_results() — TXT + JSON saqlash
```

**Dizayn tamoyillari:**
- Har bir sinf bitta mas'uliyatga ega (SRP)
- `make_item` / `make_enemy` — fabrika pattern
- `_ITEM_DATA` / `_ENEMY_TEMPLATES` — ma'lumotlarni koddan ajratish
- Type hints (`Hero | None`, `list[Room]`) — o'qilishi oson kod

---

## 🗂️ Fayl tuzilmasi

```
loyiha/
├── qorongu_qala.py    ← asosiy o'yin fayli (tashqi kutubxona yo'q)
├── README.md           ← ushbu hujjat
└── rpg_natija_*.txt    ← o'yin yakunida avtomatik yaratiladi
└── rpg_natija_*.json   ← o'yin yakunida avtomatik yaratiladi
```

---

## 📌 Texnik eslatmalar

- **Windows:** `cls` va **Unix/macOS:** `clear` avtomatik aniqlanadi
- **ANSI ranglar:** zamonaviy terminal emulyatorlarda ishlaydi  
  (Windows 10+ `cmd`/`PowerShell` ham qo'llab-quvvatlaydi)
- `Ctrl+C` bilan xavfsiz chiqish — natijalar saqlanadi
- UTF-8 kodlash — o'zbek alifbosi to'liq qo'llab-quvvatlanadi

---

# ✨ Loyiha muallifi:

## Solijon Solayev

Zamonaviy texnologiyalar, avtomatlashtirish va kreativ raqamli loyihalar ustida ishlovchi dasturchi.

<a href="https://github.com/SolijonSolayev">
  <img src="https://img.shields.io/badge/GitHub-SolijonSolayev-111?style=for-the-badge&logo=github">
</a>
