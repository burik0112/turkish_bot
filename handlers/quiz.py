from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database import get_questions_by_level, get_user, update_user_score, save_exam_result
from keyboards.inline import get_quiz_levels, get_quiz_answer_options, get_main_menu
from utils.messages import QUIZ_WELCOME, QUESTION_TEMPLATE, CORRECT_ANSWER, WRONG_ANSWER, EXAM_RESULT, NO_QUESTIONS

router = Router()

class QuizState(StatesGroup):
    choosing_level = State()
    answering = State()

@router.callback_query(F.data == "menu_quiz")
async def menu_quiz(callback: CallbackQuery):
    await callback.message.edit_text(QUIZ_WELCOME, reply_markup=get_quiz_levels(), parse_mode="Markdown")
    await callback.answer()

@router.callback_query(F.data.startswith("quiz_"))
async def start_quiz(callback: CallbackQuery, state: FSMContext):
    level = callback.data.split("_")[1]
    questions = await get_questions_by_level(level, 10)

    if not questions:
        user = await get_user(callback.from_user.id)
        is_admin = user["is_admin"] if user else False
        await callback.message.edit_text(NO_QUESTIONS, reply_markup=get_main_menu(is_admin), parse_mode="Markdown")
        await callback.answer()
        return

    await state.update_data(
        questions=[dict(q) for q in questions],
        current=0,
        correct=0,
        total=len(questions),
        level=level
    )
    await state.set_state(QuizState.answering)

    q = questions[0]
    text = QUESTION_TEMPLATE.format(
        current=1,
        total=len(questions),
        question=q["question"],
        option_a=q["option_a"],
        option_b=q["option_b"],
        option_c=q["option_c"],
        option_d=q["option_d"]
    )
    await callback.message.edit_text(text, reply_markup=get_quiz_answer_options(q["id"], [q["option_a"], q["option_b"], q["option_c"], q["option_d"]]), parse_mode="Markdown")
    await callback.answer()

@router.callback_query(F.data.startswith("answer_"))
async def handle_answer(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    questions = data.get("questions", [])
    current = data.get("current", 0)
    correct = data.get("correct", 0)
    total = data.get("total", 0)

    parts = callback.data.split("_")
    question_id = int(parts[1])
    selected = parts[2]

    q = questions[current]
    correct_answer = q["correct_answer"]

    if selected == correct_answer:
        correct += 1
        await callback.message.edit_text(
            CORRECT_ANSWER.format(explanation=f"To'g'ri javob: {correct_answer}"),
            parse_mode="Markdown"
        )
    else:
        await callback.message.edit_text(
            WRONG_ANSWER.format(correct_answer=correct_answer, explanation=f"Sizning javobingiz: {selected}"),
            parse_mode="Markdown"
        )

    await state.update_data(correct=correct)

    current += 1
    if current < total:
        await state.update_data(current=current)
        next_q = questions[current]
        text = QUESTION_TEMPLATE.format(
            current=current + 1,
            total=total,
            question=next_q["question"],
            option_a=next_q["option_a"],
            option_b=next_q["option_b"],
            option_c=next_q["option_c"],
            option_d=next_q["option_d"]
        )
        await callback.message.answer(text, reply_markup=get_quiz_answer_options(next_q["id"], [next_q["option_a"], next_q["option_b"], next_q["option_c"], next_q["option_d"]]), parse_mode="Markdown")
    else:
        score = int((correct / total) * 100)
        await update_user_score(callback.from_user.id, score)
        await save_exam_result(callback.from_user.id, "mixed", total, correct, score)

        if score >= 80:
            msg = "Ajoyib! Siz juda yaxshi natija ko'rsatdingiz! 🎉"
        elif score >= 60:
            msg = "Yaxshi natija! Lekin hali ko'proq mashq qiling! 💪"
        else:
            msg = "Ko'proq mashq qiling! Siz muvaffaqiyatga erishasiz! 📚"

        result_text = EXAM_RESULT.format(correct=correct, total=total, score=score, message=msg)
        user = await get_user(callback.from_user.id)
        is_admin = user["is_admin"] if user else False
        await callback.message.answer(result_text, reply_markup=get_main_menu(is_admin), parse_mode="Markdown")

    await callback.answer()
