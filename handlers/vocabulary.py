from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from database import get_word_by_category
from keyboards.inline import get_vocab_categories, get_main_menu
from utils.messages import VOCAB_WELCOME, VOCAB_CARD

router = Router()

@router.callback_query(F.data == "menu_vocabulary")
async def menu_vocabulary(callback: CallbackQuery):
    await callback.message.edit_text(VOCAB_WELCOME, reply_markup=get_vocab_categories(), parse_mode="Markdown")
    await callback.answer()

@router.callback_query(F.data.startswith("vocab_"))
async def show_vocab(callback: CallbackQuery):
    category = callback.data.split("_")[1]
    word = await get_word_by_category(category)

    if not word:
        await callback.message.edit_text("Bu kategoriyada hozircha so'zlar yo'q.", reply_markup=get_vocab_categories(), parse_mode="Markdown")
        await callback.answer()
        return

    text = VOCAB_CARD.format(
        word=word["word"],
        translation=word["translation"],
        example=word["example"] or "Misol yo'q",
        level=word["level"],
        category=word["category"]
    )

    await callback.message.edit_text(text, reply_markup=get_vocab_categories(), parse_mode="Markdown")
    await callback.answer()
