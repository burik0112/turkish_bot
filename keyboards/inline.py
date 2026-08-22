from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def get_main_menu(is_admin=False):
    buttons = [
        [InlineKeyboardButton(text="💬 Suhbat (AI)", callback_data="menu_chat")],
        [InlineKeyboardButton(text="📝 Test/Imtihon", callback_data="menu_quiz")],
        [InlineKeyboardButton(text="📚 Lug'at", callback_data="menu_vocabulary")],
        [InlineKeyboardButton(text="📖 Grammatika", callback_data="menu_grammar")],
        [InlineKeyboardButton(text="📊 Statistika", callback_data="menu_stats")],
    ]
    if is_admin:
        buttons.append([InlineKeyboardButton(text="🔧 Admin", callback_data="admin_panel")])
    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
    return keyboard

def get_admin_menu():
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="👥 Foydalanuvchilar", callback_data="admin_users")],
        [InlineKeyboardButton(text="📊 Umumiy statistika", callback_data="admin_stats")],
        [InlineKeyboardButton(text="➕ Savol qo'shish", callback_data="admin_add_question")],
        [InlineKeyboardButton(text="📚 Lug'at qo'shish", callback_data="admin_add_vocab")],
        [InlineKeyboardButton(text="📖 Grammatika qo'shish", callback_data="admin_add_grammar")],
        [InlineKeyboardButton(text="📝 Suhbat savoli qo'shish", callback_data="admin_add_speaking")],
        [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="back_main")],
    ])
    return keyboard

def get_quiz_levels():
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="A1 - Boshlang'ich", callback_data="quiz_A1")],
        [InlineKeyboardButton(text="A2 - Elementar", callback_data="quiz_A2")],
        [InlineKeyboardButton(text="B1 - O'rta", callback_data="quiz_B1")],
        [InlineKeyboardButton(text="B2 - O'rta yuqori", callback_data="quiz_B2")],
        [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="back_main")],
    ])
    return keyboard

def get_vocab_categories():
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🗣 Kundalik gapirish", callback_data="vocab_Kundalik")],
        [InlineKeyboardButton(text="🏠 Turmush tarzi", callback_data="vocab_Turmush")],
        [InlineKeyboardButton(text="🎓 Ta'lim", callback_data="vocab_Ta'lim")],
        [InlineKeyboardButton(text="💼 Ish", callback_data="vocab_Ish")],
        [InlineKeyboardButton(text="✈️ Sayohat", callback_data="vocab_Sayohat")],
        [InlineKeyboardButton(text="🍳 Oshxona", callback_data="vocab_Oshxona")],
        [InlineKeyboardButton(text="🏥 Sog'liq", callback_data="vocab_Sog'liq")],
        [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="back_main")],
    ])
    return keyboard

def get_chat_mode():
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎤 Ovozli suhbat", callback_data="chat_voice")],
        [InlineKeyboardButton(text="✍️ Yozma suhbat", callback_data="chat_text")],
        [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="back_main")],
    ])
    return keyboard

def get_back_button():
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="back_main")]
    ])
    return keyboard

def get_continue_button():
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Davom etish", callback_data="chat_continue")],
        [InlineKeyboardButton(text="⬅️ Menyuga qaytish", callback_data="back_main")]
    ])
    return keyboard

def get_quiz_answer_options(question_id, options):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"A) {options[0]}", callback_data=f"answer_{question_id}_A")],
        [InlineKeyboardButton(text=f"B) {options[1]}", callback_data=f"answer_{question_id}_B")],
        [InlineKeyboardButton(text=f"C) {options[2]}", callback_data=f"answer_{question_id}_C")],
        [InlineKeyboardButton(text=f"D) {options[3]}", callback_data=f"answer_{question_id}_D")],
    ])
    return keyboard
