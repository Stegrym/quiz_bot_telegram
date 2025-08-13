import json
from peewee import *

db = SqliteDatabase("bot_database.db")


class JsonField(TextField):
	"""Создаём своё поле для хранения JSON объекта в строке"""

	def db_value(self, value):
		"""Преобразует объект в строку для базы данных"""
		if value is not None:
			return json.dumps(value)
		else:
			return None

	def python_value(self, value):
		"""Преобразует строку базы данных в объект"""
		if value is not None:
			return json.loads(value)
		else:
			return None


class BaseModel(Model):
	"""Базовая модель"""

	class Meta:
		database = db


class User(BaseModel):
	"""Модель пользователя"""

	id = IntegerField(primary_key=True)
	name = TextField()


class ErrorLog(BaseModel):
	"""Модель ошибок"""

	user = ForeignKeyField(User, backref='errors', null=True)
	created_at = DateTimeField(constraints=[SQL('DEFAULT CURRENT_TIMESTAMP')])
	error_type = TextField()
	message = TextField()


class GameData(BaseModel):
	"""Модель игровых данных

    user: Привязан к id из User.id\n
	count_answer:количество отвеченных вопросов\n
	count_correct_answer:количество верных ответов,\n
	game_difficulty:сложность игры\n
	"""

	user = ForeignKeyField(User, backref="game_data")
	count_answer = IntegerField()
	count_correct_answer = IntegerField()
	game_difficulty = TextField()
	history = JsonField(null=True, column_name='history')


def create_models():
	"""Создаёт в базе данных таблицы моделей"""
	with db:
		db.create_tables([User, ErrorLog, GameData])
