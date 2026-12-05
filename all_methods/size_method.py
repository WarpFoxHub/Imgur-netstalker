from .base_method import FrameOfLogic
from colorama import Fore


class SizeMethod(FrameOfLogic):
    """Режим: работа до заданного объёма скачанного."""
    def __init__(self):
        super().__init__(
            Fore.GREEN +
            "\nWhat size of downloads you want?\n" +
            Fore.LIGHTBLUE_EX +
            "Enter number in megabytes: " +
            Fore.RESET)

    def _should_continue(self):
        """Продолжать, пока скачанный объём меньше лимита."""
        return self.result_size < self.limit

    def _limit_input(self):
        """Переводит введённые мегабайты в байты."""
        return float(self.raw_input) * 1024 * 1024
