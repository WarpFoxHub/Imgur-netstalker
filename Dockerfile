FROM python:3.13-slim
LABEL org.opencontainers.image.source=https://github.com/WarpFoxHub/Imgur-netstalker
# Устанавливаем исправления безопасности для системных пакетов Debian
RUN apt-get update && apt-get upgrade -y && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# pip нужен только для установки зависимостей — потом удаляем его
# вместе со старыми библиотеками, которые лежат внутри него
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt \
 && pip uninstall -y pip

COPY . .

CMD ["python", "frame.py"]
