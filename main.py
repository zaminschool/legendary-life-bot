import asyncio
import logging

from aiogram import Bot, Dispatcher, F, Router
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from config import TOKEN, CHANNEL_USERNAME, CHANNEL_LINK
from database import USERS
from keyboards import *
from keyboards import daily_question_keyboard as options_keyboard
from user_engine import get_xp_progress
from user_engine import create_user, register_user, login_user
from user_engine import TITLES,check_titles,update_personality,INTERESTS
from keyboards import shop_keyboard
import wikipedia
wikipedia.set_lang("en")
from quest_engine import (
    start_daily,
    get_daily_question,
    check_daily_answer
)
from openai import OpenAI
client = OpenAI(api_key="OPENAI_API_KEY")

from lessons import router as lessons_router


logging.basicConfig(level=logging.INFO)

router = Router()
dp = Dispatcher()

dp.include_router(router)
dp.include_router(lessons_router)

REGISTER_STATE = {}
LOGIN_STATE = {}
AI_MODE = {}


# ================= TRANSLATION =================

def t(user_id, uz, en, ru):
    lang = USERS.get(user_id, {}).get("language", "uz")

    if lang == "en":
        return en
    elif lang == "ru":
        return ru
    return uz


# ================= START =================

@router.message(Command("start"))
async def start(message: Message):

    text = (
        "🌍 <b>Legendary Life RPG</b>\n\n"
        "Hayotingizni RPG o‘yinga aylantiring!\n\n"
        "⚔️ Questlar bajaring\n"
        "🌳 Skilllarni rivojlantiring\n"
        "🏆 Titles oching\n"
        "🪙 Coin yig‘ing\n\n"
        "🔐 Boshlash uchun tizimga kiring yoki ro‘yxatdan o‘ting."
    )

    await message.answer_photo(
        photo="https://sdmntprukwest.oaiusercontent.com/files/00000000-2074-7243-b1d8-ad3f1043e19f/raw?se=2026-03-09T21:47:15Z&sp=r&sv=2026-02-06&sr=b&scid=b96a7557-a172-4557-be3e-26938348bed5&skoid=b5d2651b-fef3-4bb0-a03b-ca59cc22929b&sktid=a48cca56-e6da-484e-a814-9c849652bcb3&skt=2026-03-09T20:52:13Z&ske=2026-03-10T20:52:13Z&sks=b&skv=2026-02-06&sig=viNcV80rsmnR1sVqcpK5MfOcs2fhKSspJzwFDnhrDzw%3D",  # rasm linki
        caption=text,
        reply_markup=auth_keyboard()
    )
# ================= AUTH =================

@router.callback_query(F.data == "auth_register")
async def auth_register(callback: CallbackQuery):
    user_id = callback.from_user.id
    tg_username = callback.from_user.username

    if not tg_username:
        await callback.message.edit_text(
            "❌ Sizda Telegram username yo‘q!\n\n"
            "Sozlamalardan username qo‘ying va qayta urinib ko‘ring."
        )
        return

    REGISTER_STATE[user_id] = {
        "step": "password",
        "username": tg_username
    }

    await callback.message.edit_caption(
        caption=f"Telegram username: @{tg_username}\n\nParol kiriting (faqat son, max 8 ta):"
    )


@router.callback_query(F.data == "auth_login")
async def auth_login(callback: CallbackQuery):
    user_id = callback.from_user.id
    tg_username = callback.from_user.username

    if not tg_username:
        await callback.message.edit_text(
            "❌ Sizda Telegram username yo‘q!\n\n"
            "Sozlamalardan username qo‘ying."
        )
        return

    LOGIN_STATE[user_id] = {
        "step": "password",
        "username": tg_username
    }

    await callback.message.edit_caption(
        caption=f"Telegram username: @{tg_username}\n\nParol kiriting (faqat son, max 8 ta):"
    )


# ================= TEXT =================

