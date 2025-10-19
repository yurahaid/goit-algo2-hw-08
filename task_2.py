import random
from collections import deque
import time

class SlidingWindowRateLimiter:
    def __init__(self, window_size: int = 10, max_requests: int = 1):
        self._window_size = window_size
        self._max_requests = max_requests
        self._sent_messages: dict[str, deque] = {}


    def _cleanup_window(self, user_id: str, current_time: float) -> None:
        if self._sent_messages.get(user_id, None) is None:
            return

        while self._sent_messages[user_id]:
            sent_at = self._sent_messages[user_id].popleft()
            if current_time - sent_at < self._window_size:
                self._sent_messages[user_id].appendleft(sent_at)
                break

        if len(self._sent_messages[user_id]) == 0:
            del self._sent_messages[user_id]

    def can_send_message(self, user_id: str) -> bool:
        if self._sent_messages.get(user_id, None) is None:
            return True

        now = time.time()
        self._cleanup_window(user_id, now)

        return len(self._sent_messages.get(user_id, [])) < self._max_requests

    def record_message(self, user_id: str) -> bool:
        if not self.can_send_message(user_id):
            return False

        if self._sent_messages.get(user_id, None) is None:
            self._sent_messages[user_id] = deque()


        self._sent_messages[user_id].append(time.time())

        return True

    def time_until_next_allowed(self, user_id: str) -> float:
        now = time.time()
        self._cleanup_window(user_id, now)

        if self._sent_messages.get(user_id, None) is None:
            return 0.0

        if len(self._sent_messages[user_id]) < self._max_requests:
            return 0.0

        sent_at = self._sent_messages[user_id][0]
        time_until = sent_at + self._window_size - now

        if time_until < 0:
            return 0.0

        return time_until


def test_rate_limiter():
    # Створюємо rate limiter: вікно 10 секунд, 1 повідомлення
    limiter = SlidingWindowRateLimiter(window_size=10, max_requests=1)

    # Симулюємо потік повідомлень від користувачів (послідовні ID від 1 до 20)
    print("\\n=== Симуляція потоку повідомлень ===")
    for message_id in range(1, 11):
        # Симулюємо різних користувачів (ID від 1 до 5)
        user_id = message_id % 5 + 1

        result = limiter.record_message(str(user_id))
        wait_time = limiter.time_until_next_allowed(str(user_id))

        print(f"Повідомлення {message_id:2d} | Користувач {user_id} | "
              f"{'✓' if result else f'× (очікування {wait_time:.1f}с)'}")

        # Невелика затримка між повідомленнями для реалістичності
        # Випадкова затримка від 0.1 до 1 секунди
        time.sleep(random.uniform(0.1, 1.0))

    # Чекаємо, поки вікно очиститься
    print("\\nОчікуємо 4 секунди...")
    time.sleep(4)

    print("\\n=== Нова серія повідомлень після очікування ===")
    for message_id in range(11, 21):
        user_id = message_id % 5 + 1
        result = limiter.record_message(str(user_id))
        wait_time = limiter.time_until_next_allowed(str(user_id))
        print(f"Повідомлення {message_id:2d} | Користувач {user_id} | "
              f"{'✓' if result else f'× (очікування {wait_time:.1f}с)'}")
        # Випадкова затримка від 0.1 до 1 секунди
        time.sleep(random.uniform(0.1, 1.0))

if __name__ == "__main__":
    test_rate_limiter()
