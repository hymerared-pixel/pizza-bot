import os
import json
import urllib.request
from sqlite_storage import SQLiteStorage

TOKEN = os.getenv('TELEGRAM_TOKEN')
BASE_URL = os.getenv('TELEGRAM_BASE_URL', 'https://api.telegram.org')

if not TOKEN:
    raise ValueError("Переменная окружения TELEGRAM_TOKEN обязательна!")

API_URL = f"{BASE_URL}/bot{TOKEN}/"
storage = SQLiteStorage()

PIZZAS = {
    'margherita': 'Маргарита',
    'pepperoni': 'Пепперони',
    'four_cheese': 'Четыре сыра',
    'hawaiian': 'Гавайская',
    'napoletano': 'Наполитано'
}

SIZES = {
    'small': 'Маленькая',
    'medium': 'Средняя',
    'large': 'Большая'
}

DRINKS = {
    'juice': 'Сок',
    'mors': 'Морс',
    'tea': 'Чай',
    'cola': 'Кола',
    'none': 'Без напитка'
}

def send_request(method, payload=None):
    """Отправка запроса к Telegram API через стандартную библиотеку urllib."""
    url = API_URL + method
    if payload:
        data = json.dumps(payload).encode('utf-8')
        req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})
    else:
        req = urllib.request.Request(url)
    try:
        with urllib.request.urlopen(req) as response:
            return json.loads(response.read().decode('utf-8'))
    except Exception as e:
        print(f"Ошибка при вызове {method}: {e}")
        return None

def get_keyboard(items):
    """Генерация inline-клавиатуры из словаря {callback_data: text}."""
    keyboard = []
    for cb_data, text in items.items():
        keyboard.append([{'text': text, 'callback_data': cb_data}])
    return {'inline_keyboard': keyboard}

def process_update(update):
    if 'message' in update:
        message = update['message']
        chat_id = message['chat']['id']
        user_id = message['from']['id']
        text = message.get('text', '')

        if text == '/start':
            storage.clear_order(user_id)
            payload = {
                'chat_id': chat_id,
                'text': 'Выберите пиццу:',
                'reply_markup': get_keyboard(PIZZAS)
            }
            send_request('sendMessage', payload)
        else:
            payload = {
                'chat_id': chat_id,
                'text': 'Неизвестная команда. Напишите /start для начала заказа.'
            }
            send_request('sendMessage', payload)

    elif 'callback_query' in update:
        callback = update['callback_query']
        callback_id = callback['id']
        user_id = callback['from']['id']
        message = callback['message']
        chat_id = message['chat']['id']
        message_id = message['message_id']
        data = callback['data']

        send_request('answerCallbackQuery', {'callback_query_id': callback_id})
        
        send_request('deleteMessage', {'chat_id': chat_id, 'message_id': message_id})

        if data in PIZZAS:
            storage.update_order(user_id, pizza=data)
            payload = {
                'chat_id': chat_id,
                'text': 'Выберите размер:',
                'reply_markup': get_keyboard(SIZES)
            }
            send_request('sendMessage', payload)

        elif data in SIZES:
            storage.update_order(user_id, size=data)
            payload = {
                'chat_id': chat_id,
                'text': 'Выберите напиток:',
                'reply_markup': get_keyboard(DRINKS)
            }
            send_request('sendMessage', payload)

        elif data in DRINKS:
            storage.update_order(user_id, drink=data)
            order = storage.get_order(user_id)
            
            pizza_text = PIZZAS.get(order['pizza'], 'Не выбрана')
            size_text = SIZES.get(order['size'], 'Не выбран')
            drink_text = DRINKS.get(order['drink'], 'Не выбран')
            
            total_text = f"Ваш заказ:\nПицца: {pizza_text}\nРазмер: {size_text}\nНапиток: {drink_text}"
            payload = {
                'chat_id': chat_id,
                'text': total_text
            }
            send_request('sendMessage', payload)
        else:
            send_request('sendMessage', {'chat_id': chat_id, 'text': 'Неизвестная кнопка. Напишите /start.'})


def main():
    print("Бот запущен...")
    offset = 0
    while True:
        payload = {
            'timeout': 30,
            'limit': 100,
            'offset': offset,
            'allowed_updates': ['message', 'callback_query']
        }
        updates = send_request('getUpdates', payload)
        
        if updates and updates.get('ok'):
            for update in updates['result']:
                offset = update['update_id'] + 1
                try:
                    process_update(update)
                except Exception as e:
                    print(f"Ошибка при обработке апдейта: {e}")

if __name__ == '__main__':
    main()