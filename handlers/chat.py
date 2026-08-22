from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database import get_user, update_user_score, add_chat_history, get_active_speaking_topics, get_speaking_topic_by_id, save_speaking_response
from ai_engine import check_turkish_text, evaluate_topic_answer
from keyboards.inline import get_main_menu, get_continue_button
from utils.messages import CHAT_WELCOME, CHAT_SCORE_TEMPLATE, ERROR_MESSAGE
from config import BOT_TOKEN
import tempfile
import os

# ffmpeg venv/Scripts papkasiga nusxalandi (Whisper uchun kerak)
import whisper

router = Router()

# Voice message vaqt cheklovlari (soniyalarda)
VOICE_TIME_LIMITS = {
    "A1": 30,
    "A2": 45,
    "B1": 120,  # 2 daqiqa
    "B2": 120,
    "C1": 120,
    "C2": 120,
}

VOICE_LIMIT_MESSAGE = """
⚠️ **Voice message juda uzun!**

Sizning darajangiz: **{level}**
Maksimal vaqt: **{limit} soniya**
Sizning voice: **{duration} soniya**

📝 Iltimos, qisqaroq javob bering yoki matn yozing.
"""

# Whisper modelini yuklaymiz (birinchi ishlatganda model avtomatik yuklanadi)
whisper_model = None

def get_whisper_model():
    global whisper_model
    if whisper_model is None:
        whisper_model = whisper.load_model("base")
    return whisper_model

async def transcribe_voice(voice_file_path: str) -> str:
    """Voice faylni matnga aylantirish"""
    try:
        model = get_whisper_model()
        result = model.transcribe(voice_file_path, language="tr")
        if result and "text" in result:
            text = result["text"].strip()
            return text if text else ""
        return ""
    except Exception as e:
        print(f"Whisper xatolik: {e}")
        return ""

class ChatState(StatesGroup):
    chatting = State()
    answering_topic = State()

@router.callback_query(F.data == "menu_chat")
async def menu_chat(callback: CallbackQuery, state: FSMContext):
    topics = await get_active_speaking_topics()

    buttons = [
        [InlineKeyboardButton(text="✍️ Erkin suhbat", callback_data="chat_free")],
    ]

    if topics:
        for topic in topics:
            buttons.append([InlineKeyboardButton(text=f"📝 {topic['title']}", callback_data=f"chat_topic_{topic['id']}")])

    buttons.append([InlineKeyboardButton(text="⬅️ Orqaga", callback_data="back_main")])
    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)

    text = "💬 **Suhbat (AI) bo'limi**\n\n"
    if topics:
        text += "Mavzuni tanlang yoki erkin suhbatlashing:\n"
    else:
        text += "Erkin suhbat rejimida turk tilida gaplashing!"
    
    text += "\n\n🎤 **Voice message qoidalari:**\n"
    text += "• A1 daraja: 30 soniya\n"
    text += "• A2 daraja: 45 soniya\n"
    text += "• B1 va undan yuqori: 2 daqiqa"

    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")
    await callback.answer()

@router.callback_query(F.data == "chat_free")
async def chat_free(callback: CallbackQuery, state: FSMContext):
    await state.set_state(ChatState.chatting)
    await callback.message.edit_text(
        "✍️ **Erkin suhbat**\n\n"
        "Turk tilida yozing, men baholab beraman!\n\n"
        "🎤 **Voice message:**\n"
        "• A1: 30 soniya | A2: 45 soniya | B1+: 2 daqiqa",
        parse_mode="Markdown"
    )
    await callback.answer()

