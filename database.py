from datetime import date

# ================= BASIC STORAGE =================

USERS = {}
ACCOUNTS = {}

# =================================================
# ================= USER SYSTEM ===================
# =================================================

def get_user(user_id: int):
    """
    Foydalanuvchini olish.
    Agar mavjud bo‘lmasa yaratadi.
    """

    if user_id not in USERS:
        USERS[user_id] = {
            "xp": 0,
            "level": 1,
            "streak": 0,
            "last_daily": None
        }

    return USERS[user_id]


# =================================================
# ================= XP SYSTEM =====================
# =================================================

def add_xp(user_id: int, amount: int):
    """
    XP qo‘shish va levelni tekshirish
    """
    user = get_user(user_id)
    user["xp"] += amount

    # Level system (har 500 XP = 1 level)
    user["level"] = user["xp"] // 500 + 1

    return user


# =================================================
# ================= DAILY SYSTEM ==================
# =================================================

def can_do_daily(user_id: int):
    """
    Foydalanuvchi bugungi daily ni bajarganmi tekshiradi
    """
    user = get_user(user_id)
    today = str(date.today())

    return user["last_daily"] != today


def complete_daily(user_id: int, success: bool):
    """
    Daily quest tugagandan keyin chaqiriladi
    """
    user = get_user(user_id)
    today = str(date.today())

    user["last_daily"] = today

    if success:
        user["streak"] += 1
        add_xp(user_id, 100)
    else:
        user["streak"] = 0

    return user


# =================================================
# ================= PROFILE INFO ==================
# =================================================

def get_profile_text(user_id: int):
    user = get_user(user_id)

    return (
        f"👤 Profilingiz\n\n"
        f"⭐ XP: {user['xp']}\n"
        f"🏆 Level: {user['level']}\n"
        f"🔥 Streak: {user['streak']}\n"
    )