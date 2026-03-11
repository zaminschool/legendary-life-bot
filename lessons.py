import random
from aiogram import Router, F
from aiogram.types import CallbackQuery
from keyboards import (
    lessons_subjects_keyboard,
    lessons_topics_keyboard,
    yes_no_keyboard,
    lesson_question_keyboard,
    main_menu
)
from database import USERS

router = Router()

LESSON_PROGRESS = {}

# ================= LESSON DATA =================
def add_interest_xp(user_id, subject, amount):
    user = USERS[user_id]

    if subject not in user["interest_xp"]:
        user["interest_xp"][subject] = 0
        user["interest_level"][subject] = 1

    user["interest_xp"][subject] += amount

    # Level up
    while user["interest_xp"][subject] >= 100:
        user["interest_xp"][subject] -= 100
        user["interest_level"][subject] += 1

LESSONS = {

    # ================= ENGLISH =================
    "english": {
        1: {
            "text": """📘 Present Simple

Present Simple odatiy harakatlar va faktlar uchun ishlatiladi.

Formasi:
I/You/We/They + verb
He/She/It + verb + s

Misol:
I play football.
He plays football.
""",
            "questions": [
                {"q": "He ___ to school.", "a": "goes", "wrong": ["go", "gone"]},
                {"q": "I ___ football.", "a": "play", "wrong": ["plays", "played"]},
                {"q": "She ___ tea.", "a": "drinks", "wrong": ["drink", "drank"]}
            ]
        },
        2: {
            "text": """📘 Past Simple

Past Simple o‘tgan zamondagi harakatlar uchun ishlatiladi.

Formasi:
Subject + verb2

Misol:
I went home.
She watched TV.
""",
            "questions": [
                {"q": "He ___ yesterday.", "a": "went", "wrong": ["go", "goes"]},
                {"q": "I ___ a movie.", "a": "watched", "wrong": ["watch", "watches"]},
                {"q": "She ___ late.", "a": "came", "wrong": ["come", "comes"]}
            ]
        },
        3: {
            "text": """📘 Future Simple

Future Simple kelajak zamon uchun ishlatiladi.

Formasi:
Subject + will + verb

Misol:
I will go tomorrow.
She will study tonight.
""",
            "questions": [
                {"q": "I ___ go tomorrow.", "a": "will", "wrong": ["am", "was"]},
                {"q": "She ___ study tonight.", "a": "will", "wrong": ["did", "does"]},
                {"q": "They ___ come later.", "a": "will", "wrong": ["came", "comes"]}
            ]
        }
    },

    # ================= MATH =================
    "math": {
        1: {
            "text": """📘 Basic Algebra

Algebra – bu noma’lum sonlar bilan ishlash.

Misol:
x + 2 = 5
x = 3
""",
            "questions": [
                {"q": "2 + 5 =", "a": "7", "wrong": ["6", "8"]},
                {"q": "10 - 3 =", "a": "7", "wrong": ["6", "5"]},
                {"q": "4 x 2 =", "a": "8", "wrong": ["6", "4"]}
            ]
        },
        2: {
            "text": """📘 Simple Equations

Tenglama – noma’lumli ifoda.

x + 3 = 7
x = 4
""",
            "questions": [
                {"q": "x + 3 = 7, x =", "a": "4", "wrong": ["3", "5"]},
                {"q": "x - 2 = 5, x =", "a": "7", "wrong": ["6", "8"]},
                {"q": "2x = 8, x =", "a": "4", "wrong": ["2", "6"]}
            ]
        },
        3: {
            "text": """📘 Percentage

Foiz – 100 dan nechta qismini bildiradi.

Misol:
50% = 50/100 = 0.5
""",
            "questions": [
                {"q": "100 ning 10% =", "a": "10", "wrong": ["20", "5"]},
                {"q": "50 ning 50% =", "a": "25", "wrong": ["20", "30"]},
                {"q": "200 ning 25% =", "a": "50", "wrong": ["40", "25"]}
            ]
        }
    }
    ,

    # ================= HISTORY =================
    "history": {
        1: {
            "text": """📘 Qadimgi davr

Qadimgi sivilizatsiyalar haqida.""",
            "questions": [
                {"q": "Piramidalar qayerda?", "a": "Misr", "wrong": ["Xitoy", "Hindiston"]},
                {"q": "Rim qayerda?", "a": "Italiya", "wrong": ["Fransiya", "Ispaniya"]},
                {"q": "Sparta qayerda?", "a": "Gretsiya", "wrong": ["Turkiya", "Misr"]}
            ]
        },
        2: {
            "text": """📘 O‘rta asrlar

Amir Temur va Ipak yo‘li davri.""",
            "questions": [
                {"q": "Amir Temur kim?", "a": "Sarkarda", "wrong": ["Shoir", "Olim"]},
                {"q": "Temuriylar davri?", "a": "14-asr", "wrong": ["18-asr", "20-asr"]},
                {"q": "Buyuk Ipak yo‘li?", "a": "Savdo yo‘li", "wrong": ["Daryo", "Tog‘"]}
            ]
        },
        3: {
            "text": """📘 Zamonaviy tarix""",
            "questions": [
                {"q": "O‘zbekiston mustaqilligi?", "a": "1991", "wrong": ["1980", "2000"]},
                {"q": "2-jahon urushi boshlangan yil?", "a": "1939", "wrong": ["1914", "1950"]},
                {"q": "BMT nima?", "a": "Tashkilot", "wrong": ["Shahar", "Davlat"]}
            ]
        }
    },

# ================= BIOLOGY =================
"biology": {
    1: {
        "text": """🧬 Hujayra

Hujayra – tirik organizmlarning eng kichik tuzilish birligi.

Har bir tirik mavjudot hujayralardan tashkil topgan.
Hujayra o‘sadi, ko‘payadi va energiya ishlab chiqaradi.

Hujayraning asosiy qismlari:
- Yadro
- Sitoplazma
- Hujayra qobig‘i
""",
        "questions": [
            {"q": "Hujayra nimaning eng kichik birligi?", "a": "Tirik organizm", "wrong": ["Atom", "Molekula"]},
            {"q": "Hujayra ichidagi boshqaruv markazi nima?", "a": "Yadro", "wrong": ["Qobiq", "Suv"]},
            {"q": "Hujayra nima qila oladi?", "a": "Ko‘payadi", "wrong": ["Uchadi", "Yonadi"]}
        ]
    },

    2: {
        "text": """🌿 Fotosintez

Fotosintez – o‘simliklarning quyosh nuri yordamida oziq hosil qilishi.

Jarayonda:
- Quyosh nuri
- Suv
- Karbonat angidrid ishlatiladi
""",
        "questions": [
            {"q": "Fotosintez kimda bo‘ladi?", "a": "O‘simlik", "wrong": ["Hayvon", "Odam"]},
            {"q": "Fotosintez uchun nima kerak?", "a": "Quyosh nuri", "wrong": ["Olov", "Tuz"]},
            {"q": "Fotosintez natijasida nima hosil bo‘ladi?", "a": "Oziq", "wrong": ["Metall", "Tosh"]}
        ]
    },

    3: {
        "text": """🫀 Qon aylanish tizimi

Qon aylanish tizimi organizmga kislorod yetkazadi.

Asosiy organ:
- Yurak
""",
        "questions": [
            {"q": "Qonni nima haydaydi?", "a": "Yurak", "wrong": ["O‘pka", "Miya"]},
            {"q": "Qon nima tashiydi?", "a": "Kislorod", "wrong": ["Olov", "Temir"]},
            {"q": "Qon aylanish tizimi nima qiladi?", "a": "Kislorod yetkazadi", "wrong": ["Uchadi", "Yonadi"]}
        ]
    }
},


"geography": {
    1: {
        "text": """🌍 Qit'alar

Yer yuzida 6 ta qit'a mavjud:
Osiyo, Afrika, Yevropa, Amerika, Avstraliya, Antarktida.
""",
        "questions": [
            {"q": "Eng katta qit'a?", "a": "Osiyo", "wrong": ["Yevropa", "Afrika"]},
            {"q": "Eng sovuq qit'a?", "a": "Antarktida", "wrong": ["Afrika", "Osiyo"]},
            {"q": "O‘zbekiston qaysi qit'ada?", "a": "Osiyo", "wrong": ["Afrika", "Yevropa"]}
        ]
    },
    2: {
        "text": """🏔 Tog‘lar

Dunyoning eng baland tog‘i – Everest.
""",
        "questions": [
            {"q": "Eng baland tog‘?", "a": "Everest", "wrong": ["Alp", "Chimyon"]},
            {"q": "Everest qayerda?", "a": "Nepal", "wrong": ["Rossiya", "AQSH"]},
            {"q": "Tog‘ balandligi nimada o‘lchanadi?", "a": "Metr", "wrong": ["Litr", "Volt"]}
        ]
    },
    3: {
        "text": """🌊 Okeanlar

Eng katta okean – Tinch okeani.
Dunyo okeanlari 5 ta.
""",
        "questions": [
            {"q": "Eng katta okean?", "a": "Tinch", "wrong": ["Hind", "Atlantika"]},
            {"q": "Nechta okean bor?", "a": "5", "wrong": ["3", "7"]},
            {"q": "Okean suvi qanday?", "a": "Sho‘r", "wrong": ["Shirin", "Yumshoq"]}
        ]
    }
},

"programming": {
    1: {
        "text": """💻 Python asoslari

Python – bu dasturlash tili.

U orqali:
- Bot
- Sayt
- O‘yin
- Dastur yozish mumkin.

print() – ekranga chiqarish uchun ishlatiladi.
""",
        "questions": [
            {"q": "Python nima?", "a": "Dasturlash tili", "wrong": ["O‘yin", "Telefon"]},
            {"q": "print() nima qiladi?", "a": "Ekranga chiqaradi", "wrong": ["O‘chiradi", "Saqlaydi"]},
            {"q": "Python orqali nima qilish mumkin?", "a": "Bot yozish", "wrong": ["Non yopish", "Uchish"]}
        ]
    },
    2: {
        "text": """📦 O‘zgaruvchi (Variable)

O‘zgaruvchi ma’lumot saqlaydi.

Misol:
age = 15

Bu yerda age – o‘zgaruvchi.
""",
        "questions": [
            {"q": "O‘zgaruvchi nima qiladi?", "a": "Ma’lumot saqlaydi", "wrong": ["O‘chiradi", "Chop etadi"]},
            {"q": "age = 15 da age nima?", "a": "O‘zgaruvchi", "wrong": ["Son", "Funktsiya"]},
            {"q": "15 bu nima?", "a": "Qiymat", "wrong": ["Funksiya", "Operator"]}
        ]
    },
    3: {
        "text": """🔁 Shart operatori (if)

if – shart tekshiradi.

Misol:
if age > 18:
    print("Katta")
""",
        "questions": [
            {"q": "if nima qiladi?", "a": "Shart tekshiradi", "wrong": ["Saqlaydi", "O‘chiradi"]},
            {"q": "if dan keyin nima yoziladi?", "a": "Shart", "wrong": ["Rasm", "O‘yin"]},
            {"q": "print() qayerda ishlatiladi?", "a": "Natija chiqarishda", "wrong": ["Internetda", "Telefon ichida"]}
        ]
    }
},
"business": {
    1: {
        "text": """💼 Biznes nima?

Biznes – bu foyda olish maqsadida xizmat yoki mahsulot sotishdir.

Biznesda:
- Mahsulot bo‘ladi
- Mijoz bo‘ladi
- Daromad olinadi

Masalan: do‘kon, kafe, online savdo.
""",
        "questions": [
            {"q": "Biznesning maqsadi nima?", "a": "Foyda olish", "wrong": ["O‘yin qilish", "Uxlash"]},
            {"q": "Biznesda kim muhim?", "a": "Mijoz", "wrong": ["Qo‘shni", "Hayvon"]},
            {"q": "Mahsulot nima qiladi?", "a": "Sotiladi", "wrong": ["Yashiriladi", "Yo‘q qilinadi"]}
        ]
    },

    2: {
        "text": """📈 Daromad va Xarajat

Daromad – kelgan pul.
Xarajat – ketgan pul.

Agar daromad > xarajat bo‘lsa foyda bo‘ladi.
""",
        "questions": [
            {"q": "Daromad nima?", "a": "Kelgan pul", "wrong": ["Ketgan pul", "Qarz"]},
            {"q": "Xarajat nima?", "a": "Ketgan pul", "wrong": ["Kelgan pul", "Sovg‘a"]},
            {"q": "Foyda qachon bo‘ladi?", "a": "Daromad ko‘p bo‘lsa", "wrong": ["Xarajat ko‘p bo‘lsa", "Pul yo‘q bo‘lsa"]}
        ]
    },

    3: {
        "text": """📊 Marketing

Marketing – mahsulotni odamlarga tanishtirish.

Reklama marketingning bir qismi.
Online reklama, banner, video reklama bo‘lishi mumkin.
""",
        "questions": [
            {"q": "Marketing nima?", "a": "Mahsulotni tanishtirish", "wrong": ["Mahsulotni yashirish", "Yo‘q qilish"]},
            {"q": "Reklama nimaning qismi?", "a": "Marketing", "wrong": ["Sport", "O‘yin"]},
            {"q": "Online reklama qayerda bo‘ladi?", "a": "Internetda", "wrong": ["O‘rmonda", "Dengizda"]}
        ]
    }
},
"physics": {
    1: {
        "text": """⚡ Kuch va Harakat

Kuch – jismlarni harakatga keltiruvchi ta’sir.

Agar kuch bo‘lsa, jism tezlashadi yoki yo‘nalishini o‘zgartiradi.
Kuch Nyuton (N) da o‘lchanadi.
""",
        "questions": [
            {"q": "Kuch nimani o‘zgartiradi?", "a": "Harakatni", "wrong": ["Rangni", "Hidni"]},
            {"q": "Kuch nimada o‘lchanadi?", "a": "Nyuton", "wrong": ["Metr", "Litr"]},
            {"q": "Agar kuch bo‘lmasa nima bo‘ladi?", "a": "Harakat o‘zgarmaydi", "wrong": ["Yonadi", "Uchadi"]}
        ]
    },

    2: {
        "text": """💡 Elektr toki

Elektr toki – zaryadlangan zarrachalarning harakati.

Elektr yordamida:
- Lampalar yonadi
- Telefon zaryadlanadi
- Qurilmalar ishlaydi
""",
        "questions": [
            {"q": "Elektr toki nima?", "a": "Zarrachalar harakati", "wrong": ["Suv oqimi", "Havo"]},
            {"q": "Lampani nima yoqadi?", "a": "Elektr", "wrong": ["Suv", "Qog‘oz"]},
            {"q": "Tok nimada o‘lchanadi?", "a": "Amper", "wrong": ["Gradus", "Metr"]}
        ]
    },

    3: {
        "text": """🌡 Harorat va Issiqlik

Harorat – jismlarning issiqlik darajasi.

Harorat gradusda (°C) o‘lchanadi.
Suv 0°C da muzlaydi, 100°C da qaynaydi.
""",
        "questions": [
            {"q": "Harorat nimada o‘lchanadi?", "a": "Gradus", "wrong": ["Volt", "Litr"]},
            {"q": "Suv necha gradusda muzlaydi?", "a": "0", "wrong": ["10", "50"]},
            {"q": "Suv necha gradusda qaynaydi?", "a": "100", "wrong": ["90", "80"]}
        ]
    }
},
"chemistry": {
    1: {
        "text": """🧪 Modda va Element

Modda – atrofimizdagi barcha narsalar.

Element – bitta tur atomdan tashkil topgan modda.
Masalan: Oltin, Kislorod.
""",
        "questions": [
            {"q": "Element nimadan tashkil topgan?", "a": "Bitta tur atomdan", "wrong": ["Ikki tur atomdan", "Suvdan"]},
            {"q": "Oltin nima?", "a": "Element", "wrong": ["Gaz", "Suyuqlik"]},
            {"q": "Modda nima?", "a": "Atrofimizdagi narsa", "wrong": ["Faqat suv", "Faqat havo"]}
        ]
    },

    2: {
        "text": """💧 Suv tarkibi

Suv H2O formulaga ega.

U 2 ta vodorod va 1 ta kisloroddan tashkil topgan.
""",
        "questions": [
            {"q": "Suv formulasi?", "a": "H2O", "wrong": ["CO2", "O2"]},
            {"q": "Suvda nechta vodorod bor?", "a": "2", "wrong": ["1", "3"]},
            {"q": "Suvda nechta kislorod bor?", "a": "1", "wrong": ["2", "3"]}
        ]
    },

    3: {
        "text": """🔥 Kimyoviy reaksiya

Kimyoviy reaksiya – moddalar o‘zgarishi.

Masalan: temir zanglaydi.
""",
        "questions": [
            {"q": "Reaksiya nima?", "a": "Modda o‘zgarishi", "wrong": ["Rang o‘zgarishi", "Suv oqishi"]},
            {"q": "Temir zanglashi nima?", "a": "Kimyoviy reaksiya", "wrong": ["O‘yin", "Harorat"]},
            {"q": "Reaksiyada nima o‘zgaradi?", "a": "Modda", "wrong": ["Vaqt", "Soat"]}
        ]
    }
},

"namoz": {
    1: {
        "text": """🕌 Tahorat

Namozdan oldin tahorat olinadi.

Tahorat – poklanishdir.
Qo‘l, yuz, bosh va oyoq yuviladi.
""",
        "questions": [
            {"q": "Tahorat nima?", "a": "Poklanish", "wrong": ["Uyqu", "O‘yin"]},
            {"q": "Tahoratdan keyin nima o‘qiladi?", "a": "Namoz", "wrong": ["Qo‘shiq", "She’r"]},
            {"q": "Tahoratda nima yuviladi?", "a": "Qo‘l", "wrong": ["Soch", "Kiyim"]}
        ]
    },
    2: {
        "text": """🕋 Farz namozlar

Kuniga 5 mahal farz namoz bor:
Bomdod
Peshin
Asr
Shom
Xufton
""",
        "questions": [
            {"q": "Kuniga nechta farz namoz bor?", "a": "5", "wrong": ["3", "7"]},
            {"q": "Bomdod qaysi payt?", "a": "Ertalab", "wrong": ["Kechqurun", "Tunda"]},
            {"q": "Shom qachon o‘qiladi?", "a": "Quyosh botganda", "wrong": ["Tongda", "Tushda"]}
        ]
    },
    3: {
        "text": """🤲 Namoz ruknlari

Namozda:
- Qiyom
- Ruku
- Sajda
- Qa’da bor.
""",
        "questions": [
            {"q": "Ruku nima?", "a": "Egilish", "wrong": ["O‘tirish", "Yugurish"]},
            {"q": "Sajda nima?", "a": "Yerga bosh qo‘yish", "wrong": ["Turish", "Yurish"]},
            {"q": "Namozda nechta asosiy rukn bor?", "a": "4", "wrong": ["2", "6"]}
        ]
    }
},

}

