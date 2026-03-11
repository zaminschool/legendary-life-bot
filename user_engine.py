from database import USERS, ACCOUNTS
from datetime import date


# =========================
# INTEREST CONFIG (Skill Tree)
# =========================

INTERESTS = {
    "science": "🧠 Science",
    "programming": "💻 Programming",
    "language": "🌍 Languages",
    "business": "📊 Business",
    "creative": "🎨 Creative",
    "fitness": "🏋 Fitness",
    "logic": "🎮 Logic"
}


# =========================
# CREATE USER
# =========================

def create_user(user_id):
    if user_id not in USERS:
        USERS[user_id] = {
            "username": None,
            "role": None,
            "language": None,

            # ===== INTEREST SYSTEM =====
            "interests": [],
            "main_interest": None,
            "personality": None,
            "interest_xp": {},
            "interest_level": {},

            # ===== LESSON SYSTEM =====
            "subject": None,
            "goal": None,
            "current_module": 1,
            "completed_modules": [],

            # ===== GLOBAL PROGRESSION =====
            "xp": 0,
            "level": 1,
            "prestige": 0,
            "streak": 0,
            "total_questions": 0,

            # ===== TITLES =====
            "titles": [],
            "active_title": None,

            "coins": 0,
            "premium": False,
            "owned_items": [],

            # ===== ACTIVITY =====
            "last_daily": None,
            "last_activity": None,

            # ===== REWARDS =====
            "sub_reward": False
        }


# =========================
# REGISTER
# =========================

def register_user(user_id, username, password):
    if username in ACCOUNTS:
        return False

    ACCOUNTS[username] = {
        "password": password,
        "user_id": user_id
    }

    create_user(user_id)
    USERS[user_id]["username"] = username

    return True


# =========================
# LOGIN
# =========================

def login_user(user_id, username, password):
    if username not in ACCOUNTS:
        return False

    if ACCOUNTS[username]["password"] != password:
        return False

    old_user_id = ACCOUNTS[username]["user_id"]

    if old_user_id in USERS:
        USERS[user_id] = USERS[old_user_id]

    return True


# =========================
# XP SYSTEM (WITH INTEREST BOOST)
# =========================

def add_xp(user_id, amount, interest=None):
    user = USERS[user_id]

    # 🔥 Interest boost (+20%)
    if interest and user.get("main_interest") == interest:
        amount = int(amount * 1.2)

    user["xp"] += amount
    level_up = False

    while user["xp"] >= 300:
        user["xp"] -= 300
        user["level"] += 1
        level_up = True

    # Interest XP ham qo‘shiladi
    if interest:
        add_interest_xp(user_id, interest, amount)

    return level_up


# =========================
# INTEREST XP SYSTEM
# =========================

def add_interest_xp(user_id, interest, amount):
    user = USERS[user_id]

    if interest not in user["interest_xp"]:
        user["interest_xp"][interest] = 0
        user["interest_level"][interest] = 1

    user["interest_xp"][interest] += amount

    while user["interest_xp"][interest] >= 100:
        user["interest_xp"][interest] -= 100
        user["interest_level"][interest] += 1


# =========================
# PERSONALITY SYSTEM
# =========================

def update_personality(user_id):
    user = USERS[user_id]

    mapping = {
        "science": "🧬 Analyst",
        "programming": "🧠 Strategist",
        "language": "🌍 Communicator",
        "business": "💼 Leader",
        "creative": "🎨 Creator",
        "fitness": "🔥 Warrior",
        "logic": "♟ Mastermind"
    }

    main = user.get("main_interest")
    user["personality"] = mapping.get(main, None)


# =========================
# XP PROGRESS BAR
# =========================

def get_xp_progress(user_id):
    user = USERS[user_id]

    percent = int((user["xp"] / 300) * 10)
    bar = "█" * percent + "░" * (10 - percent)

    return f"{user['xp']}/300\n{bar}"


# =========================
# STREAK SYSTEM
# =========================

def update_streak(user_id):
    user = USERS[user_id]
    today = str(date.today())

    if user["last_activity"] == today:
        return

    if user["last_activity"] is None:
        user["streak"] = 1
    else:
        user["streak"] += 1

    user["last_activity"] = today


# =========================
# PRESTIGE SYSTEM
# =========================

def check_prestige(user_id):
    user = USERS[user_id]

    if user["level"] >= 25:
        user["prestige"] += 1
        user["level"] = 1
        user["xp"] = 0
        return True

    return False


# =========================
# TITLES SYSTEM
# =========================

TITLES = {
    "rookie": {
        "name": "🌱 Rookie",
        "description": "20 ta savolga javob berish",
        "condition": lambda u: u["total_questions"] >= 20
    },
    "divoman": {
        "name": "🔥 Divoman",
        "description": "10 kunlik streak qilish",
        "condition": lambda u: u["streak"] >= 10
    },
    "scholar": {
        "name": "📚 Scholar",
        "description": "3-levelga chiqish",
        "condition": lambda u: u["level"] >= 3
    },
    "century": {
        "name": "💯 Century Mind",
        "description": "100 ta savolga javob berish",
        "condition": lambda u: u["total_questions"] >= 100
    },
    "grinder": {
        "name": "⚡ Grinder",
        "description": "20 kunlik streak",
        "condition": lambda u: u["streak"] >= 20
    },
    "legend": {
        "name": "👑 Legend",
        "description": "10-levelga chiqish",
        "condition": lambda u: u["level"] >= 10
    },
    "brainiac": {
        "name": "🧠 Brainiac",
        "description": "200 ta savolga javob berish",
        "condition": lambda u: u["total_questions"] >= 200
    },
    "unstoppable": {
        "name": "🚀 Unstoppable",
        "description": "30 kunlik streak",
        "condition": lambda u: u["streak"] >= 30
    },
    "elite": {
        "name": "🥇 Elite",
        "description": "15-levelga chiqish",
        "condition": lambda u: u["level"] >= 15
    },
    "mythic": {
        "name": "🌌 Mythic",
        "description": "25-levelga chiqish",
        "condition": lambda u: u["level"] >= 25
    }
}


def check_titles(user_id):
    user = USERS[user_id]

    for key, value in TITLES.items():
        if value["condition"](user):
            if key not in user["titles"]:
                user["titles"].append(key)