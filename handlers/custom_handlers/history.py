from loader import bot
from telebot.types import Message
from database.crud import get_user, get_game_data


@bot.message_handler(commands=["history"])
def give_history(message: Message):
	"""Берёт из базы данные о десяти последних отвеченных вопросах с их результатами"""

	user_id = message.from_user.id

	# Проверка, на наличие пользователя в БД
	if get_user(user_id) is None:
		bot.reply_to(message, "🔒Вы не зарегистрированы!\nНапишите /start")
		return

	# Получили данные пользователя из базы
	data = get_game_data(user_id)
	answers = data.count_answer
	# Проверка на ноль
	if answers == 0:
		bot.send_message(chat_id=message.from_user.id,
						 text="Игровых данных не найдено\nпопробуйте запустить игру -> /play", )
		return
	# Составления текста: Процент правильных ответов и список последних 10 вопросов
	correct_answers = data.count_correct_answer
	history = data.history
	player_stats = round(correct_answers / answers * 100)

	result = ""
	break_line = "~" * 30
	for user_number in range(len(history)):
		result += f"⬇️Вопрос: {user_number + 1}\n{history[user_number]}\n"

	text = (f"{break_line}\n"
			f"📝 За всё время игры вы ответили на {answers} вопросов\n"
			f"Из них на {correct_answers} верно, что составило {player_stats}%\n\n"
			f" История 10 последних вопросов\n"
			f"{break_line}\n\n"
			f"{result}\n")

	bot.send_message(chat_id=message.from_user.id,
					 text=text, )
