import html
from requests.exceptions import RequestException
from loader import bot
from api.game_api import get_question
from database.crud import *
from keyboards.inline.game_keyboards import *
from translate.my_translater import *
from states.game_states import GameState
from telebot.types import Message, CallbackQuery


@bot.message_handler(commands=["play"])
def game_menu(message: Message):  # Принцип единственной ответственности вышел из чата(стоило сделать папку game_logic)
	"""
	Проверяет создание BD,
	запускает игру
	"""
	user_id = message.from_user.id
	chat_id = message.chat.id

	# Проверка на наличие пользователя в базе
	if User.get_or_none(User.id == user_id) is None:
		bot.reply_to(message, "🔒Вы не зарегистрированы!\nНапишите /start")
		return

	# ~~~~~~ Игровые функции ~~~~~~
	@bot.callback_query_handler(func=lambda callback: callback.data.startswith("answer_"))
	def yes_no_buttons(callback: CallbackQuery):
		"""Обработка кнопок ответов пользователя на вопросы
		всё, что начинается на 'answer_'"""

		if callback.data == "answer_button_true":
			check_answer("ПРАВДА")
		elif callback.data == "answer_button_false":
			check_answer("ЛОЖЬ")

	@bot.message_handler(state=GameState.questions)
	def send_question():
		"""Выводит на экран один вопрос от викторины и клавиатур
		открывает хранилище состояний, берёт текущий id вопроса и сам вопрос.
		Сохраняет id сообщения, что бы удалить клавиатуру после ответа"""

		# Обращается в состояния за вопросом, и индексом текущего вопроса
		with bot.retrieve_data(user_id, chat_id) as data:
			bot.delete_message(chat_id, data["message_id"])
			index = data["index"]
			question = data["question"][index][0]

			# Выводим вопрос c клавиатурой, сохраняем id сообщения
			msg = bot.send_message(chat_id=user_id, text=f"➡️Вопрос:\n{question}", reply_markup=yes_no_mark_up())
			data["message_id"] = msg.id

	def save_answer(text: str, point: int):  # user: CallbackQuery
		"""Сохраняет в базу данных, вопрос с ответом об пользователя.

		Проверяет количество хранимых данных в базе,
		если их более 9 заменят самый старый, на новые данные.
		если менее 9 то добавлят новые в конец списка
		:param
			text: текст вопроса, правильный ответ и ответ пользователя.
			point: количество балов за ответ на вопрос
		"""

		# Обращаемся к базе данных
		player = GameData.get(user=user_id)
		count_answer = 1 + player.count_answer
		count_correct_answer = point + player.count_correct_answer

		update_game_data(user_id,
						 count_answer=count_answer,
						 count_correct_answer=count_correct_answer
						 )

		history = player.history
		# Если вопросов в списке 10 удаляет самый старый
		if len(history) > 9:
			history.pop(0)

		# Сохраняет последний вопрос
		history.append(text)
		update_history_game_data(user_id, history)

	def check_answer(user_answer: str):  # message: CallbackQuery
		"""Проверяет правильность ответа,
		 запускает функцию сохранения ответа,
		 запускает следующий вопрос если остались вопросы в хранилище состояний.
		 :param user_answer : Ответ пользователя
		"""

		game_finish = False
		break_line = "~" * 30

		# Берём ответ из состояний
		with bot.retrieve_data(user_id, chat_id) as data:
			index = data["index"]
			question = data["question"][index][0]
			correct_answer = data["question"][index][1]
			data["index"] += 1

			# Если вопросы закончились, завершаем игру
			if data["index"] > 4:
				bot.delete_message(chat_id, data["message_id"])
				game_finish = True

		# Проверка ответа
		if user_answer == correct_answer:
			text = f"✅ Поздравляю, вы ответили правильно!"
			point = 1
		else:
			text = f"❌ Сожалею, вы ошиблись ответив {user_answer}"
			point = 0
		# Вывод для пользователя
		message_text = f"{question}\n\n{text}\n📒Правильный ответ был: {correct_answer}\n{break_line}"
		bot.send_message(user_id, message_text)
		save_answer(message_text, point)

		# Проверка, на окончание игры
		if game_finish:
			# Удаляем состояния
			bot.send_message(user_id,
							 "Игра окончена!\nЧто бы начать новую -> /play \nЧто бы узнать результаты -> /history")
			bot.delete_state(user_id, chat_id)
		else:
			send_question()

	def request_processing(user_id):
		"""
		Получает от API текст вопросов,
		Переводит вопросы и ответы на Русский язык,
		Сохраняет полученные данные в хранилище состояний бота

		:param user_id: id пользователя
		:return:True: Если перевод и сохранение успешно,
		False: Если в процессе выявлены ошибки.
		"""

		true_or_false = {
			"True": "ПРАВДА",
			"False": "ЛОЖЬ"
		}
		question_list = list()
		error_text = False
		game_data = get_game_data(user_id)
		try:
			# Получили и обработали API
			response = get_question(game_data)
			for item in response:
				question = html.unescape(item["question"])
				answer = item["correct_answer"]

				translate_question = translate_text(question)

				if translate_question is None:
					raise ValueError("Перевод не корректен")

				question_list.append((translate_question, true_or_false[answer]))

			# Сохраняем данные в состояния пользователя
			with bot.retrieve_data(user_id, chat_id) as data:
				data["question"] = question_list
				data["index"] = 0
			# Подтверждаем удачное выполнение всех операций..
			return True
		# Некорректный ответ от сервера
		except RequestException as error:
			create_error_log("Api_game", error, user_id)
			error_text = f"‼️Сервис - Викторины, временно не доступен\n😿Попробуйте через минуту /play"

		# API сломался
		except (ValueError, KeyError) as error:
			create_error_log("Api_game", error, user_id)
			error_text = "‼️Ошибка данных сервера или перевода\nКоманда временно не доступна"
		# Любая другая ошибка
		except Exception as error:
			error_text = "‼️Что-то пошло не так, попробуйте запустить позже🕐️"
			create_error_log("HANDLERS_game", error, user_id)

		if error_text:
			bot.send_message(user_id, error_text)
		return False

	# ~~~~~ Запуск игрового процесса ~~~~~

	# Стартовое меню
	user = get_user(user_id)
	text = (f"<i>{user.name}</i>\n👋 Добро пожаловать в игру - '<b>Правда или Ложь</b>'\n"
			"Вам предстоит ответить на 5 вопросов\n")
	bot.send_message(
		chat_id=user_id,
		text=text,
		parse_mode="html",
	)

	# Сообщение о загрузке игры
	bot.set_state(user_id, GameState.questions, chat_id)
	with bot.retrieve_data(user_id, chat_id) as data:
		msg = bot.send_message(user_id, "🕐 Загрузка игрового процесса")
		data["message_id"] = msg.id

	# Если с вопросами всё хорошо, продолжаем игру
	game_ready = request_processing(user_id)
	if game_ready:
		send_question()
