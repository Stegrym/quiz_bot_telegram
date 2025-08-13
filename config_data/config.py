import os
from dotenv import load_dotenv, find_dotenv

if not find_dotenv():
    exit("Переменные окружения не загружены т.к отсутствует файл .env")
else:
    load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
RAPID_API_KEY = os.getenv("RAPID_API_KEY")
DEFAULT_COMMANDS = (
    ("start", "Регистрация 🔓"),
    ("play", "Игра - 'Правда или Ложь' ⚽"),
    ("game_setting", "Настройка игры ⚙"),
    ("history", "Последние 10 вопросов📋"),
    ("cat_facts", "Факты о котах 😺"),
    ("dog_photo", "Фото собаки 🐕"),
    ("help", "Список доступных команд ❓"),
)
