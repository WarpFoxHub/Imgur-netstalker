import time
from .base_method import FrameOfLogic
from colorama import Fore


class TimeMethod(FrameOfLogic):
    """Режим: работа в течение заданного числа секунд."""
    def __init__(self):
        super().__init__(
            Fore.GREEN +
            "\nHow long would you like to download?\n" +
            Fore.LIGHTBLUE_EX +
            "Enter in seconds: " +
            Fore.RESET)

    def _should_continue(self):
        """Продолжать, пока не наступил дедлайн."""
        return time.monotonic() < self.limit

    def _limit_input(self):
        """Превращает введённые секунды в момент окончания работы."""
        return time.monotonic() + int(self.raw_input)
