from .base_method import FrameOfLogic
from colorama import Fore


class LinkCountMethod(FrameOfLogic):
    """Режим: работа до заданного количества файлов."""
    def __init__(self):
        super().__init__(
            Fore.GREEN +
            "\nHow many links would you like?\n" +
            Fore.LIGHTBLUE_EX +
            "Enter number: " +
            Fore.RESET)

    def _should_continue(self):
        """Продолжать, пока скачано меньше файлов, чем в лимите."""
        return self.result_downloads < self.limit

    def _limit_input(self):
        """Лимит — целое число файлов."""
        return int(self.raw_input)
