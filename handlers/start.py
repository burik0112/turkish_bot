from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, ReplyKeyboardMarkup, KeyboardButton
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database import add_user, get_user
from keyboards.inline import get_main_menu
from utils.messages import WELCOME_MESSAGE
from config import ADMIN_IDS

router = Router()

class RegistrationState(StatesGroup):
    waiting_name = State()
    waiting_phone = State()

@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    user = await get_user(message.from_user.id)

    if user and user["phone"]:
        is_admin = user["is_admin"]
        await message.answer(WELCOME_MESSAGE, reply_markup=get_main_menu(is_admin), parse_mode="Markdown")
        return

    await state.set_state(RegistrationState.waiting_name)
    await message.answer(
        "👋 Xush kelibsiz! Botimizga ro'yxatdan o'ting.\n\n"
        "📝 **Ismingizni yozing:**",
        parse_mode="Markdown"
    )

@router.message(RegistrationState.waiting_name)
async def process_name(message: Message, state: FSMContext):
    await state.update_data(full_name=message.text)

    phone_keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📞 Telefon raqamni yuborish", request_contact=True)]
        ],
        resize_keyboard=True,
        one_time_keyboard=True
    )

    await message.answer(
        f"✅ Ism: {message.text}\n\n"
        "📱 Endi **telefon raqamingizni** yuboring.\n"
        "Quyidagi tugmani bosing yoki o'zingiz yozing:",
        reply_markup=phone_keyboard,
        parse_mode="Markdown"
    )
    await state.set_state(RegistrationState.waiting_phone)

@router.message(RegistrationState.waiting_phone, F.contact)
async def process_phone_contact(message: Message, state: FSMContext):
    data = await state.get_data()
    phone = message.contact.phone_number

    is_admin_user = message.from_user.id in ADMIN_IDS
    await add_user(
        message.from_user.id,
        message.from_user.username,
        data["full_name"],
        is_admin_user,
        phone
    )

    from aiogram.types import ReplyKeyboardRemove
    await message.answer(
        f"✅ **Ro'yxatdan o'tish tugadi!**\n\n"
        f"👤 Ism: {data['full_name']}\n"
        f"📱 Telefon: {phone}\n\n"
        f"Endi botni ishlatishingiz mumkin!",
        reply_markup=ReplyKeyboardRemove(),
        parse_mode="Markdown"
    )

    user = await get_user(message.from_user.id)
    is_admin = user["is_admin"] if user else False
    await message.answer(WELCOME_MESSAGE, reply_markup=get_main_menu(is_admin), parse_mode="Markdown")
    await state.clear()

@router.message(RegistrationState.waiting_phone)
async def process_phone_text(message: Message, state: FSMContext):
    data = await state.get_data()
    phone = message.text

    is_admin_user = message.from_user.id in ADMIN_IDS
    await add_user(
        message.from_user.id,
        message.from_user.username,
        data["full_name"],
        is_admin_user,
        phone
    )

    from aiogram.types import ReplyKeyboardRemove
    await message.answer(
        f"✅ **Ro'yxatdan o'tish tugadi!**\n\n"
        f"👤 Ism: {data['full_name']}\n"
        f"📱 Telefon: {phone}\n\n"
        f"Endi botni ishlatishingiz mumkin!",
        reply_markup=ReplyKeyboardRemove(),
        parse_mode="Markdown"
    )

    user = await get_user(message.from_user.id)
    is_admin = user["is_admin"] if user else False
    await message.answer(WELCOME_MESSAGE, reply_markup=get_main_menu(is_admin), parse_mode="Markdown")
    await state.clear()
