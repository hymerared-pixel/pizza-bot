from abc import ABC, abstractmethod
from enum import Enum


class HandlerStatus(Enum):
    CONTINUE = 1
    STOP = 2


class Handler(ABC):
    @abstractmethod
    def can_handle(self, update: dict) -> bool:
        """Умеет ли хэндлер обработать этот апдейт."""
        pass

    @abstractmethod
    async def handle(self, update: dict) -> HandlerStatus:
        """Обработка апдейта."""
        pass