import requests

URL = "https://dog.ceo/api/breeds/image/random"


def get_dog_photo() -> str:
	"""
	Получает ссылку на случайную картинку с собакой.

	Выполняет GET-запрос к API, проверяет успешность ответа
	и наличие обязательного ключа 'message'.

	:return:
		str: ссылка на картинку
	:raise
		KeyError: Если ключ 'message' отсутствует
	"""
	response = requests.get(URL, timeout=10)
	response.raise_for_status()
	data = response.json()

	if 'message' not in data:
		raise KeyError("Ключ 'message' отсутствует в ответе")

	return data['message']
