import requests


def get_question(user_data: int) -> list[dict]:
	"""
	Получает Вопросы и ответы к викторине в формате JSON.

	Выполняет GET запрос к API проверяет наличие ответа,
	составляет список картежей.
	:param
		user_data: GameData объект базы данных.
	:return:
	Выдаёт список со словарём информации о вопрос:
		'type': Тип ответа,\n
		'difficulty': Уровень сложности,\n
		'category': Категория вопроса,\n
		'question': Вопрос,\n
		'correct_answer': Правильный ответ,\n
		'incorrect_answers': список с неправильными ответами.
	:raise
		KeyError: Если ключ 'results' отсутствует
	"""

	BASE_URL = "https://opentdb.com/api.php"
	url_params = {
		"amount": 5,
		"difficulty": user_data.game_difficulty,
		"type": "boolean"
	}

	# Создаём Get запрос по URL и параметрам из базы данных
	response = requests.get(BASE_URL, params=url_params, timeout=5)
	response.raise_for_status()

	# Проверяем запрос
	response.raise_for_status()
	date = response.json()
	if "results" not in date:
		raise KeyError("Ключ 'results' отсутствует в ответе")

	return date["results"]
