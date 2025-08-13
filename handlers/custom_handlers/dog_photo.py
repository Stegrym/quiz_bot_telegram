import requests
from loader import bot
from api.dog_photo_api import get_dog_photo
from database.crud import create_error_log
from telebot.types import Message


@bot.message_handler(commands=["dog_photo"])
def dog_photo(message: Message) -> None:
	"""
	Получает ссылку на картинку собак,
	выводит пользователю картинку в теле-боте

	При возникновении ошибок сохраняет их
	в базу данных через error_log()

	:param message: запрос пользователя телеграмма
	"""

	user_id = message.from_user.id
	error_text = False

	try:
		link_dog_photo = get_dog_photo()
		bot.send_photo(user_id, link_dog_photo)

	# Некорректный ответ от сервера
	except requests.exceptions.RequestException as error:
		error_text = f"‼️Сервис - фото собаки, временно не доступен\n😿Попробуйте через минуту /dog_photo"
		create_error_log("HANDLERS_dog_photo", error, user_id)

	# API/Перевод, сломался
	except (ValueError, KeyError) as error:
		error_text = "‼️Ошибка данных сервера\nКоманда временно не доступна"
		create_error_log("HANDLERS_dog_photo", error, user_id)

	# Любая другая ошибка
	except Exception as error:
		error_text = "‼️Что-то пошло не так, попробуйте запустить позже🕐️"
		create_error_log("HANDLERS_dog_photo", error, user_id)

	# Если ошибка есть, то предупреждаем пользователя о поломке
	if error_text:
		bot.send_message(user_id, error_text)
