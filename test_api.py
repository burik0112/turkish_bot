import asyncio
import aiohttp
import json
import os
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv('AI_API_KEY')

async def test():
    url = f'https://generativelanguage.googleapis.com/v1beta/models?key={API_KEY}'
    
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            result = await response.json()
            print('Status:', response.status)
            if 'models' in result:
                for m in result['models']:
                    name = m['name']
                    methods = m.get('supportedGenerationMethods', [])
                    print(f"- {name} ({', '.join(methods)})")
            else:
                print(json.dumps(result, indent=2, ensure_ascii=False))

asyncio.run(test())