# ================= LESSON MENU =================

@router.callback_query(F.data == "lessons")
async def lessons_menu(callback: CallbackQuery):
    await callback.message.edit_text(
        "📚 Fanni tanlang:",
        reply_markup=lessons_subjects_keyboard()
    )

# ================= SUBJECT =================

@router.callback_query(F.data.startswith("lesson_subject_"))
async def subject_handler(callback: CallbackQuery):
    subject = callback.data.split("_")[2]
    topics = LESSONS.get(subject, {}).keys()

    await callback.message.edit_text(
        f"📘 {subject.capitalize()} mavzulari:",
        reply_markup=lessons_topics_keyboard(subject, topics)
    )

# ================= TOPIC =================

@router.callback_query(F.data.startswith("lesson_topic_"))
async def topic_handler(callback: CallbackQuery):
    _, _, subject, topic_id = callback.data.split("_")
    topic_id = int(topic_id)

    LESSON_PROGRESS[callback.from_user.id] = {
        "subject": subject,
        "topic": topic_id,
        "question_index": 0,
        "correct": 0
    }

    text = LESSONS[subject][topic_id]["text"]

    # Avval mavzu
    await callback.message.edit_text(text)

    # Keyin savol
    await callback.message.answer(
        "Tushundingizmi?",
        reply_markup=yes_no_keyboard(
            f"lesson_start_{subject}_{topic_id}",
            "lessons"
        )
    )

