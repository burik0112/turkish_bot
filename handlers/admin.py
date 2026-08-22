from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database import get_all_users, get_total_users, add_question, add_vocabulary, add_grammar_rule, get_user, add_speaking_topic
from keyboards.inline import get_admin_menu, get_main_menu
from utils.messages import ADMIN_STATS
from config import ADMIN_IDS

router = Router()

class AdminState(StatesGroup):
    waiting_question = State()
    waiting_vocab = State()
    waiting_grammar = State()
    # Savol qo'shish qadamlari
    q_step1 = State()
    q_step2 = State()
    q_step3 = State()
    q_step4 = State()
    q_step5 = State()
    q_step6 = State()
    q_step7 = State()
    q_step8 = State()
    # Lug'at qo'shish qadamlari
    v_step1 = State()
    v_step2 = State()
    v_step3 = State()
    v_step4 = State()
    v_step5 = State()
    # Grammatika qo'shish qadamlari
    g_step1 = State()
    g_step2 = State()
    g_step3 = State()
    g_step4 = State()
    # Suhbat mavzusi qo'shish
    s_step1 = State()
    s_step2 = State()
    s_step3 = State()

def is_admin(user_id):
    return user_id in ADMIN_IDS

@router.message(F.text == "/admin")
async def cmd_admin(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("Sizda admin huquqi yo'q!")
        return
    await message.answer("🔧 **Admin paneli**", reply_markup=get_admin_menu(), parse_mode="Markdown")

@router.callback_query(F.data == "admin_panel")
async def admin_panel_callback(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("Sizda admin huquqi yo'q!", show_alert=True)
        return
    await callback.message.edit_text("🔧 **Admin paneli**", reply_markup=get_admin_menu(), parse_mode="Markdown")
    await callback.answer()

@router.callback_query(F.data == "admin_users")
async def admin_users(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("Sizda admin huquqi yo'q!", show_alert=True)
        return

    users = await get_all_users()
    text = "👥 **Foydalanuvchilar ro'yxati:**\n\n"
    for user in users[:20]:
        phone = user['phone'] or "yo'q"
        text += f"• {user['full_name']} | 📱 {phone} | Ball: {user['score']}\n"

    await callback.message.edit_text(text, reply_markup=get_admin_menu(), parse_mode="Markdown")
    await callback.answer()

@router.callback_query(F.data == "admin_stats")
async def admin_stats(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("Sizda admin huquqi yo'q!", show_alert=True)
        return

    total_users = await get_total_users()
    text = ADMIN_STATS.format(total_users=total_users, total_exams=0, avg_score=0)

    await callback.message.edit_text(text, reply_markup=get_admin_menu(), parse_mode="Markdown")
    await callback.answer()

# ==================== SAVOL QO'SHISH ====================

@router.callback_query(F.data == "admin_add_question")
async def admin_add_question(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        await callback.answer("Sizda admin huquqi yo'q!", show_alert=True)
        return

    await callback.message.edit_text(
        "📝 **Savol qo'shish**\n\n"
        "1-qadam: Savolni yozing\n\n"
        "Misol: Istanbul qaysi mamlakatda?",
        reply_markup=get_admin_menu(),
        parse_mode="Markdown"
    )
    await state.set_state(AdminState.q_step1)
    await callback.answer()

@router.message(AdminState.q_step1)
async def q_step1(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.update_data(question=message.text)
    await message.answer(
        "✅ Savol qabul qilindi!\n\n"
        "2-qadam: **A** variantini yozing\n\n"
        "Misol: Turkiya",
        parse_mode="Markdown"
    )
    await state.set_state(AdminState.q_step2)

@router.message(AdminState.q_step2)
async def q_step2(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.update_data(option_a=message.text)
    await message.answer(
        "✅ A variant qabul qilindi!\n\n"
        "3-qadam: **B** variantini yozing\n\n"
        "Misol: Misr",
        parse_mode="Markdown"
    )
    await state.set_state(AdminState.q_step3)

@router.message(AdminState.q_step3)
async def q_step3(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.update_data(option_b=message.text)
    await message.answer(
        "✅ B variant qabul qilindi!\n\n"
        "4-qadam: **C** variantini yozing\n\n"
        "Misol: Eron",
        parse_mode="Markdown"
    )
    await state.set_state(AdminState.q_step4)

@router.message(AdminState.q_step4)
async def q_step4(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.update_data(option_c=message.text)
    await message.answer(
        "✅ C variant qabul qilindi!\n\n"
        "5-qadam: **D** variantini yozing\n\n"
        "Misol: Iroq",
        parse_mode="Markdown"
    )
    await state.set_state(AdminState.q_step5)

@router.message(AdminState.q_step5)
async def q_step5(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.update_data(option_d=message.text)
    await message.answer(
        "✅ D variant qabul qilindi!\n\n"
        "6-qadam: **To'g'ri javobni** yozing (A, B, C yoki D)\n\n"
        "Misol: A",
        parse_mode="Markdown"
    )
    await state.set_state(AdminState.q_step6)

@router.message(AdminState.q_step6)
async def q_step6(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.update_data(correct_answer=message.text.upper())
    await message.answer(
        "✅ To'g'ri javob qabul qilindi!\n\n"
        "7-qadam: **Darajani** yozing\n\n"
        "Misol: A1",
        parse_mode="Markdown"
    )
    await state.set_state(AdminState.q_step7)

@router.message(AdminState.q_step7)
async def q_step7(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.update_data(level=message.text)
    await message.answer(
        "✅ Daraja qabul qilindi!\n\n"
        "8-qadam: **Kategoriyani** yozing\n\n"
        "Misol: Sayohat",
        parse_mode="Markdown"
    )
    await state.set_state(AdminState.q_step8)

@router.message(AdminState.q_step8)
async def q_step8(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return

    data = await state.get_data()
    try:
        await add_question(
            question=data["question"],
            option_a=data["option_a"],
            option_b=data["option_b"],
            option_c=data["option_c"],
            option_d=data["option_d"],
            correct_answer=data["correct_answer"],
            level=data["level"],
            category=message.text
        )
        await message.answer(
            "✅ **Savol muvaffaqiyatli qo'shildi!**\n\n"
            f"❓ Savol: {data['question']}\n"
            f"A) {data['option_a']}\n"
            f"B) {data['option_b']}\n"
            f"C) {data['option_c']}\n"
            f"D) {data['option_d']}\n"
            f"✅ To'g'ri: {data['correct_answer']}\n"
            f"📚 Daraja: {data['level']}\n"
            f"🏷 Kategoriya: {message.text}",
            reply_markup=get_admin_menu(),
            parse_mode="Markdown"
        )
    except Exception as e:
        await message.answer(f"❌ Xatolik: {str(e)}", reply_markup=get_admin_menu())

    await state.clear()

# ==================== LUG'AT QO'SHISH ====================

@router.callback_query(F.data == "admin_add_vocab")
async def admin_add_vocab(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        await callback.answer("Sizda admin huquqi yo'q!", show_alert=True)
        return

    await callback.message.edit_text(
        "📚 **Lug'at qo'shish**\n\n"
        "1-qadam: **Turkcha so'zni** yozing\n\n"
        "Misol: Merhaba",
        reply_markup=get_admin_menu(),
        parse_mode="Markdown"
    )
    await state.set_state(AdminState.v_step1)
    await callback.answer()

@router.message(AdminState.v_step1)
async def v_step1(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.update_data(word=message.text)
    await message.answer(
        "✅ So'z qabul qilindi!\n\n"
        "2-qadam: **Ruscha tarjimasini** yozing\n\n"
        "Misol: Salom",
        parse_mode="Markdown"
    )
    await state.set_state(AdminState.v_step2)

@router.message(AdminState.v_step2)
async def v_step2(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.update_data(translation=message.text)
    await message.answer(
        "✅ Tarjima qabul qilindi!\n\n"
        "3-qadam: **Misol yozing**\n\n"
        "Misol: Merhaba, nasılsın?",
        parse_mode="Markdown"
    )
    await state.set_state(AdminState.v_step3)

@router.message(AdminState.v_step3)
async def v_step3(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.update_data(example=message.text)
    await message.answer(
        "✅ Misol qabul qilindi!\n\n"
        "4-qadam: **Darajani** yozing\n\n"
        "Misol: A1",
        parse_mode="Markdown"
    )
    await state.set_state(AdminState.v_step4)

@router.message(AdminState.v_step4)
async def v_step4(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.update_data(level=message.text)
    await message.answer(
        "✅ Daraja qabul qilindi!\n\n"
        "5-qadam: **Kategoriyani** yozing\n\n"
        "Misol: Kundalik",
        parse_mode="Markdown"
    )
    await state.set_state(AdminState.v_step5)

@router.message(AdminState.v_step5)
async def v_step5(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return

    data = await state.get_data()
    try:
        await add_vocabulary(
            word=data["word"],
            translation=data["translation"],
            example=data["example"],
            level=data["level"],
            category=message.text
        )
        await message.answer(
            "✅ **Lug'at muvaffaqiyatli qo'shildi!**\n\n"
            f"🇹🇷 Turkcha: {data['word']}\n"
            f"🇷🇺 Ruscha: {data['translation']}\n"
            f"📝 Misol: {data['example']}\n"
            f"📚 Daraja: {data['level']}\n"
            f"🏷 Kategoriya: {message.text}",
            reply_markup=get_admin_menu(),
            parse_mode="Markdown"
        )
    except Exception as e:
        await message.answer(f"❌ Xatolik: {str(e)}", reply_markup=get_admin_menu())

    await state.clear()

# ==================== GRAMMATIKA QO'SHISH ====================

@router.callback_query(F.data == "admin_add_grammar")
async def admin_add_grammar(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        await callback.answer("Sizda admin huquqi yo'q!", show_alert=True)
        return

    await callback.message.edit_text(
        "📖 **Grammatika qoidasi qo'shish**\n\n"
        "1-qadam: **Qoida nomini** yozing\n\n"
        "Misol: Olumluluk eki -DIR",
        reply_markup=get_admin_menu(),
        parse_mode="Markdown"
    )
    await state.set_state(AdminState.g_step1)
    await callback.answer()

@router.message(AdminState.g_step1)
async def g_step1(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.update_data(rule_name=message.text)
    await message.answer(
        "✅ Qoida nomi qabul qilindi!\n\n"
        "2-qadam: **Tushuntirishni** yozing\n\n"
        "Misol: Olumlu cumlelerde yuklem bulunan.values yerine -DIR ekini getirilir.",
        parse_mode="Markdown"
    )
    await state.set_state(AdminState.g_step2)

@router.message(AdminState.g_step2)
async def g_step2(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.update_data(explanation=message.text)
    await message.answer(
        "✅ Tushuntirish qabul qilindi!\n\n"
        "3-qadam: **Misollarni** yozing\n\n"
        "Misol: Bu bir kitaptır. / O bir öğretmendir.",
        parse_mode="Markdown"
    )
    await state.set_state(AdminState.g_step3)

@router.message(AdminState.g_step3)
async def g_step3(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.update_data(examples=message.text)
    await message.answer(
        "✅ Misollar qabul qilindi!\n\n"
        "4-qadam: **Darajani** yozing\n\n"
        "Misol: A1",
        parse_mode="Markdown"
    )
    await state.set_state(AdminState.g_step4)

@router.message(AdminState.g_step4)
async def g_step4(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return

    data = await state.get_data()
    try:
        await add_grammar_rule(
            rule_name=data["rule_name"],
            explanation=data["explanation"],
            examples=data["examples"],
            level=message.text
        )
        await message.answer(
            "✅ **Grammatika qoidasi muvaffaqiyatli qo'shildi!**\n\n"
            f"📖 Qoida: {data['rule_name']}\n"
            f"📝 Tushuntirish: {data['explanation']}\n"
            f"💡 Misollar: {data['examples']}\n"
            f"📚 Daraja: {message.text}",
            reply_markup=get_admin_menu(),
            parse_mode="Markdown"
        )
    except Exception as e:
        await message.answer(f"❌ Xatolik: {str(e)}", reply_markup=get_admin_menu())

    await state.clear()

# ==================== SUHBBAT MAVZUSI QO'SHISH ====================

@router.callback_query(F.data == "admin_add_speaking")
async def admin_add_speaking(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        await callback.answer("Sizda admin huquqi yo'q!", show_alert=True)
        return

    await callback.message.edit_text(
        "🗣 **Suhbat mavzusi qo'shish**\n\n"
        "1-qadam: **Mavzu nomini** yozing\n\n"
        "Misol: O'z tanishim haqida",
        reply_markup=get_admin_menu(),
        parse_mode="Markdown"
    )
    await state.set_state(AdminState.s_step1)
    await callback.answer()

@router.message(AdminState.s_step1)
async def s_step1(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.update_data(title=message.text)
    await message.answer(
        "✅ Mavzu nomi qabul qilindi!\n\n"
        "2-qadam: **Tavsifni** yozing\n\n"
        "O'quvchiga nima haqida yozishi kerakligini tushuntiring.\n"
        "Misol: Do'stingiz haqida 5-10 gapda yozing.",
        parse_mode="Markdown"
    )
    await state.set_state(AdminState.s_step2)

@router.message(AdminState.s_step2)
async def s_step2(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.update_data(description=message.text)
    await message.answer(
        "✅ Tavsif qabul qilindi!\n\n"
        "3-qadam: **Darajani** yozing\n\n"
        "Misol: A1",
        parse_mode="Markdown"
    )
    await state.set_state(AdminState.s_step3)

@router.message(AdminState.s_step3)
async def s_step3(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return

    data = await state.get_data()
    try:
        await add_speaking_topic(
            title=data["title"],
            description=data["description"],
            level=message.text
        )
        await message.answer(
            "✅ **Suhbat mavzusi muvaffaqiyatli qo'shildi!**\n\n"
            f"📝 Mavzu: {data['title']}\n"
            f"📋 Tavsif: {data['description']}\n"
            f"📚 Daraja: {message.text}",
            reply_markup=get_admin_menu(),
            parse_mode="Markdown"
        )
    except Exception as e:
        await message.answer(f"❌ Xatolik: {str(e)}", reply_markup=get_admin_menu())

    await state.clear()