@router.message()
async def text_handler(message: Message):
    user_id = message.from_user.id
    text = message.text.strip()

    # ================= REGISTER =================
    if user_id in REGISTER_STATE:
        state = REGISTER_STATE[user_id]

        if state["step"] == "password":

            # faqat son
            if not text.isdigit():
                await message.answer(
                    "❌ Parol faqat sonlardan iborat bo‘lishi kerak!\n"
                    "Iltimos faqat son kiriting."
                )
                return

            # 8 tadan ko‘p bo‘lmasin
            if len(text) > 8:
                await message.answer(
                    "❌ Parol 8 ta sondan oshmasligi kerak!"
                )
                return

            success = register_user(user_id, state["username"], text)
            del REGISTER_STATE[user_id]

            if success:
                await message.answer("✅ Ro‘yxatdan o‘tdingiz!\n/start bosing")
            else:
                await message.answer("❌ Bu username allaqachon ro‘yxatdan o‘tgan!")

            return

    # ================= LOGIN =================
    if user_id in LOGIN_STATE:
        state = LOGIN_STATE[user_id]

        if state["step"] == "password":

            # faqat son
            if not text.isdigit():
                await message.answer(
                    "❌ Parol faqat sonlardan iborat!\n"
                    "Iltimos faqat son kiriting."
                )
                return

            # 8 tadan ko‘p bo‘lmasin
            if len(text) > 8:
                await message.answer(
                    "❌ Parol 8 ta sondan oshmasligi kerak!"
                )
                return

            success = login_user(user_id, state["username"], text)
            del LOGIN_STATE[user_id]

            if success:
                user = USERS[user_id]

                if user["language"] is None:
                    await message.answer(
                        "Tilni tanlang:",
                        reply_markup=language_keyboard()
                    )
                else:
                    await message.answer(
                        "Xush kelibsiz!",
                        reply_markup=main_menu()
                    )
            else:
                await message.answer("❌ Login yoki parol noto‘g‘ri!")

            return
        # ================= TECH AI =================

    if user_id in AI_MODE:

        question = message.text

        keywords = [
            "math", "history", "science",
            "physics", "biology", "chemistry",
            "python", "programming", "war",
            "earth", "planet", "computer"
        ]

        if not any(k in question.lower() for k in keywords):
            await message.answer(
                "❌ Men faqat fan va dars haqida gaplashaman 📚"
            )
            return

        try:

            summary = wikipedia.summary(question, sentences=3)

            await message.answer(
                f"📚 Wikipedia:\n\n{summary}"
            )

        except:

            await message.answer(
                "❌ Bu mavzu topilmadi."
            )

        return


# ================= LANGUAGE =================

@router.callback_query(F.data.startswith("lang_"))
async def set_language(callback: CallbackQuery):
    user_id = callback.from_user.id
    lang = callback.data.split("_")[1]

    if user_id not in USERS:
        create_user(user_id)

    USERS[user_id]["language"] = lang

    await callback.message.edit_text(
        t(user_id, "Rolni tanlang:", "Choose role:", "Выберите роль:"),
        reply_markup=role_keyboard()
    )


# ================= ROLE =================

@router.callback_query(F.data.startswith("role_"))
async def set_role(callback: CallbackQuery):
    USERS[callback.from_user.id]["role"] = callback.data.split("_")[1]

    await callback.message.edit_text(
        t(callback.from_user.id,
          "Qiziqishlarni tanlang:",
          "Choose interests:",
          "Выберите интересы:"),
        reply_markup=interest_keyboard()
    )

@router.callback_query(F.data == "role_worker")
async def worker_menu(callback: CallbackQuery):

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🤖 Tech AI", callback_data="tech_ai")],
            [InlineKeyboardButton(text="🔙 Back", callback_data="back_to_menu")]
        ]
    )

    await callback.message.edit_text(
        "💼 Worker Mode\n\nTool tanlang:",
        reply_markup=keyboard
    )


@router.callback_query(F.data == "tech_ai")
async def tech_ai(callback: CallbackQuery):
    AI_MODE[callback.from_user.id] = True

    await callback.message.edit_text(
        "🤖 Tech AI yoqildi!\n\n"
        "📚 Fan haqida savol bering.\n\n"
        "Masalan:\n"
        "• What is gravity\n"
        "• World War 2\n"
        "• Python programming\n\n"
        "❗ Men faqat fan haqida javob beraman."
    )

