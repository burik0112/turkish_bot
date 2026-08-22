# 🇹🇷 Turk Tili O'rganish Telegram Boti

## Xususiyatlari:

- 💬 **AI bilan suhbat** - Turk tilida suhbatlashing, xatolaringizni tuzating
- 📝 **Test/Imtihon** - Bilimingizni sinang (A1-C2 darajalar)
- 📚 **Lug'at** - Yangi so'zlarni o'rganing
- 📖 **Grammatika** - Turk tili grammatikasini o'rganing
- 📊 **Statistika** - Yutuqlaringizni kuzating
- 🔧 **Admin paneli** - Botni boshqaring

## O'rnatish:

1. Kutubxonalarni o'rnating:
```bash
pip install -r requirements.txt
```

2. `.env` faylini yarating:
```
BOT_TOKEN=YOUR_BOT_TOKEN
AI_API_KEY=YOUR_AI_API_KEY
AI_PROVIDER=openai
ADMIN_IDS=YOUR_TELEGRAM_ID
```

3. Botni ishga tushiring:
```bash
python main.py
```

## Admin qo'shimcha:

Botga `/admin` buyrug'ini yuboring yoki "🔧 Admin" tugmasini bosing.

Savol qo'shish formati:
```
Savol | A variant | B variant | C variant | D variant | To'g'ri javob | Daraja | Kategoriya
```

Lug'at qo'shish formati:
```
Turkcha so'z | Ruscha tarjima | Misol | Daraja | Kategoriya
```
