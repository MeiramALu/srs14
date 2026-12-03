"""Логика сборки имени из потока предсказаний по кадрам."""
from config import NAME


class NameBuilder:
    """Буква принимается, если держится `hold` кадров подряд.
    Следующая буква (в т.ч. такая же) принимается после паузы/смены жеста.
    Принимается только та буква, что ожидается по имени (или любая, если strict=False)."""

    def __init__(self, target=NAME, hold=8, strict=True):
        self.target, self.hold, self.strict = target, hold, strict
        self.text, self._cur, self._cnt, self._armed = "", None, 0, True

    @property
    def done(self):
        return self.text == self.target

    def reset(self):
        self.text, self._cur, self._cnt, self._armed = "", None, 0, True

    def update(self, letter):
        """letter: предсказанная буква или None (рука не найдена). Возвращает True, если буква добавлена."""
        if letter != self._cur:
            self._cur, self._cnt = letter, 0
            self._armed = True  # смена жеста/пауза — можно принимать новую букву
        if letter is None or self.done:
            return False
        self._cnt += 1
        if self._cnt >= self.hold and self._armed:
            self._armed = False
            if not self.strict or letter == self.target[len(self.text)]:
                self.text += letter
                return True
        return False