# ================= INTEREST =================

@router.callback_query(F.data.startswith("interest_"))
async def interest_handler(callback: CallbackQuery):
    user_id = callback.from_user.id

    if callback.data == "interest_done":
        await callback.message.edit_text(
            t(user_id, "Asosiy menu:", "Main menu:", "Главное меню:"),
            reply_markup=main_menu()
        )
        return

    subject = callback.data.replace("interest_", "")

    if subject not in USERS[user_id]["interests"]:
        USERS[user_id]["interests"].append(subject)

    await callback.answer("Qo‘shildi ✅")


@router.callback_query(F.data == "interests")
async def interests_menu(callback: CallbackQuery):
    user_id = callback.from_user.id
    user = USERS[user_id]

    keyboard = []

    for key, name in INTERESTS.items():

        level = user["interest_level"].get(key, 1)
        xp = user["interest_xp"].get(key, 0)

        if user.get("main_interest") == key:
            text = f"👑 {name} | Lv {level} | {xp}/100 XP"
        else:
            text = f"{name} | Lv {level} | {xp}/100 XP"

        keyboard.append([
            InlineKeyboardButton(
                text=text,
                callback_data=f"set_interest_{key}"
            )
        ])

    keyboard.append([
        InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_to_menu")
    ])

    markup = InlineKeyboardMarkup(inline_keyboard=keyboard)

    personality = user.get("personality") or "None"
    prestige = user.get("prestige", 0)

    await callback.message.edit_text(
        f"🌳 <b>Skill Tree</b>\n\n"
        f"🧬 Personality: {personality}\n"
        f"💎 Prestige: {prestige}\n\n"
        f"👑 = Main Skill\n\n",
        reply_markup=markup
    )

    await callback.answer()


@router.callback_query(F.data.startswith("set_interest_"))
async def set_main_interest(callback: CallbackQuery):
    user_id = callback.from_user.id
    key = callback.data.replace("set_interest_", "")

    if key not in INTERESTS:
        return

    USERS[user_id]["main_interest"] = key
    update_personality(user_id)

    await interests_menu(callback)


# ================= DAILY QUEST =================

@router.callback_query(F.data == "daily_quest")
async def daily_handler(callback: CallbackQuery):
    user_id = callback.from_user.id

    question, options = start_daily(user_id)

    if not options:
        await callback.message.answer(question)
        return

    await callback.message.answer(
        f"🌟 <b>Kunlik Savol</b>\n\n{question}",
        reply_markup=options_keyboard(options)
    )


# ================= ANSWER =================

@router.callback_query(F.data.startswith("daily_answer_"))
async def answer_handler(callback: CallbackQuery):
    user_id = callback.from_user.id
    chosen = callback.data.replace("daily_answer_", "")

    correct = check_daily_answer(user_id, chosen)

    if correct:
        await callback.message.answer("✅ To‘g‘ri!")
    else:
        await callback.message.answer("❌ Noto‘g‘ri!")

    question, options = get_daily_question(user_id)

    if not options:
        await callback.message.answer(question)
        return

    await callback.message.answer(
        question,
        reply_markup=options_keyboard(options)
    )


# ================= PROFILE =================
@router.callback_query(F.data == "profile")
async def profile_handler(callback: CallbackQuery):
    user_id = callback.from_user.id
    user = USERS[user_id]

    check_titles(user_id)

    username = user["username"]
    profile_link = f"<a href='https://t.me/{username}'>@{username}</a>"

    progress = get_xp_progress(user_id)

    title_display = ""
    if user.get("active_title"):
        title_name = TITLES[user["active_title"]]["name"]
        title_display = f"🏅 {title_name}\n"

    text = (
        f"{title_display}"
        f"👤 Username: {profile_link}\n"
        f"⭐ XP: {user['xp']}/300\n"
        f"🎖 Level: {user['level']}\n"
        f"🔥 Streak: {user['streak']} kun\n\n"
        f"📊 Progress:\n{progress}"
    )

    await callback.message.answer(text)
    await callback.answer()
