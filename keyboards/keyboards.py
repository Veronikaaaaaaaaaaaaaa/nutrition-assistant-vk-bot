from vk_api.keyboard import VkKeyboard, VkKeyboardColor

def get_start_keyboard():
    keyboard = VkKeyboard(one_time=True)
    keyboard.add_button("Новый расчет", color=VkKeyboardColor.POSITIVE)
    keyboard.add_button("Посмотреть историю", color=VkKeyboardColor.PRIMARY)
    keyboard.add_line()
    keyboard.add_button("Выход", color=VkKeyboardColor.NEGATIVE)
    return keyboard.get_keyboard()

def get_main_keyboard():
    """Главное меню"""
    keyboard = VkKeyboard(one_time=False)
    keyboard.add_button("Новый расчет", color=VkKeyboardColor.POSITIVE)
    keyboard.add_line()
    keyboard.add_button("Выход", color=VkKeyboardColor.NEGATIVE)
    return keyboard.get_keyboard()

def get_gender_keyboard():
    keyboard = VkKeyboard(one_time=True)
    keyboard.add_button("Мужской", color=VkKeyboardColor.PRIMARY)
    keyboard.add_button("Женский", color=VkKeyboardColor.PRIMARY)
    keyboard.add_line()
    keyboard.add_button("Выход", color=VkKeyboardColor.NEGATIVE)
    return keyboard.get_keyboard()

def get_exit_keyboard():
    keyboard = VkKeyboard(one_time=True)
    keyboard.add_button("Выход", color=VkKeyboardColor.NEGATIVE)
    return keyboard.get_keyboard()

def get_activity_keyboard():
    keyboard = VkKeyboard(one_time=True)
    keyboard.add_button("1", color=VkKeyboardColor.PRIMARY)
    keyboard.add_button("2", color=VkKeyboardColor.PRIMARY)
    keyboard.add_button("3", color=VkKeyboardColor.PRIMARY)
    keyboard.add_line()
    keyboard.add_button("4", color=VkKeyboardColor.PRIMARY)
    keyboard.add_button("5", color=VkKeyboardColor.PRIMARY)
    keyboard.add_button("Выход", color=VkKeyboardColor.NEGATIVE)
    return keyboard.get_keyboard()

def get_goal_keyboard():
    keyboard = VkKeyboard(one_time=True)
    keyboard.add_button("Похудение", color=VkKeyboardColor.PRIMARY)
    keyboard.add_button("Поддержание", color=VkKeyboardColor.PRIMARY)
    keyboard.add_button("Набор массы", color=VkKeyboardColor.PRIMARY)
    keyboard.add_line()
    keyboard.add_button("Выход", color=VkKeyboardColor.NEGATIVE)
    return keyboard.get_keyboard()

def get_returning_user_keyboard():
    keyboard = VkKeyboard(one_time=False)
    keyboard.add_button("Новый расчёт", color=VkKeyboardColor.POSITIVE)
    keyboard.add_line()
    keyboard.add_button("Посмотреть историю", color=VkKeyboardColor.PRIMARY)
    return keyboard.get_keyboard()

def get_show_old_result_keyboard():
    """После показа старого расчёта: 'Новый расчёт' и 'Выход' в разных строках"""
    keyboard = VkKeyboard(one_time=False)
    keyboard.add_button("Новый расчёт", color=VkKeyboardColor.POSITIVE)
    keyboard.add_line()
    keyboard.add_button("Выход", color=VkKeyboardColor.NEGATIVE)
    return keyboard.get_keyboard()