@router.callback_query(F.data.startswith("chat_topic_"))
async def chat_topic(callback: CallbackQuery, state: FSMContext):
    topic_id = int(callback.data.split("_")[2])
    topic = await get_speaking_topic_by_id(topic_id)

    if not topic:
        await callback.answer("Mavzu topilmadi!", show_alert=True)
        return

    await state.update_data(topic_id=topic_id, topic_title=topic["title"])
    await state.set_state(ChatState.answering_topic)

    await callback.message.edit_text(
        f"📝 **{topic['title']}**\n\n"
        f"📋 {topic['description']}\n\n"
        f"📚 Daraja: {topic['level']}\n\n"
        f"✍️ Javobingizni turk tilida yozing yoki voice yuboring:\n\n"
        f"🎤 **Voice limit:** A1: 30s | A2: 45s | B1+: 2 daqiqa",
        parse_mode="Markdown"
    )
    await callback.answer()

@router.message(ChatState.chatting, F.text)
async def handle_chat_message(message: Message, state: FSMContext):
    user_text = message.text

    try:
        result = await check_turkish_text(user_text)

        if isinstance(result, dict):
            errors = result.get("errors", [])
            scores = result.get("scores", {})
            advice = result.get("advice", "")

            grammar = scores.get("grammar", 0)
            vocabulary = scores.get("vocabulary", 0)
            naturalness = scores.get("naturalness", 0)
            overall = scores.get("overall", 0)

            response = (
                f"📊 **Baholash natijasi**\n\n"
                f"✅ Grammatika: {grammar}/10\n"
                f"📚 Lug'at: {vocabulary}/10\n"
                f"🗣 Tabiiylik: {naturalness}/10\n\n"
                f"🏆 **Umumiy ball: {overall}/10**\n\n"
                f"{advice}"
            )

            if errors:
                response += "\n\n❌ **Xatolar:**\n"
                for err in errors:
                    response += f"- {err.get('wrong', '')} → {err.get('correct', '')}\n"
                    response += f"  📝 {err.get('explanation', '')}\n"

            await update_user_score(message.from_user.id, overall)
            await add_chat_history(message.from_user.id, user_text, response, overall)
        else:
            response = str(result)
            await add_chat_history(message.from_user.id, user_text, response, 0)

        await message.answer(response, reply_markup=get_continue_button(), parse_mode="Markdown")

    except Exception as e:
        user = await get_user(message.from_user.id)
        is_admin = user["is_admin"] if user else False
        await message.answer(ERROR_MESSAGE, reply_markup=get_main_menu(is_admin))

