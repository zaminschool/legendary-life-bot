import random
from aiogram import Router, F
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

from database import can_do_daily, complete_daily, USERS

router = Router()

# ================= 15 FAN SAVOLLARI =================

QUESTIONS = [
    ("Matematika", "5 + 7 nechiga teng?", ["10", "11", "12", "13"], "12"),
    ("Tarix", "Amir Temur qachon tug‘ilgan?", ["1336", "1400", "1250", "1500"], "1336"),
    ("Ingliz tili", "Apple so‘zining ma’nosi?", ["Olma", "Banan", "Gilos", "Uzum"], "Olma"),
    ("Fizika", "Yer tortish kuchi kim tomonidan ochilgan?", ["Newton", "Einstein", "Tesla", "Faraday"], "Newton"),
    ("Kimyo", "Suv formulasi?", ["H2O", "CO2", "NaCl", "O2"], "H2O"),
    ("Biologiya", "Inson tanasida nechta yurak bor?", ["1", "2", "3", "4"], "1"),
    ("Geografiya", "O‘zbekiston poytaxti?", ["Samarqand", "Toshkent", "Buxoro", "Andijon"], "Toshkent"),
    ("Adabiyot", "Alisher Navoiy qaysi asarni yozgan?", ["Xamsa", "Boburnoma", "Devon", "Alpomish"], "Xamsa"),
    ("IT", "Python bu nima?", ["Dasturlash tili", "Telefon", "O‘yin", "Kompyuter"], "Dasturlash tili"),
    ("Sport", "Futbolda nechta o‘yinchi maydonda bo‘ladi?", ["9", "10", "11", "12"], "11"),
    ("Astronomiya", "Yer qaysi sayyorada joylashgan?", ["Mars", "Saturn", "Yer", "Venera"], "Yer"),
    ("Mantiq", "2,4,6,8, ?", ["9", "10", "11", "12"], "10"),
    ("Huquq", "O‘zbekiston Konstitutsiyasi qachon qabul qilingan?", ["1991", "1992", "1993", "1994"], "1992"),
    ("Iqtisod", "Pul birligi nima?", ["Valyuta", "Kitob", "Mashina", "Telefon"], "Valyuta"),
    ("Texnologiya", "AI nimani anglatadi?", ["Sun’iy intellekt", "Internet", "Kompyuter", "Robot"], "Sun’iy intellekt"),
]

ACTIVE_DAILY = {}


# ================= LEVEL SYSTEM =================

def get_level(xp):
    return xp // 100


# ================= DAILY BOSILGANDA =================

@router.callback_query(F.data == "daily_quest")
async def start_daily(callback: CallbackQuery):

    user_id = callback.from_user.id

    if not can_do_daily(user_id):
        await callback.answer("❗ Bugungi daily allaqachon bajarilgan!", show_alert=True)
        return

    subject, question, options, correct = random.choice(QUESTIONS)

    ACTIVE_DAILY[user_id] = {
        "correct": correct,
        "subject": subject
    }

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=opt, callback_data=f"dq_{opt}")]
            for opt in options
        ]
    )

    await callback.message.edit_text(
        f"🌟 DAILY QUEST\n\n"
        f"📚 Fan: {subject}\n\n"
        f"❓ {question}",
        reply_markup=keyboard
    )


# ================= JAVOB BOSILGANDA =================

@router.callback_query(F.data.startswith("dq_"))
async def check_daily(callback: CallbackQuery):

    user_id = callback.from_user.id

    if user_id not in ACTIVE_DAILY:
        await callback.answer("❗ Daily aktiv emas!", show_alert=True)
        return

    user_answer = callback.data.replace("dq_", "")
    correct_answer = ACTIVE_DAILY[user_id]["correct"]
    subject = ACTIVE_DAILY[user_id]["subject"]

    if user_answer == correct_answer:
        complete_daily(user_id, True)

        # 🔥 XP qo‘shish
        USERS[user_id]["xp"] += 100
        USERS[user_id]["subjects"][subject.lower()] = \
            USERS[user_id]["subjects"].get(subject.lower(), 0) + 100

        USERS[user_id]["level"] = get_level(USERS[user_id]["xp"])

        text = (
            "✅ To‘g‘ri javob!\n\n"
            "🎉 +100 XP qo‘shildi\n"
            f"🏆 Level: {USERS[user_id]['level']}"
        )
    else:
        complete_daily(user_id, False)
        text = (
            f"❌ Noto‘g‘ri javob!\n\n"
            f"To‘g‘ri javob: {correct_answer}"
        )

    del ACTIVE_DAILY[user_id]

    await callback.message.edit_text(text)