# ================= START QUESTIONS =================

@router.callback_query(F.data.startswith("lesson_start_"))
async def start_questions(callback: CallbackQuery):
    _, _, subject, topic_id = callback.data.split("_")
    topic_id = int(topic_id)
    user_id = callback.from_user.id

    # Agar progress yo‘q bo‘lsa yaratamiz
    if user_id not in LESSON_PROGRESS:
        LESSON_PROGRESS[user_id] = {}

    progress = LESSON_PROGRESS[user_id]

    # 🔥 Savollarni olamiz va aralashtiramiz
    questions = LESSONS[subject][topic_id]["questions"].copy()
    random.shuffle(questions)

    # Progressga saqlaymiz
    progress["questions"] = questions
    progress["current"] = 0
    progress["correct"] = 0
    progress["subject"] = subject
    progress["topic_id"] = topic_id

    # 🔥 Birinchi savol
    question_data = questions[0]

    # Variantlarni aralashtiramiz
    options = [question_data["a"]] + question_data["wrong"]
    random.shuffle(options)

    await callback.message.edit_text(
        question_data["q"],
        reply_markup=lesson_question_keyboard(
            subject,
            topic_id,
            0,
            options
        )
    )
# ================= ANSWER =================

@router.callback_query(F.data.startswith("lesson_answer_"))
async def lesson_answer(callback: CallbackQuery):
    parts = callback.data.split("_")
    subject = parts[2]
    topic_id = int(parts[3])
    q_index = int(parts[4])
    chosen = parts[5]

    user_id = callback.from_user.id
    progress = LESSON_PROGRESS[user_id]

    # 🔥 SHUFFLE qilingan savollarni ishlatamiz
    question_data = progress["questions"][q_index]

    if chosen == question_data["a"]:
        progress["correct"] += 1

    progress["current"] += 1

    # Agar hali savol qolgan bo‘lsa
    if progress["current"] < 3:
        next_q = progress["questions"][progress["current"]]

        options = [next_q["a"]] + next_q["wrong"]
        random.shuffle(options)  # 🔥 Variantlarni ham aralashtiramiz

        await callback.message.edit_text(
            next_q["q"],
            reply_markup=lesson_question_keyboard(
                subject,
                topic_id,
                progress["current"],
                options
            )
        )
        return

    # 🔥 TEST TUGADI
    if progress["correct"] == 3:
        USERS[user_id]["xp"] += 50
        add_interest_xp(user_id, subject, 50)
        await callback.message.edit_text(
            "🎉 Ajoyib! 3/3 to‘g‘ri!\n+50 XP"
        )
    else:
        await callback.message.edit_text(
            f"Siz {progress['correct']}/3 to‘g‘ri topdingiz."
        )

    # Progressni tozalaymiz
    del LESSON_PROGRESS[user_id]

# ================= BACK =================

@router.callback_query(F.data == "back_main")
async def back_main(callback: CallbackQuery):
    await callback.message.edit_text(
        "Asosiy menu:",
        reply_markup=main_menu()
    )