@router.message(ChatState.chatting, F.voice)
async def handle_voice_message(message: Message, state: FSMContext):
    """Voice xabarni matnga aylantirish va baholash"""
    
    # Voice davomini tekshiramiz
    duration = message.voice.duration
    
    # Foydalanuvchi darajasini olamiz
    user = await get_user(message.from_user.id)
    user_level = user.get("level", "A1") if user else "A1"
    
    # Vaqt cheklovini tekshiramiz
    max_duration = VOICE_TIME_LIMITS.get(user_level, 30)
    
    if duration > max_duration:
        await message.answer(
            VOICE_LIMIT_MESSAGE.format(
                level=user_level,
                limit=max_duration,
                duration=duration
            ),
            reply_markup=get_continue_button(),
            parse_mode="Markdown"
        )
        return
    
    await message.answer("⏳ Ovozni tushunyapman...")
    
    try:
        # Voice faylni yuklab olish
        file = await message.bot.get_file(message.voice.file_id)
        file_path = file.file_path
        
        # Vaqtinchalik fayl yaratamiz
        with tempfile.NamedTemporaryFile(delete=False, suffix=".ogg") as tmp_file:
            tmp_path = tmp_file.name
        
        # Telegram dan faylni yuklab olamiz
        await message.bot.download_file(file_path, tmp_path)
        
        try:
            # Whisper bilan matnga aylantiramiz
            user_text = await transcribe_voice(tmp_path)
        finally:
            # Vaqtinchalik faylni o'chiramiz
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
        
        if not user_text or len(user_text.strip()) == 0:
            await message.answer(
                "🎤 Ovozli xabaringizni tushunolmadim. Iltimos, aniqroq va tovushsiz muhitda qayta yozib yuboring, yoki matn ko'rinishida yozing.",
                reply_markup=get_continue_button()
            )
            return
        
        user_text = user_text.strip()
        
        # Foydalanuvchiga transkripsiya qilingan matnni ko'rsatamiz
        await message.answer(f"🎤 **Eshitganim:** {user_text}")
        
        # Matnni baholaymiz
        result = await check_turkish_text(user_text)
        
        if isinstance(result, dict):
            errors = result.get("errors", [])
            scores = result.get("scores", {})
            advice = result.get("advice", "")
            
            grammar = scores.get("grammar", 0)
            vocabulary = scores.get("vocabulary", 0)
            naturalness = scores.get("naturalness", 0)
            overall = scores.get("overall", 0)
            
            response = (
                f"🎤 **Siz aytdingiz:** {user_text}\n\n"
                f"📊 **Baholash natijasi**\n\n"
                f"✅ Grammatika: {grammar}/10\n"
                f"📚 Lug'at: {vocabulary}/10\n"
                f"🗣 Tabiiylik: {naturalness}/10\n\n"
                f"🏆 **Umumiy ball: {overall}/10**\n\n"
                f"{advice}"
            )
            
            if errors:
                response += "\n\n❌ **Xatolar:**\n"
                for err in errors:
                    response += f"- {err.get('wrong', '')} → {err.get('correct', '')}\n"
                    response += f"  📝 {err.get('explanation', '')}\n"
            
            await update_user_score(message.from_user.id, overall)
            await add_chat_history(message.from_user.id, user_text, response, overall)
        else:
            response = str(result)
            await add_chat_history(message.from_user.id, user_text, response, 0)
        
        await message.answer(response, reply_markup=get_continue_button(), parse_mode="Markdown")
        
    except Exception as e:
        print(f"Voice xatolik: {e}")
        await message.answer("❌ Ovozni qayta ishlashda xatolik yuz berdi.", reply_markup=get_continue_button())

@router.message(ChatState.answering_topic, F.text)
async def handle_topic_answer(message: Message, state: FSMContext, bot: Bot):
    data = await state.get_data()
    topic_id = data.get("topic_id")
    topic_title = data.get("topic_title")
    user_answer = message.text

    await message.answer("⏳ AI javobingizni baholayapti...")

    try:
        result = await evaluate_topic_answer(topic_title, user_answer)

        if isinstance(result, dict):
            errors = result.get("errors", [])
            scores = result.get("scores", {})
            feedback = result.get("feedback", "")
            
            # Agar feedback bo'sh bo'lsa, default qo'yamiz
            if not feedback:
                feedback = "Baholash yakunlandi."

            grammar = scores.get("grammar", 7)
            vocabulary = scores.get("vocabulary", 7)
            naturalness = scores.get("naturalness", 7)
            overall = scores.get("overall", 7)
        else:
            # Agar AI noto'g'ri format qaytarsa
            errors = []
            grammar = vocabulary = naturalness = overall = 7
            feedback = "Kechirasiz, natijani tayyorlashda muammo yuz berdi. Birozdan keyin qayta urinib ko'ring."

        await save_speaking_response(
            user_id=message.from_user.id,
            topic_id=topic_id,
            user_answer=user_answer,
            ai_score=overall,
            ai_feedback=feedback,
            grammar_score=grammar,
            vocabulary_score=vocabulary,
            naturalness_score=naturalness
        )

        # Xatolar bo'lsa formatlaymiz
        errors_text = ""
        if errors and isinstance(errors, list) and len(errors) > 0:
            errors_text = "\n\n❌ **Xatolar:**\n"
            for err in errors:
                if isinstance(err, dict):
                    wrong = err.get('wrong', '')
                    correct = err.get('correct', '')
                    explanation = err.get('explanation', '')
                    if wrong and correct:
                        errors_text += f"\n- **{wrong}** → **{correct}**\n"
                        if explanation:
                            errors_text += f"  📝 {explanation}\n"

        response_text = (
            f"📊 **Baholash natijasi**\n\n"
            f"📝 **Konu:** {topic_title}\n\n"
            f"✅ **Grammatika:** {grammar}/10\n"
            f"📚 **Lug'at:** {vocabulary}/10\n"
            f"🗣 **Tabiiylik:** {naturalness}/10\n\n"
            f"🏆 **Umumiy ball: {overall}/10**\n\n"
            f"💬 **Öğretmen Önerisi:**\n{feedback}"
            f"{errors_text}"
        )

        await message.answer(response_text, reply_markup=get_main_menu(), parse_mode="Markdown")

        user = await get_user(message.from_user.id)
        admin_ids = [int(x) for x in open(".env").read().split("ADMIN_IDS=")[1].split("\n")[0].split(",") if x.strip()]

        for admin_id in admin_ids:
            try:
                admin_name = user["full_name"] if user else "Noma'lum"
                phone = user["phone"] or "yo'q"
                await bot.send_message(
                    admin_id,
                    f"🔔 **Yangi javob keldi!**\n\n"
                    f"👤 O'quvchi: {admin_name}\n"
                    f"📱 Telefon: {phone}\n"
                    f"📝 Mavzu: {topic_title}\n\n"
                    f"✅ Grammatika: {grammar}/10\n"
                    f"📚 Lug'at: {vocabulary}/10\n"
                    f"🗣 Tabiiylik: {naturalness}/10\n"
                    f"🏆 Umumiy: {overall}/10\n\n"
                    f"💬 Javob: {user_answer[:200]}",
                    parse_mode="Markdown"
                )
            except Exception:
                pass

    except Exception as e:
        await message.answer(f"❌ Xatolik: {str(e)}", reply_markup=get_main_menu())

    await state.clear()

