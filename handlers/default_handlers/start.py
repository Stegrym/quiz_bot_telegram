from loader import bot
from database.crud import create_user, create_game_data
from telebot.types import Message


@bot.message_handler(commands=["start"])
def registration(message: Message):
	"""Создаёт пользователя в базе данных"""

	user_id = message.from_user.id
	user_name = message.from_user.full_name

	# Если имя пользователя буквы заменяем на Пользователь
	if user_name.isdigit():
		user_name = "Пользователь"

	# Создали пользователя в User
	success, user = create_user(user_id, user_name)
	if success:
		create_game_data(user_id)
		bot.send_message(user_id, f"Здравствуйте{user_name}!\nВы зарегистрированы ☑️️")
	else:
		bot.send_message(user_id, f"<b>{user.name}</b>\nВы уже зарегистрированы❕", parse_mode="html")

	bot.send_message(user_id, "Что бы узнать список доступных команд нажмите ➡️ /help")
