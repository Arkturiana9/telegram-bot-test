import telebot
import requests
from telebot import types
import os

token = os.environ.get('BOT_TOKEN')  # Токен будем хранить в переменных окружения
bot = telebot.TeleBot(token)

prompt_requested = False

@bot.message_handler(commands=['start'])
def handle_start(message):
    markup = types.ReplyKeyboardMarkup(row_width=2)
    itembtn1 = types.KeyboardButton('Сгенерировать изображение')
    itembtn2 = types.KeyboardButton('Задать вопрос')
    markup.add(itembtn1, itembtn2)
    bot.send_message(chat_id=message.chat.id, text="Выберите один из вариантов:", reply_markup=markup)

@bot.message_handler(func=lambda message: message.text == 'Сгенерировать изображение')
def handle_image_generation(message):
    global prompt_requested
    prompt_requested = True
    bot.send_message(chat_id=message.chat.id, text="Введите описание изображения (промпт)")

@bot.message_handler(func=lambda message: message.text == 'Задать вопрос')
def handle_chat_with_laura(message):
    global prompt_requested
    prompt_requested = False
    bot.send_message(chat_id=message.chat.id, text="Привет, я gpt, спроси что-нибудь")

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    if prompt_requested:
        process_prompt(message)
    else:
        process_message(message)

def process_prompt(message):
    prompt = message.text
    bot.send_message(chat_id=message.chat.id, text="Генерирую изображение, подождите...")
    image_path = generate_image(prompt)
    if image_path:
        with open(image_path, 'rb') as photo:
            bot.send_photo(chat_id=message.chat.id, photo=photo, caption=f"Изображение по запросу: {prompt}")
    else:
        bot.send_message(chat_id=message.chat.id, text="Не удалось сгенерировать изображение. Попробуйте еще раз.")

def generate_image(prompt):
    try:
        url = f"https://image.pollinations.ai/prompt/{prompt}"
        response = requests.get(url)
        if response.status_code == 200:
            image_path = "generated_image.jpg"
            with open(image_path, "wb") as f:
                f.write(response.content)
            return image_path
        else:
            return None
    except Exception as e:
        print(f"Ошибка при генерации изображения: {str(e)}")
        return None

def process_message(message):
    user_message = message.text
    answer = textModel(user_message)
    bot.send_message(chat_id=message.chat.id, text=answer)

def textModel(message):
    result = evaluate(message)
    return result

def evaluate(user_prompt):
    import urllib.parse
    system_prompt = "Ты полезный помощник"
    params = {
        "model": "openai",
        "seed": 42,
        "system": system_prompt
    }
    encoded_prompt = urllib.parse.quote(user_prompt)
    encoded_system = urllib.parse.quote(params["system"])
    url = f"https://text.pollinations.ai/{encoded_prompt}"
    query_params = {k: v for k, v in params.items() if k != "system"}
    query_params["system"] = encoded_system
    try:
        response = requests.get(url, params=query_params)
        response.raise_for_status()
        return response.text
    except requests.exceptions.RequestException as e:
        return f"Ошибка при запросе: {e}"

if __name__ == '__main__':
    print("Бот запущен...")
    bot.polling(none_stop=True)