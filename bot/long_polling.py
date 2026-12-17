import asyncio
from bot import telegram_bot_api
from bot.dispatcher import Dispatcher


def get_user_id(update: dict):
    if "message" in update and "from" in update["message"]:
        return update["message"]["from"].get("id")
    if "callback_query" in update and "from" in update["callback_query"]:
        return update["callback_query"]["from"].get("id")
    return None


async def start_long_polling(dispatcher: Dispatcher) -> None:
    offset = 0
    user_locks: dict[int, asyncio.Lock] = {}

    async def process_update(update: dict) -> None:
        user_id = get_user_id(update)
        if user_id is None:
            await dispatcher.dispatch(update)
            return

        lock = user_locks.setdefault(user_id, asyncio.Lock())
        async with lock:
            await dispatcher.dispatch(update)

    while True:
        updates = await telegram_bot_api.get_updates(
            offset=offset,
            timeout=30,
            limit=100,
            allowed_updates=["message", "callback_query"],
        )
        if updates:
            offset = updates[-1]["update_id"] + 1
            for update in updates:
                asyncio.create_task(process_update(update))