import requests

URL = "https://catfact.ninja/fact?max_length=140"


def get_cat_facts() -> dict:
    """
    Получает случайный факт о кошках с внешнего API.

    Выполняет GET-запрос к API, проверяет успешность ответа
    и наличие обязательного ключа 'fact'.

    :return
        dict: ответ от API в виде JSON
    :raise
        KeyError: Если ключ 'fact' отсутствует
    """
    response = requests.get(URL, timeout=10)
    response.raise_for_status()
    data = response.json()

    if 'fact' not in data:
        raise KeyError("Ключ 'fact' отсутствует в ответе")
    return data['fact']
