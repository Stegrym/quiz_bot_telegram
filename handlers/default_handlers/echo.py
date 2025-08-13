from telebot.types import Message
from loader import bot


@bot.message_handler(state=None)
def bot_echo(message: Message):
	"""Обработка неизвестных команд от пользователя"""

	text = (f"❗Команды:  '<b>{message.text}</b>'  нету в списке доступных команд\n"
			f"Уточните вводимый текст, или обратитесь к списку доступных команд ➡️ /help")

	bot.send_message(message.from_user.id, text, parse_mode="html")
