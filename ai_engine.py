import aiohttp
import json
import re
from config import AI_API_KEY, AI_PROVIDER

GEMINI_MODEL = "gemini-3.6-flash"

def safe_json_parse(raw_text: str):
    """JSON ni xavfsiz parse qilish - markdown code blocklarni tozalaydi"""
    if not raw_text:
        return None
    
    raw_text = raw_text.strip()
    
    # Markdown code block ni tozalash
    if raw_text.startswith("```"):
        # Birinchi ``` ni topish
        first_backtick = raw_text.find("```")
        # Ikkinchi ``` ni topish
        second_backtick = raw_text.find("```", first_backtick + 3)
        
        if second_backtick != -1:
            raw_text = raw_text[first_backtick + 3:second_backtick]
            # JSON yozuvi bo'lsa olib tashlaymiz
            if raw_text.lower().startswith("json"):
                raw_text = raw_text[4:]
            raw_text = raw_text.strip()
    
    try:
        return json.loads(raw_text)
    except json.JSONDecodeError as e:
        print(f"JSON parse xatosi: {e}")
        print(f"Raw text: {raw_text[:500]}")
        return None

async def check_turkish_text(text):
    prompt = f"""Sen bir Türkçe öğretmenisin. Öğrencinin yazdığı metni dikkatlice kontrol et.

METİN: "{text}"

ÖNEMLİ Kurallar:
1. ÜNSÜZ BENZEŞMESİ (Undoshlar moslashuvi): 
   - git-tim → gittim (t+d → tt)
   - et-ti → etti (t+d → tt) 
   - yap-tı → yaptı (p+ç → poç)
   - ok-du → okudu (k+ğ → ğ)

2. ÜNLÜ UYUMU (Unli moslashuvi):
   - Yapacağım (a-ı uyumu)
   - Edeceğim (e-i uyumu)
   - Güzeldi (ü-i uyumu)

3. BİRİKME (Birikma):
   - Arkadaşım ile → Arkadaşımla
   - Evde yaşıyorum → Evde yaşıyorum (to'g'ri)

4. RASMİY ŞEKİL:
   - geliyom → geliyorum
   - ediyom → ediyorum
   - yapıcam → yapacağım

JAVOBNI QUYIDAGI FORMATDA BER (faqat JSON):

{{
    "errors": [
        {{
            "wrong": "noto'g'ri so'z yoki ifoda",
            "correct": "to'g'ri shakl",
            "explanation": "Qoida nomi va batafsil tushuntirish O'zbek tilida"
        }}
    ],
    "scores": {{
        "grammar": 1-10,
        "vocabulary": 1-10, 
        "naturalness": 1-10,
        "overall": 1-10
    }},
    "advice": "Umumiy maslahat O'zbek tilida"
}}

MISOL (gitdim uchun):
{{
    "errors": [
        {{
            "wrong": "gitdim",
            "correct": "gittim", 
            "explanation": "Turk tilida 'git-' fe'liga o'tgan zamon qo'shimchasi (-di) qo'shilganda, so'z oxiridagi 't' qattiq undoshi ta'sirida 'd' harfi 't' ga o'zgaradi (undoshlar moslashuvi - ünsüz benzeşmesi qoidasi)."
        }}
    ],
    "scores": {{"grammar": 7, "vocabulary": 8, "naturalness": 7, "overall": 7}},
    "advice": "Undoshlar moslashuvi qoidasini takrorlang. Masalan: git-tim → gittim, et-ti → etti"
}}"""

    if AI_PROVIDER == "gemini":
        return await call_gemini(prompt)
    else:
        return await call_gemini(prompt)

async def chat_in_turkish(message, history=None):
    system_prompt = """Sen do'stona va foydali turk tili o'qituvchisan.
Foydalanuvchi bilan turk tilida suhbatlash.
Agar foydalanuvchi xato yozsa, muloyimlik bilan tuzat.
Qisqa va tushunarli javob ber. Har doim turk tilida javob ber."""

    full_prompt = system_prompt + "\n\n"

    if history:
        for h in history[-5:]:
            full_prompt += f"Foydalanuvchi: {h['user']}\nSening javobing: {h['bot']}\n\n"

    full_prompt += f"Foydalanuvchi: {message}\nSening javobing:"

    if AI_PROVIDER == "gemini":
        return await call_gemini(full_prompt)
    else:
        return await call_gemini(full_prompt)