# ================= Coin =================
    @router.callback_query(F.data == "shop")
    async def open_shop(callback: CallbackQuery):
        user_id = callback.from_user.id

        if user_id not in USERS:
            create_user(user_id)

        user = USERS[user_id]

        await callback.message.edit_text(
            f"🛒 SHOP\n\nSizda: {user['coins']} 🪙",
            reply_markup=shop_keyboard(user)
        )


@router.callback_query(F.data.startswith("buy_"))
async def buy_item(callback: CallbackQuery):
    user_id = callback.from_user.id

    if user_id not in USERS:
        create_user(user_id)

    user = USERS[user_id]

    item_key = callback.data.replace("buy_", "")
    item = SHOP_ITEMS[item_key]

    if user["coins"] < item["price"]:
        await callback.message.edit_text(
            "❌ Coin yetarli emas!\n\nCoin sotib oling 👇",
            reply_markup=coin_shop_keyboard()
        )
        return

    user["coins"] -= item["price"]

    if item["type"] == "premium":
        user["premium"] = True

    if item["type"] == "booster":
        user["double_xp"] = True

    user["owned_items"].append(item_key)

    await callback.message.edit_text(
        f"✅ {item['name']} sotib olindi!\n\n"
        f"Qolgan coin: {user['coins']} 🪙"
    )

@router.callback_query(F.data.startswith("buycoin_"))
async def buy_coin_pack(callback: CallbackQuery):

    pack_key = callback.data.replace("buycoin_", "")
    pack = COIN_PACKS[pack_key]

    await callback.message.edit_text(
        f"🛒 Xarid tasdiqlash\n\n"
        f"{pack['coins']} 🪙\n"
        f"Narxi: {pack['price']}\n\n"
        f"To‘lovni tasdiqlaysizmi?",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text="💳 To‘lash",
                        callback_data=f"confirmcoin_{pack_key}"
                    )
                ],
                [
                    InlineKeyboardButton(
                        text="❌ Bekor qilish",
                        callback_data="shop"
                    )
                ]
            ]
        )
    )

    @router.callback_query(F.data.startswith("confirmcoin_"))
    async def confirm_coin(callback: CallbackQuery):
        pack_key = callback.data.replace("confirmcoin_", "")
        pack = COIN_PACKS[pack_key]

        USERS[callback.from_user.id]["coins"] += pack["coins"]

        await callback.message.edit_text(
            f"✅ To‘lov muvaffaqiyatli!\n\n"
            f"{pack['coins']} 🪙 hisobingizga qo‘shildi!"
        )
# ================= TITLES =================
@router.callback_query(F.data == "titles")
async def titles_handler(callback: CallbackQuery):
    user_id = callback.from_user.id
    user = USERS[user_id]

    check_titles(user_id)

    keyboard = []

    for key, data in TITLES.items():

        unlocked = key in user["titles"]
        is_active = user.get("active_title") == key

        if unlocked and is_active:
            text = f"👑 {data['name']}"
        elif unlocked:
            text = f"⭐ {data['name']}"
        else:
            text = f"🔒 {data['name']}"

        keyboard.append([
            InlineKeyboardButton(
                text=text,
                callback_data=f"title_{key}"
            )
        ])

    keyboard.append([
        InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_to_menu")
    ])

    markup = InlineKeyboardMarkup(inline_keyboard=keyboard)

    await callback.message.edit_text(
        "🏆 <b>Titles</b>\n\n"
        "👑 - Aktiv\n"
        "⭐ - Ochilgan\n"
        "🔒 - Locked\n",
        reply_markup=markup
    )

    await callback.answer()

