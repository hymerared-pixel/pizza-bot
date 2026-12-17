import asyncio
from sqlite_storage import SQLiteStorage
from bot import telegram_bot_api
from bot.handler import Handler, HandlerStatus

PIZZA_LABELS = {
    "margherita": "Маргарита",
    "pepperoni": "Пепперони",
    "four_cheese": "Четыре сыра",
    "hawaiian": "Гавайская",
    "napoletano": "Наполитано",
}

SIZE_LABELS = {
    "small": "Маленькая",
    "medium": "Средняя",
    "large": "Большая",
}

DRINK_LABELS = {
    "juice": "Сок",
    "mors": "Морс",
    "tea": "Чай",
    "cola": "Кола",
    "none": "Без напитка",
}


def make_keyboard(labels: dict[str, str]) -> dict:
    return {
        "inline_keyboard": [
            [{"text": label, "callback_data": code}]
            for code, label in labels.items()
        ]
    }


class CallbackHandler(Handler):
    def __init__(self, storage: SQLiteStorage):
        self.storage = storage

    def can_handle(self, update: dict) -> bool:
        return "callback_query" in update

    async def handle(self, update: dict) -> HandlerStatus:
        cq = update["callback_query"]
        chat_id = cq["message"]["chat"]["id"]
        message_id = cq["message"]["message_id"]
        callback_id = cq["id"]
        user_id = cq["from"]["id"]
        data = cq.get("data", "")

        if data in PIZZA_LABELS:
            self.storage.update_order(user_id, pizza=data)
            next_text = "Выберите размер:"
            next_keyboard = make_keyboard(SIZE_LABELS)

        elif data in SIZE_LABELS:
            self.storage.update_order(user_id, size=data)
            next_text = "Выберите напиток:"
            next_keyboard = make_keyboard(DRINK_LABELS)

        elif data in DRINK_LABELS:
            self.storage.update_order(user_id, drink=data)
            order = self.storage.get_order(user_id)

            pizza_label = PIZZA_LABELS.get(order.get("pizza"), "—")
            size_label = SIZE_LABELS.get(order.get("size"), "—")
            drink_label = DRINK_LABELS.get(order.get("drink"), "—")

            next_text = (
                "Ваш заказ:\n"
                f"Пицца: {pizza_label}\n"
                f"Размер: {size_label}\n"
                f"Напиток: {drink_label}"
            )
            next_keyboard = None

        else:
            try:
                await telegram_bot_api.answer_callback_query(callback_id)
            except Exception:
                pass
            return HandlerStatus.STOP

        await asyncio.gather(
            telegram_bot_api.delete_message(
                chat_id=chat_id,
                message_id=message_id,
            ),
            telegram_bot_api.send_message(
                chat_id=chat_id,
                text=next_text,
                reply_markup=next_keyboard,
            ),
            telegram_bot_api.answer_callback_query(
                callback_query_id=callback_id,
            ),
        )
        return HandlerStatus.STOP