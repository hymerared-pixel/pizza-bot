from sqlite_storage import SQLiteStorage
from bot import telegram_bot_api
from bot.handler import Handler, HandlerStatus

PIZZAS = {
    "margherita": "Маргарита",
    "pepperoni": "Пепперони",
    "four_cheese": "Четыре сыра",
    "hawaiian": "Гавайская",
    "napoletano": "Наполитано",
}


def pizza_keyboard() -> dict:
    return {
        "inline_keyboard": [
            [{"text": label, "callback_data": code}]
            for code, label in PIZZAS.items()
        ]
    }


class StartCommand(Handler):
    def __init__(self, storage: SQLiteStorage):
        self.storage = storage

    def can_handle(self, update: dict) -> bool:
        msg = update.get("message")
        return isinstance(msg, dict) and msg.get("text") == "/start"

    async def handle(self, update: dict) -> HandlerStatus:
        msg = update["message"]
        chat_id = msg["chat"]["id"]
        user_id = msg["from"]["id"]

        self.storage.clear_order(user_id)

        await telegram_bot_api.send_message(
            chat_id=chat_id,
            text="Выберите пиццу:",
            reply_markup=pizza_keyboard(),
        )
        return HandlerStatus.STOP