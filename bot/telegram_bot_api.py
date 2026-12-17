import os
import aiohttp

_session: aiohttp.ClientSession | None = None


def get_api_url() -> str:
    token = os.environ["TELEGRAM_TOKEN"]
    base_url = os.environ.get(
        "TELEGRAM_BASE_URL", "https://api.telegram.org"
    ).rstrip("/")
    return f"{base_url}/bot{token}"


def get_session() -> aiohttp.ClientSession:
    global _session
    if _session is None or _session.closed:
        _session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=None)
        )
    return _session


async def send_request(method: str, **params) -> dict:
    payload = {k: v for k, v in params.items() if v is not None}
    session = get_session()
    async with session.post(f"{get_api_url()}/{method}", json=payload) as resp:
        data = await resp.json()
        if not data.get("ok"):
            raise RuntimeError(f"Telegram API error: {data}")
        return data["result"]


async def get_updates(
    offset: int = 0,
    timeout: int = 30,
    limit: int = 100,
    allowed_updates: list[str] | None = None,
):
    if allowed_updates is None:
        allowed_updates = ["message", "callback_query"]
    return await send_request(
        "getUpdates",
        offset=offset,
        timeout=timeout,
        limit=limit,
        allowed_updates=allowed_updates,
    )


async def send_message(chat_id: int, text: str, reply_markup: dict | None = None):
    params = {"chat_id": chat_id, "text": text}
    if reply_markup is not None:
        params["reply_markup"] = reply_markup
    return await send_request("sendMessage", **params)


async def delete_message(chat_id: int, message_id: int):
    return await send_request(
        "deleteMessage",
        chat_id=chat_id,
        message_id=message_id,
    )


async def answer_callback_query(callback_query_id: str):
    return await send_request(
        "answerCallbackQuery",
        callback_query_id=callback_query_id,
    )
