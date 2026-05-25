import vk_api
from vk_api.longpoll import VkLongPoll, VkEventType

from config import TOKEN
from bot.states import *
from services.calculations import calculate_all, get_activity_name
from bot.constants import map_gender, map_goal, get_gender_name, get_goal_name

from database.db import init_db
from database.crud import ensure_user_exists, save_questionnaire_and_report, get_reports_history, has_reports

from keyboards.keyboards import (
    get_start_keyboard,
    get_main_keyboard,
    get_gender_keyboard,
    get_exit_keyboard,
    get_activity_keyboard,
    get_goal_keyboard,
    get_returning_user_keyboard,
    get_show_old_result_keyboard,
)

vk_session = vk_api.VkApi(token=TOKEN)
vk = vk_session.get_api()
longpoll = VkLongPoll(vk_session)

print("Бот запущен...")
init_db()

user_states = {}
user_data = {}

def send_message(user_id, message, keyboard=None):
    params = {
        "user_id": user_id,
        "message": message,
        "random_id": 0
    }
    if keyboard:
        params["keyboard"] = keyboard
    vk.messages.send(**params)

for event in longpoll.listen():
    if event.type == VkEventType.MESSAGE_NEW and event.to_me:
        user_id = event.user_id
        text = event.text.strip().lower()
        print(f"{user_id}: {text}")

        if user_id not in user_states:
            user_states[user_id] = START
            user_data[user_id] = {}

        state = user_states[user_id]

        # ОБРАБОТКА ВЫХОДА (на любом этапе анкеты)
        if text == "выход" and state in [
            START, CONFIRM_SURVEY,
            WAITING_GENDER, WAITING_AGE, WAITING_HEIGHT,
            WAITING_WEIGHT, WAITING_ACTIVITY, WAITING_GOAL
        ]:
            send_message(
                user_id,
                "Хорошо! Если решите рассчитать нормы, я всегда здесь.\n"
                "Вы можете воспользоваться главным меню 👇",
                keyboard=get_returning_user_keyboard()
            )
            user_states[user_id] = START
            continue

        # История (все отчёты)
        if text in ["история", "посмотреть историю"]:
            reports = get_reports_history(user_id, limit=None)
            if not reports:
                send_message(
                    user_id,
                    "У вас пока нет сохранённых отчётов.\n"
                    "Нажмите «Новый расчёт», чтобы создать первый.",
                    keyboard=get_returning_user_keyboard()
                )
            else:
                msg = "ВАШИ РАСЧЕТЫ:\n"
                msg += f"----------------------------\n"
                for idx, r in enumerate(reports, 1):
                    date_str = r['created_at'].strftime("%d.%m.%Y %H:%M")
                    gender_text = get_gender_name(r['gender'])
                    goal_text = get_goal_name(r['goal'])
                    activity_text = get_activity_name(r['activity_factor'])
                    msg += f"РАСЧЕТ ОТ {date_str}\n"
                    msg += f"   👤 {gender_text}, {r['height']} см, {r['weight']} кг\n"
                    msg += f"   🎯 {goal_text}, 🏃 {activity_text}\n"
                    msg += f"   🔥 {r['calories']} ккал, 🥩 {r['protein']} г, 🥑 {r['fat']} г, 🍚 {r['carbs']} г\n"
                    msg += f"   💧 {r['water']} л, 📏 ИМТ {r['bmi']}\n"
                    msg += f"----------------------------\n"
                send_message(user_id, msg, keyboard=get_show_old_result_keyboard())
            continue


        # Меню-заглушка при текстовых командах "начать", "старт", "поехали", ""
        # Команды для показа главного меню (сброс состояния)
        if text in ["начать", "старт", "поехали","привет", "приветик"] and state not in [
            WAITING_GENDER, WAITING_AGE, WAITING_HEIGHT,
            WAITING_WEIGHT, WAITING_ACTIVITY, WAITING_GOAL
        ]:
            user_states[user_id] = START
            # Показываем приветствие в зависимости от наличия отчётов
            if has_reports(user_id):
                send_message(user_id, "Привет снова! 👋\n\nЧем могу помочь?", keyboard=get_returning_user_keyboard())
            else:
                send_message(
                    user_id,
                    "👋 Привет! Я бот-нутрициолог.\n\n"
                    "Я помогу рассчитать твои персональные нормы:\n"
                    "• калории\n"
                    "• белки, жиры, углеводы\n"
                    "• норму воды\n"
                    "• индекс массы тела (ИМТ)\n\n"
                    "Для начала нажми кнопку «Новый расчёт».",
                    keyboard=get_main_keyboard()
                )
            continue

        # Кнопка "Новый расчёт" – сразу запускаем анкету
        if text in ["новый расчёт","новый расчет","расчёт", "новый отчет"]  and state not in [
            WAITING_GENDER, WAITING_AGE, WAITING_HEIGHT,
            WAITING_WEIGHT, WAITING_ACTIVITY, WAITING_GOAL
        ]:
            user_data[user_id] = {}
            send_message(
                user_id,
                "Сейчас мы заполним небольшую анкету, на основе которой я составлю ваш персональный отчёт.\n\n"
                "Укажите ваш пол:",
                keyboard=get_gender_keyboard()
            )
            user_states[user_id] = WAITING_GENDER
            continue


        if state == CONFIRM_SURVEY:
            if text in ["да", "да 💚"]:
                user_data[user_id] = {}
                send_message(
                    user_id,
                    "Отлично! Начнём заполнение анкеты 😊\n\nУкажите ваш пол:",
                    keyboard=get_gender_keyboard()
                )
                user_states[user_id] = WAITING_GENDER
            else:
                send_message(
                    user_id,
                    "Пожалуйста, подтвердите готовность, нажав «Да» 💚 или «Выход»",
                    keyboard=get_start_keyboard()
                )
            continue

        # АНКЕТА
        # 1. Пол
        if state == WAITING_GENDER:
            gender_code = map_gender(text)
            if gender_code is not None:
                user_data[user_id]["gender"] = gender_code
                send_message(user_id, "Введите ваш возраст (число):", keyboard=get_exit_keyboard())
                user_states[user_id] = WAITING_AGE
            else:
                send_message(user_id, "Пожалуйста, выберите пол, нажав кнопку:\n«Мужской» или «Женский»",
                             keyboard=get_gender_keyboard())
            continue

        # 2. Возраст
        if state == WAITING_AGE:
            if not text.isdigit():
                send_message(user_id, "Возраст должен быть целым числом. Попробуйте ещё раз:",
                             keyboard=get_exit_keyboard())
                continue
            age = int(text)
            if age < 18 or age > 100:
                send_message(user_id, "Возраст должен быть от 18 до 100 лет. Повторите ввод:",
                             keyboard=get_exit_keyboard())
                continue
            user_data[user_id]["age"] = age
            send_message(user_id, "Введите ваш рост в сантиметрах (число):", keyboard=get_exit_keyboard())
            user_states[user_id] = WAITING_HEIGHT
            continue

        # 3. Рост
        if state == WAITING_HEIGHT:
            if not text.isdigit():
                send_message(user_id, "Рост должен быть целым числом. Попробуйте ещё раз:",
                             keyboard=get_exit_keyboard())
                continue
            height = int(text)
            if height < 100 or height > 250:
                send_message(user_id, "Рост должен быть от 100 до 250 см. Повторите ввод:",
                             keyboard=get_exit_keyboard())
                continue
            user_data[user_id]["height"] = height
            send_message(user_id, "Введите ваш вес в килограммах (можно дробный, например 70.5):",
                         keyboard=get_exit_keyboard())
            user_states[user_id] = WAITING_WEIGHT
            continue

        # 4. Вес
        if state == WAITING_WEIGHT:
            try:
                weight = float(text.replace(",", "."))
            except ValueError:
                send_message(user_id, "Вес должен быть числом. Попробуйте ещё раз:",
                             keyboard=get_exit_keyboard())
                continue
            if weight < 30 or weight > 300:
                send_message(user_id, "Вес должен быть от 30 до 300 кг. Повторите ввод:",
                             keyboard=get_exit_keyboard())
                continue
            user_data[user_id]["weight"] = weight
            send_message(
                user_id,
                "Выберите уровень активности:\n"
                "1 — Минимальная (сидячий образ жизни)\n"
                "2 — Лёгкая (1–3 тренировки в неделю)\n"
                "3 — Умеренная (3–5 тренировок)\n"
                "4 — Высокая (6–7 тренировок)\n"
                "5 — Очень высокая (спорт или физ. работа)",
                keyboard=get_activity_keyboard()
            )
            user_states[user_id] = WAITING_ACTIVITY
            continue

        # 5. Активность
        if state == WAITING_ACTIVITY:
            if text not in ["1", "2", "3", "4", "5"]:
                send_message(user_id, "Пожалуйста, выберите уровень активности, нажав кнопку от 1 до 5:",
                             keyboard=get_activity_keyboard())
                continue
            activity_map = {
                "1": 1.2,
                "2": 1.375,
                "3": 1.55,
                "4": 1.725,
                "5": 1.9
            }
            user_data[user_id]["activity"] = activity_map[text]
            send_message(
                user_id,
                "Выберите вашу цель:\n"
                "• Похудение\n"
                "• Поддержание веса\n"
                "• Набор массы",
                keyboard=get_goal_keyboard()
            )
            user_states[user_id] = WAITING_GOAL
            continue

        # 6. Цель и финальный отчёт
        if state == WAITING_GOAL:
            goal_code = map_goal(text)
            if goal_code is not None:
                user_data[user_id]["goal"] = goal_code
                report, results = calculate_all(user_data[user_id])
                ensure_user_exists(user_id)
                save_questionnaire_and_report(user_id, user_data[user_id], results)
                send_message(user_id, "Анкета успешно заполнена ✅\n\n")
                send_message(user_id, report, keyboard=get_returning_user_keyboard())
                user_states[user_id] = START
                print(f"Сохранён отчёт для {user_id}: {results}")
            else:
                send_message(user_id, "Пожалуйста, выберите цель, нажав одну из кнопок:",
                            keyboard=get_goal_keyboard())
            continue

        send_message(
            user_id,
            "Я вас не понял. Воспользуйтесь кнопками меню или напишите «Помощь».",
            keyboard=get_returning_user_keyboard()
        )