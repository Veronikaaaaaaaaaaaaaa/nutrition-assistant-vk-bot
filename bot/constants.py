# bot/constants.py

# Пол
GENDER_MALE = 1
GENDER_FEMALE = 2

GENDER_NAME_MAP = {
    GENDER_MALE: "Мужской",
    GENDER_FEMALE: "Женский"
}

# Обратное отображение (текст -> число) с учётом разных вариантов написания
GENDER_VALUE_MAP = {
    "мужской": GENDER_MALE,
    "муж": GENDER_MALE,
    "м": GENDER_MALE,
    "женский": GENDER_FEMALE,
    "жен": GENDER_FEMALE,
    "ж": GENDER_FEMALE,
}

# Цель
GOAL_WEIGHT_LOSS = 1
GOAL_MAINTENANCE = 2
GOAL_WEIGHT_GAIN = 3

GOAL_NAME_MAP = {
    GOAL_WEIGHT_LOSS: "Похудение",
    GOAL_MAINTENANCE: "Поддержание веса",
    GOAL_WEIGHT_GAIN: "Набор массы"
}

GOAL_VALUE_MAP = {
    "похудение": GOAL_WEIGHT_LOSS,
    "поддержание": GOAL_MAINTENANCE,
    "поддержание веса": GOAL_MAINTENANCE,
    "набор массы": GOAL_WEIGHT_GAIN,
    "набор": GOAL_WEIGHT_GAIN,
}

def map_gender(text: str) -> int | None:
    """Преобразует пользовательский ввод в числовой код пола, возвращает None если не распознано"""
    text_clean = text.strip().lower()
    return GENDER_VALUE_MAP.get(text_clean)

def map_goal(text: str) -> int | None:
    """Преобразует пользовательский ввод в числовой код цели"""
    text_clean = text.strip().lower()
    return GOAL_VALUE_MAP.get(text_clean)

def get_gender_name(gender_code: int) -> str:
    return GENDER_NAME_MAP.get(gender_code, "Не указан")

def get_goal_name(goal_code: int) -> str:
    return GOAL_NAME_MAP.get(goal_code, "Не указана")