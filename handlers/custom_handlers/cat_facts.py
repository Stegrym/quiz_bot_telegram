import requests
from loader import bot
from translate.my_translater import translate_text
from api.cat_facts_api import get_cat_facts
from telebot.types import Message
from database.crud import create_error_log


@bot.message_handler(commands=["cat_facts"])
def cat_facts(message: Message) -> None:
    """
    Получат случайный факт о кошках,
    переводит его и отправляет пользователю

    При возникновении ошибок сохраняет их
    в базу данных через error_log()

    :param message: запрос пользователя телеграмма
    """

    user_id = message.from_user.id
    error_text = False

    try:
        text = get_cat_facts()
        # Переводчик
        translated_text = translate_text(text)
        # Ответ
        bot.send_message(
            chat_id=user_id,
            text="Кото-факт! 😺\n\n" + translated_text)

    # Некорректный ответ от сервера
    except requests.exceptions.RequestException as error:
        create_error_log("HANDLERS_cat_facts", error, user_id)
        error_text = f"‼️Сервис -  кото-факты, временно не доступен\n😿Попробуйте через минуту /cat_facts"

    # API/Перевод, сломался
    except (ValueError, KeyError) as error:
        error_text = "‼️Ошибка данных сервера\nКоманда временно не доступна"
        create_error_log("HANDLERS_cat_facts", error, user_id)

    # Любая другая ошибка
    except Exception as error:
        error_text = "‼️Что-то пошло не так, попробуйте запустить позже🕐️"
        create_error_log("HANDLERS_cat_facts", error, user_id)

    # Если ошибка есть, то предупреждаем пользователя о поломке
    if error_text:
        bot.send_message(user_id, error_text)
