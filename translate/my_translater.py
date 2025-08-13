import asyncio
from googletrans import Translator
from database.crud import create_error_log


def translate_text(text: str) -> str | None:
    """Обёртка для вызова асинхронной функции перевода
    с отлавливанием и сохранением ошибок

    :return
        str: Переведённый текст
        False: Если возникла ошибка"""

    try:
        return asyncio.run(async_to_sync(text))
    except Exception as error:
        create_error_log("translate", error)
        return None


async def async_to_sync(text: str) -> str:
    """Запускает асинхронные запросы на перевод текст"""

    # На данный момент, это простой и БЕСПЛТАНЫЙ вариант googletranslate
    async with Translator() as translator:
        result = await translator.translate(text, dest='ru')
        # удаляем странные символы ответа google
        result = result.text.replace('\u200b', '')
        return result
