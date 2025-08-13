from telebot.handler_backends import State, StatesGroup


class GameState(StatesGroup):
	"""Игровые состояния
	:arg
		difficulty: Для смены сложности,\n
		questions: Для хранения вопросов во время викторины\n"""

	difficulty = State()
	questions = State()
