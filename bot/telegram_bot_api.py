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