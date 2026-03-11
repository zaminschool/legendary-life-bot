from shop import COIN_PACKS,SHOP_ITEMS

# ================= AUTH =================

def auth_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📝 Register", callback_data="auth_register"),
            InlineKeyboardButton(text="🔐 Login", callback_data="auth_login")
        ]
    ])


# ================= LANGUAGE =================

def language_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🇺🇿 O‘zbek", callback_data="lang_uz"),
            InlineKeyboardButton(text="🇬🇧 English", callback_data="lang_en"),
            InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang_ru"),
        ]
    ])


# ================= ROLE =================

def role_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🎓 Student", callback_data="role_student"),
            InlineKeyboardButton(text="💼 Worker", callback_data="role_worker"),
        ]
    ])


# ================= INTEREST (PRO VERSION) =================

def interest_keyboard(selected=None):
    if selected is None:
        selected = []

    subjects = [
        "math", "english", "history", "science",
        "geography", "programming", "business", "finance",
        "psychology", "philosophy", "fitness", "space",
        "biology", "literature", "technology"
    ]

    keyboard = []

    for i in range(0, len(subjects), 2):
        row = []

        for j in range(2):
            if i + j < len(subjects):
                subject = subjects[i + j]
                mark = "✅ " if subject in selected else ""
                row.append(
                    InlineKeyboardButton(
                        text=f"{mark}📚 {subject.capitalize()}",
                        callback_data=f"interest_{subject}"
                    )
                )

        keyboard.append(row)

    keyboard.append([
        InlineKeyboardButton(text="💾 Save", callback_data="interest_done")
    ])

    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def shop_keyboard(user):
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

    keyboard = []

    for key, item in SHOP_ITEMS.items():
        keyboard.append([
            InlineKeyboardButton(
                text=f"{item['name']} - {item['price']}🪙",
                callback_data=f"buy_{key}"
            )
        ])

    keyboard.append([
        InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_main")
    ])

    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def coin_shop_keyboard():
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

    keyboard = []

    for key, pack in COIN_PACKS.items():
        keyboard.append([
            InlineKeyboardButton(
                text=f"{pack['coins']} 🪙 - {pack['price']}",
                callback_data=f"buycoin_{key}"
            )
        ])

    keyboard.append([
        InlineKeyboardButton(text="🔙 Orqaga", callback_data="shop")
    ])

    return InlineKeyboardMarkup(inline_keyboard=keyboard)

# ================= MAIN MENU =================

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def main_menu():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🌟 Daily Quest", callback_data="daily_quest")],
            [InlineKeyboardButton(text="📚 Interests", callback_data="interests")],

            # 🔥 SHU QATOR BO‘LISHI KERAK
            [InlineKeyboardButton(text="🛒 Shop", callback_data="shop")],

            [
                InlineKeyboardButton(text="👤 Profile", callback_data="profile"),
                InlineKeyboardButton(text="🏅 Titles", callback_data="titles"),
                InlineKeyboardButton(text="🏆 Leaderboard", callback_data="leaderboard"),
                InlineKeyboardButton(text="📚 Lessons", callback_data="lessons")
            ],
            [InlineKeyboardButton(text="🎁 Rewards", callback_data="rewards")]
        ]
    )


def worker_menu():

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[

            [InlineKeyboardButton(
                text="🤖 Tech AI",
                callback_data="tech_ai"
            )],

            [InlineKeyboardButton(
                text="📊 Profile",
                callback_data="profile"
            )],

            [InlineKeyboardButton(
                text="🏆 Titles",
                callback_data="titles"
            )],

            [InlineKeyboardButton(
                text="🏠 Menu",
                callback_data="back_to_menu"
            )]
        ]
    )

    return keyboard
# =================================================
# ================= DAILY QUEST ===================
# =================================================

def daily_question_keyboard(options):
    keyboard = []

    for opt in options:
        keyboard.append([
            InlineKeyboardButton(
                text=opt,
                callback_data=f"daily_answer_{opt}"
            )
        ])

    return InlineKeyboardMarkup(inline_keyboard=keyboard)


# =================================================
# ================= LESSONS PART ==================
# =================================================

# 📚 Fanlar ro‘yxati
def lessons_subjects_keyboard():
    subjects = [
        "english", "math", "history",
        "biology", "geography",
        "physics", "chemistry",
        "programming", "business", "namoz"
    ]

    keyboard = []

    for i in range(0, len(subjects), 2):
        row = [
            InlineKeyboardButton(
                text=f"📘 {subjects[i].capitalize()}",
                callback_data=f"lesson_subject_{subjects[i]}"
            )
        ]

        if i + 1 < len(subjects):
            row.append(
                InlineKeyboardButton(
                    text=f"📘 {subjects[i+1].capitalize()}",
                    callback_data=f"lesson_subject_{subjects[i+1]}"
                )
            )

        keyboard.append(row)

    keyboard.append([
        InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_main")
    ])

    return InlineKeyboardMarkup(inline_keyboard=keyboard)


# 📖 Mavzular
def lessons_topics_keyboard(subject, topics):
    keyboard = []

    for topic_id in topics:
        keyboard.append([
            InlineKeyboardButton(
                text=f"📖 Mavzu {topic_id}",
                callback_data=f"lesson_topic_{subject}_{topic_id}"
            )
        ])

    keyboard.append([
        InlineKeyboardButton(text="🔙 Orqaga", callback_data="lessons")
    ])

    return InlineKeyboardMarkup(inline_keyboard=keyboard)


# ❓ Ha / Yo‘q keyboard
def yes_no_keyboard(callback_yes, callback_no):
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Ha", callback_data=callback_yes),
            InlineKeyboardButton(text="❌ Yo‘q", callback_data=callback_no)
        ]
    ])


# ❓ Lesson savol variantlari
def lesson_question_keyboard(subject, topic_id, question_index, options):
    keyboard = []

    for opt in options:
        keyboard.append([
            InlineKeyboardButton(
                text=opt,
                callback_data=f"lesson_answer_{subject}_{topic_id}_{question_index}_{opt}"
            )
        ])

    return InlineKeyboardMarkup(inline_keyboard=keyboard)
# =================================================
# ================= REWARDS PART ==================
# =================================================

def rewards_keyboard(button_text, channel_link):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=button_text,
                    url=channel_link
                )
            ],
            [
                InlineKeyboardButton(
                    text="✅ Tekshirish",
                    callback_data="check_sub"
                )
            ],
            [
                InlineKeyboardButton(
                    text="🔙 Orqaga",
                    callback_data="back_main"
                )
            ]
        ]
    )
