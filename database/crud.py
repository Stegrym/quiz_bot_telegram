from .models import User, GameData, ErrorLog


# ~~~~~ GET ~~~~~
def get_user(user_id: int) -> User | None:
	"""Выдаёт пользователя по его id
	:param
		user_id: id пользователя для поиска.
	:return
		User: Если пользователь есть,
		None: Если данного пользователя нету в базе.
	"""

	return User.get_or_none(User.id == user_id)


def get_game_data(user_id: int) -> GameData:
	"""Выдаёт настройки игры для пользователя по его id
	:param
		user_id: id пользователя для поиска.
	:return GameData или None
	"""
	return GameData.get(GameData.user == user_id)


# ~~~~~ UPDATE ~~~~~
def update_history_game_data(user_id: int, entry: dict) -> None:
	"""
	Перезаписывает игровую историю для выбранного пользователя

	:param
		user_id: id пользователя
		entry: новая история игр
	:return: None
	"""
	# Можно добавить ответ успеха обновления данных
	game_data = GameData.get(user_id=user_id)
	game_data.history = entry
	game_data.save()


def update_game_data(user_id: int,
					 count_answer: int = None,
					 count_correct_answer: int = None,
					 game_difficulty: str = None) -> bool:
	"""
	Обновляет параметры игровых данных если они указанны

	:param
		user_id: id Пользователя необходим для поисках данных,\n
		count_answer: Количество отвеченных вопросов,\n
		count_correct_answer: Количество правильных ответов,\n
	   	game_difficulty: Игровая сложность.
	:return: True/False
	"""
	update_field = {}
	if count_answer is not None:
		update_field["count_answer"] = count_answer

	if count_correct_answer is not None:
		update_field["count_correct_answer"] = count_correct_answer

	if game_difficulty is not None:
		update_field["game_difficulty"] = game_difficulty

	if not update_field:
		return False
	# Обновление базы данных, выдаёт bool значение
	return GameData.update(**update_field).where(GameData.user_id == user_id).execute()


# ~~~~~ CREATE ~~~~~
def create_error_log(error_type, message, user_id=None) -> None:
	"""Сохраняет ошибку в базе данных

	:param
		message: Информация об ошибке,\n
		error_type: Описание текстом в каком блоке ошибка,\n
		user_id: Пользователь вызвавший ошибку,\n
	"""

	# Если пользователя нет, то сохраним None
	if user_id:
		user = get_user(user_id)
	else:
		user = user_id
	ErrorLog.create(user=user, error_type=error_type, message=message)


def create_user(user_id: int, user_name) -> (bool, User):
	"""Создаёт пользователя в таблице User базы данных, если его нет

	Сохранение ошибок через - create_error_log().

	:param
		user_id: id пользователя,\n
		user_name: имя пользователя для создания\n
	:return
		bool: True если пользователь создался, False если был уже в базе,\n
		User: Вернёт пользователя если он уже был в базе."""
	try:
		user, create = User.get_or_create(id=user_id,
										  name=user_name)
		return create, user
	except Exception as error:
		create_error_log("DATABASE_User", error, user_id)


def create_game_data(user_id: int) -> None:
	"""Создаёт пользователя в таблице GameData базы данных,
	 если его нет

	Сохранение ошибок через - create_error_log().

	:param
		user_id: id пользователя,
		user_name: имя пользователя для создания"""

	# Можно добавить проверку на создание user в базе..
	try:
		GameData.get_or_create(
			user=user_id,
			defaults={
				'count_answer': 0,
				'count_correct_answer': 0,
				'game_difficulty': "medium",
				'history': [],
			}
		)

	except Exception as error:
		create_error_log("DATABASE_GameData", error, user_id)