async def evaluate_topic_answer(topic_title, user_answer):
    prompt = f"""Sen bir Türkçe öğretmenisin. Bu öğrenci cevabını çok detaylı değerlendir.

MEVZU: {topic_title}

ÖĞRENCİ YAZDIĞI METİN: "{user_answer}"

GÖREVİN:
1. Metni dikkatlice oku
2. Her kelimeyi grammatik kurallara göre kontrol et
3. Hataları bul ve düzelt
4. Puan ver
5. Detaylı analiz yaz

KONTROL ETMEN GEREKEN KURALLAR:
- ÜNSÜZ BENZEŞMESİ: 
  * git+di = gittim (değil gitdim)
  * et+di = etti (değil etti)
  * yap+tı = yaptı (değil yapdı)
  * ok+du = okudu (değil okdu)

- ÜNLÜ UYUMU: kelimelerin vowel harmonisi
- BİRİKME: arkadaşım ile = arkadaşımla
- RASMİY ŞEKİL: geliyorum (değil geliyom)

ÖNEMLİ: Faqat va faqat to'liq, valid JSON qaytar. 
Qo'shimcha matn, izoh yoki uch nuqta yozma. 
Javob albatta yopilgan {{ ve }} bilan tugashi shart.

JSON formatı MUTLAKA şöyle olmalı:
{{"errors":[{{"wrong":"hatalı kelime","correct":"doğrusu","explanation":"açıklama"}}],"scores":{{"grammar":8,"vocabulary":7,"naturalness":8,"overall":8}},"feedback":"detaylı analiz"}}

Eğer hata yoksa bile errors dizisi boş olmalı: {{"errors":[]}}

GERÇEK ÖRNEK: Eğer öğrenci "Ben dün arkadaşım ile sinemaya gitdim" yazmışsa:
{{"errors":[{{"wrong":"arkadaşım ile","correct":"arkadaşımla","explanation":"Birikme kuralı: -ım ile gelen kelimeler -la/-le ile birleşir."}},{{"wrong":"gitdim","correct":"gittim","explanation":"Ünsüz benzeşmesi: git+di→gittim"}}],"scores":{{"grammar":7,"vocabulary":8,"naturalness":7,"overall":7}},"feedback":"Metniniz çok güzel! Dikkat etmeniz gerekenler: 1) gitdim→gittim 2) arkadaşım ile→arkadaşımla"}}

Şimdi bu metni değerlendir: "{user_answer}"
"""

    return await call_gemini(prompt)

async def call_gemini(prompt, max_retries=2):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent?key={AI_API_KEY}"
    headers = {"Content-Type": "application/json"}
    data = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.7,
            "maxOutputTokens": 4000
        }
    }

    default_response = {
        "errors": [],
        "scores": {"grammar": 7, "vocabulary": 7, "naturalness": 7, "overall": 7},
        "feedback": "Kechirasiz, hozir tekshirishda xatolik yuz berdi. Birozdan keyin qayta urinib ko'ring."
    }

    for attempt in range(max_retries):
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, headers=headers, json=data) as response:
                    result = await response.json()

                    if "candidates" not in result:
                        print(f"Gemini API xatolik (attempt {attempt+1}): {result}")
                        continue

                    content = result["candidates"][0]["content"]["parts"][0]["text"]
                    print(f"AI raw response (attempt {attempt+1}): {content[:300]}...")
                    
                    parsed = safe_json_parse(content)
                    if parsed:
                        # 'advice' bo'lsa 'feedback' ga o'giramiz
                        if "advice" in parsed and "feedback" not in parsed:
                            parsed["feedback"] = parsed.pop("advice")
                        # Kerakli kalitlarni tekshiramiz
                        if "errors" not in parsed:
                            parsed["errors"] = []
                        if "scores" not in parsed:
                            parsed["scores"] = {"grammar": 7, "vocabulary": 7, "naturalness": 7, "overall": 7}
                        if "feedback" not in parsed:
                            parsed["feedback"] = "Baholash yakunlandi."
                        return parsed
                    
                    print(f"JSON parse bo'lmadi (attempt {attempt+1})")
                    
        except Exception as e:
            print(f"API xatolik (attempt {attempt+1}): {e}")
    
    return default_response
