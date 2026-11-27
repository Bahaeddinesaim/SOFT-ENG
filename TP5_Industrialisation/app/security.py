from collections import deque
from time import monotonic


class RateLimiter:
    """Appliquer une fenêtre glissante à la clé partagée du processus."""

    def __init__(self) -> None:
        self.calls: deque[float] = deque()

    def allow(self, limit: int, window: int) -> bool:
        """Enregistrer un appel si le quota de la fenêtre le permet."""
        now = monotonic()
        while self.calls and now - self.calls[0] >= window:
            self.calls.popleft()
        if len(self.calls) >= limit:
            return False
        self.calls.append(now)
        return True
