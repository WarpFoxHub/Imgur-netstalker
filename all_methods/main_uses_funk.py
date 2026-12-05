"""Вспомогательные функции: проверка сайта, ссылки, скачивание."""
import os
import random
import string
import requests
import platform
import subprocess
from pathlib import Path
from colorama import Fore

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36"
}


def check_web_availability():
    """Проверяет доступность imgur.com. Возвращает True или None."""
    try:
        resp = requests.head('https://imgur.com', headers=HEADERS, timeout=5)

    except requests.exceptions.RequestException:
        print("Connection error")
        return None

    if not (200 <= resp.status_code < 400):
        print("\nService unavailable")
        return None
    else:
        print("\n.....site available. " +
              Fore.RED +
              "Starting stalking!" +
              Fore.RESET)
        return True


def open_folder(path: str):
    """Открывает переданную папку в файловом менеджере ОС."""
    if not os.path.exists(path):
        print("Folder does not exist")
        return

    system_name = platform.system()

    if system_name == "Windows":
        os.startfile(path)
    elif system_name == "Darwin":
        subprocess.run(["open", path])
    elif system_name == "Linux":
        try:
            subprocess.run(["xdg-open", path])
        except FileNotFoundError:
            print(f"Files saved to: {path}")
    else:
        print("Operating system not supported")


def random_string_video():
    """Создаёт ссылку на случайное видео.
    Возвращает кортеж (url, id), id используется как имя файла.
    """
    n = random.choices(string.ascii_letters + string.digits, k=7)
    st = 'https://i.imgur.com/' + ''.join(n) + '_lq.mp4'
    return st, ''.join(n)


def random_string_img():
    """Создаёт ссылку на случайное изображение.
    Возвращает кортеж (url, id), id используется как имя файла.
    """
    n = random.choices(string.ascii_letters + string.digits, k=7)
    st = ('https://i.imgur.com/' +
          ''.join(n) + '_d.webp?maxwidth=520&shape=thumb&fidelity=high')
    return st, ''.join(n)


def content_langs(filepath):
    """Возвращает размер файла на диске в байтах."""
    return os.path.getsize(filepath)


def make_folder(folder):
    """Создаёт папку рядом с модулем (если её нет) и возвращает путь."""
    scripts_dir = Path(__file__).resolve().parent
    new_folder = scripts_dir / folder
    new_folder.mkdir(parents=True, exist_ok=True)
    return new_folder


def download_video(req_get, filename, folder_path):
    """Сохраняет видео на диск чанками и возвращает размер файла.
    Сама закрывает переданный ответ.
    """
    filepath = os.path.join(folder_path, f"{filename}video.mp4")
    with req_get as response:
        response.raise_for_status()
        with open(filepath, 'wb') as file:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    file.write(chunk)
    print('Download complete')
    return content_langs(filepath)


def download_img(req_get, filename, folder_path):
    """Сохраняет изображение на диск и возвращает размер файла.
    Сама закрывает переданный ответ.
    """
    filepath = os.path.join(folder_path, f"{filename}img.webp")
    with req_get as response:
        response.raise_for_status()
        with open(filepath, 'wb') as file:
            file.write(response.content)
    print('Download complete')
    return content_langs(filepath)
