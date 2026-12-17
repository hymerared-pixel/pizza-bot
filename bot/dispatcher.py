from bot.handler import Handler, HandlerStatus


class Dispatcher:
    def __init__(self) -> None:
        self._handlers: list[Handler] = []

    def add_handlers(self, *handlers: Handler) -> None:
        for handler in handlers:
            self._handlers.append(handler)

    async def dispatch(self, update: dict) -> None:
        for handler in self._handlers:
            if handler.can_handle(update):
                status = await handler.handle(update)
                if status == HandlerStatus.STOP:
                    break