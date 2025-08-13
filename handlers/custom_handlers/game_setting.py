from loader import bot
from telebot.types import Message, CallbackQuery
from keyboards.inline.game_keyboards import setting_mark_up
from states.game_states import GameState
from database.crud import *

difficulty_dict = {
	"1": "easy",
	"2": "medium",
	"3": "hard",
	"easy": "легко",
	"medium": "нормально",
	"hard": "сложно"
}

text_pattern = ("Для выбора сложности введите число от 1 до 3 где:"
				"\n1 - легко, 2 - нормально, 3 - сложно")


@bot.message_handler(commands=["game_setting"])
def game_setting(message: Message) -> None:
	# Можно дополнять кнопками: Выбор темы викторины, количество вопросов...
	"""Меню игровых настроек:
	Выбор сложности - Меняет сложность, сохраняет в базу данных,
	"""
	user_id = message.from_user.id

	# Проверка, на наличие пользователя в БД
	if get_user(user_id) is None:
		bot.reply_to(message, "🔒Вы не зарегистрированы!\nНапишите /start")
		return

	data = get_game_data(user_id)
	difficulty = data.game_difficulty

	text = ("⚙Добро пожаловать в настройки викторины:\n"
			f"Тут вы можете поменять уровень сложности\n"
			f"Cейчас сложность = {difficulty_dict[difficulty]}")
	bot.send_message(chat_id=message.from_user.id,
					 text=text,  # "setting_difficulty"
					 reply_markup=setting_mark_up())


@bot.message_handler(state=GameState.difficulty)
def get_difficulty(callback: CallbackQuery):
	"""Обработка ответа пользователя по смене сложности.

	Проверяет правильность вводимых данных.
	Сохраняет новый уровень сложности"""

	user_id = callback.from_user.id
	chat_id = callback.chat.id

	user_input = callback.text

	# Проверка ответа
	if user_input.isdigit():
		if int(user_input) in range(1, 4):
			# Сохранили сложность, выдалии сообщение, удалили состояние
			new_difficulty = difficulty_dict[callback.text]
			update_game_data(user_id=user_id, game_difficulty=new_difficulty)
			bot.send_message(user_id, f"Новая сложность установлена на {difficulty_dict[new_difficulty]}")
			bot.delete_state(user_id, chat_id)
		# Ответ вне диапазона
		else:
			bot.send_message(chat_id, "⚠️️Ошибка!\nВводимое число, должно быть от 1 до 3")
	# Ответ не цифра
	else:
		bot.send_message(user_id, "⚠️Ошибка!\n" + text_pattern)


def change_difficulty(message):
	"""Запускает опрос выбора сложности"""

	user_id = message.from_user.id
	chat_id = message.message.chat.id

	bot.set_state(user_id, GameState.difficulty, chat_id)
	bot.send_message(user_id, text_pattern)


@bot.callback_query_handler(func=lambda callback: callback.data.startswith("setting_"))
def handler_setting_button(callback: CallbackQuery):
	"""Обработка кнопки выбора сложности"""
	if callback.data == "setting_difficulty":
		change_difficulty(callback)
