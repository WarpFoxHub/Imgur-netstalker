"""Базовый класс с общей логикой поиска и скачивания."""
from . import main_uses_funk as m
import time
import concurrent.futures
import threading
from colorama import Fore
import requests


class FrameOfLogic:
    """Общий процесс работы: потоки, троттлинг, 429, статистика.
    Подклассы обязаны переопределить _should_continue() и _limit_input().
    """

    def __init__(self, prompt):
        self.prompt = prompt
        self.folder_path = m.make_folder("downloads")
        self.result_downloads = 0
        self.result_size = 0
        self.time_taken = 0
        self.make_url = None
        self.expected_type = None
        self.download = None
        self.limit = None
        self.lock = threading.Lock()
        self.raw_input = None
        self.re_attempt = 0
        self.stop_event = threading.Event()

        self.time_lock = threading.Lock()
        self.next_time = 0.0
        self.interval = 0.15
        self.pause_time = 6.0

    def _should_continue(self):
        """Условие продолжения работы (переопределяется в подклассе)."""
        raise NotImplementedError

    MODES = {'1': (m.random_string_video, 'video/mp4', m.download_video),
             '2': (m.random_string_img, 'image/webp', m.download_img), }

    def get_page_text(self, url):
        """Делает запрос и возвращает (Content-Type, ответ) или None.
        Ответ открыт со stream=True — его обязательно нужно закрыть.
        """
        try:
            resp = requests.get(url, headers=m.HEADERS, timeout=5,
                                allow_redirects=False, stream=True)
            return resp.headers.get('Content-Type', ""), resp
        except requests.exceptions.RequestException as e:
            if not self.stop_event.is_set():
                print(f"request error: {e}")
            return None

    def _wait_turn(self):
        """Ждёт своей очереди: запросы идут не чаще раза в self.interval.
        Слот резервируется под локом, сон происходит вне лока.
        """
        with self.time_lock:
            now = time.monotonic()
            my_slot = max(now, self.next_time)
            self.next_time = my_slot + self.interval
            wait = my_slot - now

        if wait > 0:
            time.sleep(wait)

    def _back_off(self, response):
        """При коде 429 сдвигает общую метку, тормозя все потоки.
        Возвращает True, если пришёл код 429.
        """
        if response.status_code == 429:
            with self.time_lock:
                pause_t = time.monotonic() + self.pause_time
                self.next_time = max(pause_t, self.next_time)
            return True
        return False

    def _check_attempt(self):
        """Считает сетевые ошибки подряд, после 5 останавливает потоки.
        Вызывать только под self.lock.
        """
        self.re_attempt += 1
        if self.re_attempt >= 5 and not self.stop_event.is_set():
            print("Too many attempts to reconnect, stopping all threads")
            self.stop_event.set()

    def worker(self):
        """Цикл одного потока: url, ожидание, запрос, скачивание."""
        while not self.stop_event.is_set() and self._should_continue():

            url, filename = self.make_url()
            self._wait_turn()

            res = self.get_page_text(url)
            with self.lock:
                if res is None:
                    self._check_attempt()
                    continue
                self.re_attempt = 0
            content_type, response = res
            if self._back_off(response):
                print(f"Got 429 code, waiting {self.pause_time} seconds")
                response.close()
                continue

            if self.expected_type in content_type:

                size = self.download(response, filename, self.folder_path)
                with self.lock:
                    print(Fore.GREEN + "GOOD!" + Fore.RESET + " --> ", url)
                    self.result_downloads += 1
                    self.result_size += size
            else:
                response.close()
                print(url)

    def serc_process(self, threads_amount):
        """Запускает потоки и выводит ошибки, с которыми они упали.
        Возвращает (время работы, число файлов, размер в байтах).
        """
        start = time.perf_counter()

        with (concurrent.futures.ThreadPoolExecutor(max_workers=threads_amount)
              as executor):
            futures = [executor.submit(self.worker)
                       for _ in range(threads_amount)]

            try:
                for future in concurrent.futures.as_completed(futures):
                    try:
                        future.result()
                    except Exception as e:
                        print(f"Thread ended with error: {e}")
            except KeyboardInterrupt:
                # Ctrl+C получает только главный поток: сообщаем рабочим
                # потокам, что пора остановиться, иначе with будет ждать
                # их до достижения лимита.
                print("\nStopping threads...")
                self.stop_event.set()
                raise

        end = time.perf_counter()
        self.time_taken = end - start
        return self.time_taken, self.result_downloads, self.result_size

    def _limit_input(self):
        """Преобразует self.raw_input в лимит (переопределяется)."""
        raise NotImplementedError

    def ask_limit(self):
        """Запрашивает лимит, пока ввод не станет корректным."""
        while True:
            self.raw_input = input(f"{self.prompt}").strip()
            try:
                return self._limit_input()
            except ValueError:
                print("Wrong input")

    def main(self, threads_amount):
        """Диалог с пользователем, запуск потоков и вывод итогов."""
        prompt_string = (Fore.GREEN + '\nWhat would you like to download?' +
                         Fore.RESET + '\n1)Video\n2)Img\n' +
                         Fore.LIGHTBLUE_EX + '\nEnter number of your choice:' +
                         Fore.RESET)
        while True:
            if (user_input := input(prompt_string).strip()) in self.MODES:
                (self.make_url,
                 self.expected_type,
                 self.download) = self.MODES[user_input]
                break
            else:
                print("Wrong input")

        self.limit = self.ask_limit()
        if m.check_web_availability() is None:
            return None
        self.serc_process(threads_amount)
        if self.stop_event.is_set():
            print(Fore.RED +
                  "Stopped early due to connection errors" +
                  Fore.RESET)

        print('\n' + '=' * 50 + '\n')
        hours = self.time_taken // 3600
        minutes = (self.time_taken % 3600) // 60
        seconds = self.time_taken % 60
        str_time = f"{int(hours):02d}:{int(minutes):02d}:{int(seconds):02d}"
        print(Fore.MAGENTA +
              f"{'Ready for:':15}{str_time}\n"
              f"{'Links found:':15}{self.result_downloads}\n"
              f"{'Folder size:':15}{self.result_size / (1024 * 1024):.2f}MB" +
              Fore.RESET)

        return m.open_folder(self.folder_path)
