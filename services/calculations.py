# services/calculations.py

def calculate_bmr(gender, weight, height, age):
    """
    Расчет базового обмена веществ (BMR) по формуле Миффлина-Сан Жеора.
    gender: 1 - мужской, 2 - женский
    """
    if gender == 1:
        bmr = 10 * weight + 6.25 * height - 5 * age + 5
    else:
        bmr = 10 * weight + 6.25 * height - 5 * age - 161
    return round(bmr, 2)

def calculate_calories(bmr, activity_factor, goal):
    """
    Расчет суточной нормы калорий.
    activity_factor - числовой коэффициент (1.2, 1.375, ...)
    goal: 1 - похудение, 2 - поддержание, 3 - набор массы
    """
    calories = bmr * activity_factor
    if goal == 1:
        calories *= 0.85
    elif goal == 3:
        calories *= 1.15
    return round(calories, 2)

def calculate_bju(calories):
    """Расчет БЖУ в граммах"""
    proteins = (calories * 0.30) / 4
    fats = (calories * 0.25) / 9
    carbs = (calories * 0.45) / 4
    return {
        "proteins": round(proteins, 2),
        "fats": round(fats, 2),
        "carbs": round(carbs, 2)
    }

def calculate_water(weight, activity_factor):
    """Норма воды с учётом активности (30 мл/кг * коэффициент)"""
    base_water_ml = weight * 30
    adjusted_ml = base_water_ml * activity_factor
    return round(adjusted_ml / 1000, 1)  # в литрах

def calculate_bmi(weight, height):
    """Индекс массы тела (вес в кг, рост в см)"""
    height_m = height / 100
    bmi = weight / (height_m ** 2)
    return round(bmi, 2)

def get_activity_name(activity_factor):
    mapping = {
        1.2: "Минимальная",
        1.375: "Лёгкая",
        1.55: "Умеренная",
        1.725: "Высокая",
        1.9: "Очень высокая"
    }
    return mapping.get(activity_factor, "Неизвестная")

def interpret_bmi(bmi):
    """Интерпретация ИМТ"""
    if bmi < 18.5:
        return ("📉 У вас наблюдается недостаточная масса тела.\n\n"
                "Рекомендуется обратить внимание на питание "
                "и проконсультироваться со специалистом.")
    elif 18.5 <= bmi < 25:
        return ("✅ Ваш ИМТ находится в пределах нормы.\n\n"
                "Это может говорить о сбалансированном "
                "соотношении роста и массы тела.")
    elif 25 <= bmi < 30:
        return ("📈 У вас наблюдается избыточная масса тела.\n\n"
                "Рекомендуется обратить внимание "
                "на уровень физической активности и питание.")
    else:
        return ("⚠️ Ваш ИМТ соответствует диапазону ожирения.\n\n"
                "Рекомендуется консультация специалиста.")

def generate_report_from_results(user_info, results):
    """Формирует текстовый отчёт с интерпретацией ИМТ"""
    from bot.constants import get_gender_name, get_goal_name
    gender_name = get_gender_name(user_info["gender"])
    goal_name = get_goal_name(user_info["goal"])
    activity_name = get_activity_name(user_info["activity"])

    cal = results["calories"]
    cal_min = round(cal * 0.95)
    cal_max = round(cal * 1.05)

    protein = results["protein"]
    protein_min = round(protein * 0.95)
    protein_max = round(protein * 1.05)

    fat = results["fat"]
    fat_min = round(fat * 0.95)
    fat_max = round(fat * 1.05)

    carbs = results["carbs"]
    carbs_min = round(carbs * 0.95)
    carbs_max = round(carbs * 1.05)

    water = results["water"]
    water_min = round(water * 0.95, 1)
    water_max = round(water * 1.05, 1)

    bmi = results["bmi"]
    bmi_interpretation = interpret_bmi(bmi)  # получаем текст интерпретации

    report = (
        "Ваши персональные результаты 📊\n\n"
        f"🔥 Норма калорий:\n{cal_min}–{cal_max} ккал\n\n"
        f"🥩 Белки:\n{protein_min}–{protein_max} г\n\n"
        f"🥑 Жиры:\n{fat_min}–{fat_max} г\n\n"
        f"🍚 Углеводы:\n{carbs_min}–{carbs_max} г\n\n"
        f"💧 Норма воды:\n{water_min}–{water_max} л\n\n"
        f"📏 Индекс массы тела (ИМТ): {bmi}\n"
        f"{bmi_interpretation}\n\n"
        f"🏃 Активность: {activity_name}\n"
        f"🎯 Цель: {goal_name}\n\n"
        "Рекомендации носят информационный характер "
        "и не заменяют консультацию специалиста."
    )
    return report

def calculate_all(user_info):
    """
    Выполняет все расчёты и возвращает (report_text, results_dict)
    user_info: словарь с ключами gender, age, height, weight, activity, goal
    """
    gender = user_info["gender"]
    age = user_info["age"]
    height = user_info["height"]
    weight = user_info["weight"]
    activity_factor = user_info["activity"]
    goal = user_info["goal"]

    bmr = calculate_bmr(gender, weight, height, age)
    calories = calculate_calories(bmr, activity_factor, goal)
    bju = calculate_bju(calories)
    water = calculate_water(weight, activity_factor)
    bmi = calculate_bmi(weight, height)

    results = {
        "calories": round(calories),
        "protein": round(bju["proteins"], 1),
        "fat": round(bju["fats"], 1),
        "carbs": round(bju["carbs"], 1),
        "water": round(water, 1),
        "bmi": bmi
    }

    report = generate_report_from_results(user_info, results)
    return report, results
