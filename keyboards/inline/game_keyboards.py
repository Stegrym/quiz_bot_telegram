from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton


def yes_no_mark_up() -> InlineKeyboardMarkup:
	"""Клавиатура ответов на вопрос
	кнопки:
		Правда : true_button,\n
		Ложь : false_button\n
	:return:InlineKeyboardMarkup
	"""

	keyboard = InlineKeyboardMarkup(row_width=2)

	yes_button = InlineKeyboardButton(text="👍 Правда", callback_data="answer_button_true")
	no_button = InlineKeyboardButton(text="👎 Ложь", callback_data="answer_button_false")

	keyboard.add(yes_button, no_button)
	return keyboard


def setting_mark_up() -> InlineKeyboardMarkup:
	"""Клавиатура настроек игры
	кнопки:
		сложность: "setting_difficulty"

	:return:InlineKeyboardMarkup
	"""

	keyboard = InlineKeyboardMarkup()
	difficulty_button = InlineKeyboardButton(text="сложность", callback_data="setting_difficulty")

	keyboard.add(difficulty_button)
	return keyboard

# ^_^
