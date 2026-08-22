WELCOME_MESSAGE = """
🇷🇺 **Xush kelibsiz!** 🇹🇷

Men sizning shaxsiy turk tili o'qituvchingizman.
Men bilan turk tilida suhbatlashing, mashq qiling va tezda o'rganing!

Quyidagi imkoniyatlar mavjud:
💬 Suhbat - AI bilan turk tilida suhbatlashing
📝 Test - Bilimingizni sinang
📚 Lug'at - Yangi so'zlar o'rganing
📖 Grammatika - Qoidalarni o'rganing
📊 Statistika - Yutuqlaringizni ko'ring
"""

CHAT_WELCOME = """
💬 **Suhbat rejimi**

Endi men bilan turk tilida suhbatlashing!
Men sizning xatolaringizni tuzataman va ball qo'yaman.

Yozing yoki ovozli xabar yuboring!
"""

QUIZ_WELCOME = """
📝 **Test/Imtihon rejimi**

Darajangizni tanlang:
"""

VOCAB_WELCOME = """
📚 **Lug'at bo'limi**

Kategoriya tanlang:
"""

GRAMMAR_WELCOME = """
📖 **Grammatika bo'limi**

Turk tilidagi grammatika qoidalarini o'rganing.
"""

STATS_MESSAGE = """
📊 **Sizning statistikangiz**

✅ Jami testlar: {total_exams}
📈 O'rtacha ball: {avg_score:.1f}
🏆 Jami ball: {user_score}
📚 Daraja: {user_level}
"""

ADMIN_STATS = """
📊 **Umumiy statistika**

👥 Jami foydalanuvchilar: {total_users}
📝 Jami testlar: {total_exams}
📈 O'rtacha ball: {avg_score:.1f}
"""

CHAT_SCORE_TEMPLATE = """
📊 **Baholash natijasi**

✅ Grammatika: {grammar}/10
📚 Lug'at: {vocabulary}/10
🗣 Tabiiylik: {naturalness}/10

🏆 **Umumiy ball: {overall}/10**

{advice}
"""

ERROR_MESSAGE = """
❌ Xatolik yuz berdi. Iltimos, qaytadan urinib ko'ring.
"""

NO_QUESTIONS = """
❌ Hozircha bu daraja uchun savollar mavjud emas.
"""

QUESTION_TEMPLATE = """
❓ **Savol {current}/{total}**

{question}

A) {option_a}
B) {option_b}
C) {option_c}
D) {option_d}
"""

CORRECT_ANSWER = """
✅ **To'g'ri javob!**

{explanation}
"""

WRONG_ANSWER = """
❌ **Noto'g'ri javob!**

To'g'ri javob: **{correct_answer}**

{explanation}
"""

EXAM_RESULT = """
📝 **Imtihon natijalari**

✅ To'g'ri javoblar: {correct}/{total}
🏆 Ball: {score}/100

{message}
"""

VOCAB_CARD = """
📚 **Yangi so'z**

🇹🇷 Turkcha: **{word}**
🇷🇺 Ruscha: **{translation}**

📝 Misol: {example}

Daraja: {level}
Kategoriya: {category}
"""

GRAMMAR_CARD = """
📖 **Grammatika qoidasi**

{rule_name}

{explanation}

📝 Misollar:
{examples}

Daraja: {level}
"""

TOPIC_EVALUATION_TEMPLATE = """
📊 **Baholash natijasi**

📝 Konu: {topic}

✅ Grammatika: {grammar}/10
📚 Lug'at: {vocabulary}/10
🗣 Tabiiylik: {naturalness}/10

🏆 **Umumiy ball: {overall}/10**

{feedback}

{errors_section}
"""
