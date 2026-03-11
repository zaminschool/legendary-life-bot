import random
from datetime import date
from database import USERS

ACTIVE_DAILY = {}

# ================= QUESTIONS =================

QUESTIONS = {

    "Math": [
        {
            "uz": ("5 + 7 nechiga teng?", "12"),
            "en": ("What is 5 + 7?", "12"),
            "ru": ("Сколько будет 5 + 7?", "12"),
            "wrong": ["10", "11", "13"]
        },
        {
            "uz": ("9 x 3 nechiga teng?", "27"),
            "en": ("What is 9 x 3?", "27"),
            "ru": ("Сколько будет 9 x 3?", "27"),
            "wrong": ["18", "21", "24"]
        },
        {
            "uz": ("√16 nechiga teng?", "4"),
            "en": ("What is √16?", "4"),
            "ru": ("Чему равен √16?", "4"),
            "wrong": ["2", "6", "8"]
        },
    ],

    "English": [
        {
            "uz": ("'Book' so‘zining tarjimasi?", "Kitob"),
            "en": ("Translate 'Book'", "Book"),
            "ru": ("Перевод слова 'Book'?", "Книга"),
            "wrong": ["Ruchka", "Stol", "Telefon"]
        },
    ],

    "History": [
        {
            "uz": ("Amir Temur qachon tug‘ilgan?", "1336"),
            "en": ("When was Amir Timur born?", "1336"),
            "ru": ("Когда родился Амир Темур?", "1336"),
            "wrong": ["1335", "1337", "1340"]
        },
    ],

    "Science": [
        {
            "uz": ("Suv formulasi?", "H2O"),
            "en": ("Water formula?", "H2O"),
            "ru": ("Формула воды?", "H2O"),
            "wrong": ["CO2", "O2", "NaCl"]
        },
    ],

    "Music": [
        {
            "uz": ("Pianino nechta tugmaga ega?", "88"),
            "en": ("How many keys does a piano have?", "88"),
            "ru": ("Сколько клавиш у пианино?", "88"),
            "wrong": ["72", "64", "100"]
        },
    ],

    "Chess": [
        {
            "uz": ("Shaxmatda nechta figura bor?", "16"),
            "en": ("How many pieces per player in chess?", "16"),
            "ru": ("Сколько фигур у игрока?", "16"),
            "wrong": ["12", "18", "20"]
        },
    ],

    "Sport": [
        {
            "uz": ("Futbol jamoasida nechta o‘yinchi bor?", "11"),
            "en": ("How many players in football team?", "11"),
            "ru": ("Сколько игроков в футбольной команде?", "11"),
            "wrong": ["9", "10", "12"]
        },
    ],

    "Coding": [
        {
            "uz": ("Python qaysi turdagi til?", "Dasturlash"),
            "en": ("Python is a?", "Programming language"),
            "ru": ("Python это?", "Язык программирования"),
            "wrong": ["O‘yin", "Brauzer", "Telefon"]
        },
    ],

    "Business": [
        {
            "uz": ("Daromad inglizchasi?", "Income"),
            "en": ("Translate 'Daromad'", "Income"),
            "ru": ("Перевод 'Daromad'?", "Доход"),
            "wrong": ["Loss", "Tax", "Market"]
        },
    ],

    "Chemistry": [
        {
            "uz": ("NaCl nima?", "Tuz"),
            "en": ("What is NaCl?", "Salt"),
            "ru": ("Что такое NaCl?", "Соль"),
            "wrong": ["Suv", "Kislota", "Spirt"]
        },
    ],

    "Astronomy": [
        {
            "uz": ("Yer qaysi galaktikada?", "Somon yo‘li"),
            "en": ("Earth is in which galaxy?", "Milky Way"),
            "ru": ("Земля в какой галактике?", "Млечный путь"),
            "wrong": ["Andromeda", "Mars", "Jupiter"]
        },
    ],

    "IQ": [
        {
            "uz": ("2,4,6,8,... keyingi son?", "10"),
            "en": ("2,4,6,8,... next?", "10"),
            "ru": ("2,4,6,8,... следующее?", "10"),
            "wrong": ["9", "11", "12"]
        },
    ],

    "Art": [
        {
            "uz": ("Mona Lisa muallifi?", "Leonardo da Vinci"),
            "en": ("Who painted Mona Lisa?", "Leonardo da Vinci"),
            "ru": ("Кто написал Мону Лизу?", "Леонардо да Винчи"),
            "wrong": ["Picasso", "Van Gogh", "Rembrandt"]
        },
    ],

    "Namoz": [
        {
            "uz": ("Bir kunda nechta farz namoz bor?", "5"),
            "en": ("How many obligatory prayers?", "5"),
            "ru": ("Сколько обязательных намазов?", "5"),
            "wrong": ["3", "4", "6"]
        },
    ],

    "Hikmat": [
        {
            "uz": ("'Ilm — nur' nimani anglatadi?", "Bilim yorug‘lik"),
            "en": ("Meaning of 'Knowledge is light'?", "Knowledge brings light"),
            "ru": ("Значение 'Знание — свет'?", "Знание приносит свет"),
            "wrong": ["Pul", "Kuch", "Boylik"]
        },
    ],
}


# ================= DAILY SYSTEM =================

def start_daily(user_id):
    user = USERS[user_id]
    today = str(date.today())

    if user.get("last_daily") == today:
        return "❗ Bugungi daily bajarilgan!", None

    if not user["interests"]:
        return "❗ Qiziqish tanlanmagan!", None

    subject = random.choice(user["interests"]).capitalize()

    if subject not in QUESTIONS:
        subject = "Math"

    question_data = random.choice(QUESTIONS[subject])
    lang = user.get("language", "uz")

    question_text, correct_answer = question_data[lang]
    options = question_data["wrong"] + [correct_answer]
    random.shuffle(options)

    ACTIVE_DAILY[user_id] = {
        "correct": correct_answer,
        "date": today
    }

    return question_text, options


def check_daily_answer(user_id, chosen):
    if user_id not in ACTIVE_DAILY:
        return False

    correct = ACTIVE_DAILY[user_id]["correct"]
    today = str(date.today())

    if chosen == correct:
        USERS[user_id]["xp"] += 100
        USERS[user_id]["streak"] += 1
        USERS[user_id]["last_daily"] = today
        USERS[user_id]["level"] = USERS[user_id]["xp"] // 500 + 1
        del ACTIVE_DAILY[user_id]
        return True
    else:
        USERS[user_id]["streak"] = 0
        USERS[user_id]["last_daily"] = today
        del ACTIVE_DAILY[user_id]
        return False


def get_daily_question(user_id):
    return "✅ Daily tugadi! Ertaga qaytib keling.", None


def get_rank(xp):
    if xp < 500:
        return "Bronze"
    elif xp < 1500:
        return "Silver"
    elif xp < 3000:
        return "Gold"
    else:
        return "Legend"