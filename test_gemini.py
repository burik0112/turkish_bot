import asyncio
import aiohttp
import json
import sys
import io
import os
from dotenv import load_dotenv
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

load_dotenv()
API_KEY = os.getenv('AI_API_KEY')
GEMINI_MODEL = "gemini-3.6-flash"

async def test():
    text = "Ben dün arkadaşım ile sinemaya gitdim. Film çok güzeldi ama biraz sıkıcıydı."
    
    prompt = f'''Sen bir turk tili o\'qituvchisan. Foydalanuvchi yozgan matnni tekshir.

Matn: "{text}"

Faqat JSON formatda javob ber:
{{
    "errors": [{{"wrong": "...", "correct": "...", "explanation": "..."}}],
    "scores": {{"grammar": 8, "vocabulary": 9, "naturalness": 7, "overall": 8}},
    "advice": "..."
}}'''

    url = f'https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent?key={API_KEY}'
    headers = {'Content-Type': 'application/json'}
    data = {
        'contents': [{'parts': [{'text': prompt}]}],
        'generationConfig': {'temperature': 0.7, 'maxOutputTokens': 2048}
    }
    
    async with aiohttp.ClientSession() as session:
        async with session.post(url, headers=headers, json=data) as response:
            result = await response.json()
            print('Status:', response.status)
            if 'candidates' in result:
                content = result['candidates'][0]['content']['parts'][0]['text']
                with open('D:/turk-tili-bot/test_result.json', 'w', encoding='utf-8') as f:
                    f.write(content)
                print('AI javob faylga yozildi: D:/turk-tili-bot/test_result.json')
            else:
                with open('D:/turk-tili-bot/test_error.json', 'w', encoding='utf-8') as f:
                    json.dump(result, f, indent=2, ensure_ascii=False)
                print('Xatolik faylga yozildi: D:/turk-tili-bot/test_error.json')

asyncio.run(test())