# ================= TITLE SELECT =================
@router.callback_query(F.data.startswith("title_"))
async def select_title(callback: CallbackQuery):
    user_id = callback.from_user.id
    user = USERS[user_id]

    key = callback.data.replace("title_", "")

    # Noto‘g‘ri key bo‘lsa
    if key not in TITLES:
        await callback.answer("❌ Xato title!", show_alert=True)
        return

    title_data = TITLES[key]

    # 🔒 Agar hali ochilmagan bo‘lsa
    if key not in user["titles"]:
        await callback.answer(
            f"🔒 {title_data['name']}\n\n"
            f"📜 Qanday olish:\n{title_data['description']}",
            show_alert=True
        )
        return

    # Agar allaqachon aktiv bo‘lsa
    if user.get("active_title") == key:
        await callback.answer("⚡ Bu title allaqachon aktiv!")
        return

    # Aktiv qilish
    user["active_title"] = key

    # 🔥 Sahifani yangilash (edit mode)
    keyboard = []

    for k, data in TITLES.items():
        unlocked = k in user["titles"]
        is_active = user.get("active_title") == k

        if unlocked and is_active:
            text = f"👑 {data['name']}"
        elif unlocked:
            text = f"⭐ {data['name']}"
        else:
            text = f"🔒 {data['name']}"

        keyboard.append([
            InlineKeyboardButton(
                text=text,
                callback_data=f"title_{k}"
            )
        ])

    keyboard.append([
        InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_to_menu")
    ])

    markup = InlineKeyboardMarkup(inline_keyboard=keyboard)

    await callback.message.edit_text(
        "🏆 <b>Titles</b>\n\n"
        "👑 - Aktiv\n"
        "⭐ - Ochilgan\n"
        "🔒 - Locked\n",
        reply_markup=markup
    )

    await callback.answer("👑 Title aktiv qilindi!")
# ================= BACK TO MENU =================
@router.callback_query(F.data == "back_to_menu")
async def back_to_menu(callback: CallbackQuery):
    await callback.message.answer(
        "🏠 Asosiy menu:",
        reply_markup=main_menu()
    )
    await callback.answer()


# ================= LEADERBOARD =================

@router.callback_query(F.data == "leaderboard")
async def leaderboard_handler(callback: CallbackQuery):
    sorted_users = sorted(
        USERS.items(),
        key=lambda x: x[1]["xp"],
        reverse=True
    )

    text = "🏆 <b>Leaderboard</b>\n\n"

    for i, (_, data) in enumerate(sorted_users[:10], 1):
        text += f"{i}. @{data.get('username')} | XP: {data['xp']} | 🔥 {data['streak']}\n"

    await callback.message.answer(text)


# ================= REWARDS =================

@router.callback_query(F.data == "rewards")
async def rewards_handler(callback: CallbackQuery):
    user_id = callback.from_user.id
    lang = USERS[user_id]["language"]

    if lang == "en":
        text = "Subscribe to our channel to get 125 XP!"
        button_text = "📢 Subscribe"
    else:
        text = "125 XP olish uchun kanalga obuna bo‘ling!"
        button_text = "📢 Obuna bo‘ling"

    await callback.message.answer(
        text,
        reply_markup=rewards_keyboard(button_text, CHANNEL_LINK)
    )

    @router.callback_query(F.data == "check_sub")
    async def check_subscription(callback: CallbackQuery):
        user_id = callback.from_user.id
        bot = callback.bot

        try:
            member = await bot.get_chat_member(CHANNEL_USERNAME, user_id)

            if member.status in ["member", "administrator", "creator"]:

                if USERS[user_id].get("sub_reward"):
                    await callback.message.answer("⚠️ Siz allaqachon mukofotni olgansiz!")
                    return

                from user_engine import add_xp

                level_up = add_xp(user_id, 125)

                USERS[user_id]["sub_reward"] = True

                if level_up:
                    await callback.message.answer(
                        "🔥 <b>LEVEL UP!</b>\n"
                        f"🎖 Siz {USERS[user_id]['level']}-levelga chiqdingiz!"
                    )
                else:
                    await callback.message.answer("🎉 125 XP qo‘shildi!")
            else:
                await callback.message.answer("❌ Siz hali kanalga obuna bo‘lmagansiz!")

        except Exception as e:
            await callback.message.answer(
                "⚠️ Xatolik yuz berdi.\n"
                "Bot kanalga admin ekanligini tekshiring."
            )
            print("Subscription error:", e)
# ================= RUN =================

async def main():
    bot = Bot(
        token=TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

