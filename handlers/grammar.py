from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from database import get_grammar_by_level, get_user
from keyboards.inline import get_main_menu
from utils.messages import GRAMMAR_WELCOME, GRAMMAR_CARD

router = Router()

@router.callback_query(F.data == "menu_grammar")
async def menu_grammar(callback: CallbackQuery):
    user = await get_user(callback.from_user.id)
    is_admin = user["is_admin"] if user else False
    await callback.message.edit_text(GRAMMAR_WELCOME, reply_markup=get_main_menu(is_admin), parse_mode="Markdown")
    await callback.answer()

@router.callback_query(F.data == "grammar_next")
async def show_grammar(callback: CallbackQuery):
    user = await get_user(callback.from_user.id)
    level = user["level"] if user else "A1"

    rule = await get_grammar_by_level(level)

    if not rule:
        is_admin = user["is_admin"] if user else False
        await callback.message.edit_text("Hozircha bu daraja uchun grammatika qoidalari yo'q.", reply_markup=get_main_menu(is_admin), parse_mode="Markdown")
        await callback.answer()
        return

    text = GRAMMAR_CARD.format(
        rule_name=rule["rule_name"],
        explanation=rule["explanation"],
        examples=rule["examples"] or "Misol yo'q",
        level=rule["level"]
    )

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Keyingisi", callback_data="grammar_next")],
        [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="back_main")],
    ])

    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")
    await callback.answer()