@router.message(ChatState.answering_topic, F.voice)
async def handle_topic_voice(message: Message, state: FSMContext, bot: Bot):
    """Topic uchun voice xabarni matnga aylantirish va baholash"""
    data = await state.get_data()
    topic_id = data.get("topic_id")
    topic_title = data.get("topic_title")
    
    # Voice davomini tekshiramiz
    duration = message.voice.duration
    
    # Foydalanuvchi darajasini olamiz
    user = await get_user(message.from_user.id)
    user_level = user.get("level", "A1") if user else "A1"
    
    # Vaqt cheklovini tekshiramiz
    max_duration = VOICE_TIME_LIMITS.get(user_level, 30)
    
    if duration > max_duration:
        await message.answer(
            VOICE_LIMIT_MESSAGE.format(
                level=user_level,
                limit=max_duration,
                duration=duration
            ),
            reply_markup=get_main_menu(),
            parse_mode="Markdown"
        )
        await state.clear()
        return
    
    await message.answer("⏳ Ovozni tushunyapman...")
    
    try:
        # Voice faylni yuklab olish
        file = await message.bot.get_file(message.voice.file_id)
        file_path = file.file_path
        
        # Vaqtinchalik fayl yaratamiz
        with tempfile.NamedTemporaryFile(delete=False, suffix=".ogg") as tmp_file:
            tmp_path = tmp_file.name
        
        # Telegram dan faylni yuklab olamiz
        await message.bot.download_file(file_path, tmp_path)
        
        try:
            # Whisper bilan matnga aylantiramiz
            user_answer = await transcribe_voice(tmp_path)
        finally:
            # Vaqtinchalik faylni o'chiramiz
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
        
        if not user_answer or len(user_answer.strip()) == 0:
            await message.answer(
                "🎤 Ovozli xabaringizni tushunolmadim. Iltimos, aniqroq va tovushsiz muhitda qayta yozib yuboring, yoki matn ko'rinishida yozing.",
                reply_markup=get_main_menu()
            )
            await state.clear()
            return
        
        user_answer = user_answer.strip()
        
        # Foydalanuvchiga transkripsiya qilingan matnni ko'rsatamiz
        await message.answer(f"🎤 **Eshitganim:** {user_answer}\n\n⏳ AI baholayapti...")
        
        result = await evaluate_topic_answer(topic_title, user_answer)
        
        if isinstance(result, dict):
            errors = result.get("errors", [])
            scores = result.get("scores", {})
            feedback = result.get("feedback", "")
            
            if not feedback:
                feedback = "Baholash yakunlandi."

            grammar = scores.get("grammar", 7)
            vocabulary = scores.get("vocabulary", 7)
            naturalness = scores.get("naturalness", 7)
            overall = scores.get("overall", 7)
        else:
            errors = []
            grammar = vocabulary = naturalness = overall = 7
            feedback = "Kechirasiz, natijani tayyorlashda muammo yuz berdi."

        await save_speaking_response(
            user_id=message.from_user.id,
            topic_id=topic_id,
            user_answer=user_answer,
            ai_score=overall,
            ai_feedback=feedback,
            grammar_score=grammar,
            vocabulary_score=vocabulary,
            naturalness_score=naturalness
        )

        errors_text = ""
        if errors and isinstance(errors, list) and len(errors) > 0:
            errors_text = "\n\n❌ **Xatolar:**\n"
            for err in errors:
                if isinstance(err, dict):
                    wrong = err.get('wrong', '')
                    correct = err.get('correct', '')
                    explanation = err.get('explanation', '')
                    if wrong and correct:
                        errors_text += f"\n- **{wrong}** → **{correct}**\n"
                        if explanation:
                            errors_text += f"  📝 {explanation}\n"

        response_text = (
            f"🎤 **Siz aytdingiz:** {user_answer}\n\n"
            f"📊 **Baholash natijasi**\n\n"
            f"📝 **Konu:** {topic_title}\n\n"
            f"✅ **Grammatika:** {grammar}/10\n"
            f"📚 **Lug'at:** {vocabulary}/10\n"
            f"🗣 **Tabiiylik:** {naturalness}/10\n\n"
            f"🏆 **Umumiy ball: {overall}/10**\n\n"
            f"💬 **Öğretmen Önerisi:**\n{feedback}"
            f"{errors_text}"
        )

        await message.answer(response_text, reply_markup=get_main_menu(), parse_mode="Markdown")

        user = await get_user(message.from_user.id)
        admin_ids = [int(x) for x in open(".env").read().split("ADMIN_IDS=")[1].split("\n")[0].split(",") if x.strip()]

        for admin_id in admin_ids:
            try:
                admin_name = user["full_name"] if user else "Noma'lum"
                phone = user["phone"] or "yo'q"
                await bot.send_message(
                    admin_id,
                    f"🔔 **Yangi voice javob keldi!**\n\n"
                    f"👤 O'quvchi: {admin_name}\n"
                    f"📱 Telefon: {phone}\n"
                    f"📝 Mavzu: {topic_title}\n"
                    f"🎤 Ovoz: {user_answer[:200]}\n\n"
                    f"✅ Grammatika: {grammar}/10\n"
                    f"📚 Lug'at: {vocabulary}/10\n"
                    f"🗣 Tabiiylik: {naturalness}/10\n"
                    f"🏆 Umumiy: {overall}/10",
                    parse_mode="Markdown"
                )
            except Exception:
                pass

    except Exception as e:
        print(f"Voice xatolik: {e}")
        await message.answer("❌ Ovozni qayta ishlashda xatolik yuz berdi.", reply_markup=get_main_menu())

    await state.clear()

@router.callback_query(F.data == "chat_continue")
async def chat_continue(callback: CallbackQuery, state: FSMContext):
    await state.set_state(ChatState.chatting)
    await callback.message.edit_text("Davom eting! Yozing...", parse_mode="Markdown")
    await callback.answer()

@router.callback_query(F.data == "back_main")
async def back_main(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    user = await get_user(callback.from_user.id)
    is_admin = user["is_admin"] if user else False
    await callback.message.edit_text("Asosiy menyu:", reply_markup=get_main_menu(is_admin), parse_mode="Markdown")
    await callback.answer()
