"""Точка входа My NetStalker: проверка сети, меню и запуск режима."""
import socket
import pyfiglet
from colorama import Fore
from all_methods.time_method import TimeMethod
from all_methods.link_count_method import LinkCountMethod
from all_methods.size_method import SizeMethod


def internet_available(host='1.1.1.1', port=53, timeout=3):
    """Проверяет базовое соединение с интернетом.
    Returns:
        bool: True, если удалось подключиться к host:port.
    """
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        print("No internet connection")
        return False


def menu():
    """Показывает заставку, спрашивает число потоков и режим работы."""
    print(pyfiglet.figlet_format("My NetStalker", font="big"))
    print(Fore.GREEN + "\nOur target is imgur.com")

    prompt_string = ("\nHow many threads would you like?\n" +
                     Fore.LIGHTBLUE_EX +
                     "Enter the number between 1 and 5: " +
                     Fore.RESET)
    while True:
        threads = input(prompt_string).strip()
        try:
            threads = max(1, min(int(threads), 5))
            break
        except ValueError:
            print(Fore.RED + "Invalid number" + Fore.RESET)

    prompt_string2 = (Fore.GREEN + "\nChoose method:\n" + Fore.RESET +
                      "1) Time\n"
                      "2) Links count\n"
                      "3) Target size\n\n" + Fore.LIGHTBLUE_EX +
                      "Enter number of your choice: " + Fore.RESET)

    while True:
        if (method := input(prompt_string2).strip()) not in ("1", "2", "3"):
            print(Fore.RED + "Invalid method" + Fore.RESET)
        else:
            break

    return method, threads


def process():
    """Проверяет интернет и запускает выбранный режим работы."""
    if not internet_available():
        return None

    method, threads = menu()

    METHODS = {"1": TimeMethod, "2": LinkCountMethod, "3": SizeMethod}

    cls = METHODS.get(method)
    cls().main(threads)


def main():
    """Запускает программу и обрабатывает выход по Ctrl+C / Ctrl+D."""
    try:
        process()
    except (KeyboardInterrupt, EOFError):
        print("\nClosing program after Ctrl+C/Ctrl+D")


if __name__ == '__main__':
    main()
