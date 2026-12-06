# My NetStalker

[![CI](https://github.com/WarpFoxHub/Imgur-netstalker/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/WarpFoxHub/Imgur-netstalker/actions/workflows/ci.yml)

A multithreaded command-line tool that finds and downloads random public images and videos from imgur.com. It generates random 7-character IDs, checks whether a file exists for each one, and saves whatever it finds.

This is an educational project, completed as a graduation project for the Codeby course. Its main focus is multithreading, thread synchronization, and treating the remote server politely (rate limiting).

## Features

- **Three stop modes:**
  - **Time** — run for a given number of seconds;
  - **Links count** — run until a given number of files is found;
  - **Target size** — run until the total downloaded size reaches a given limit (in MB).
- **Two content types:** videos (`.mp4`) and images (`.webp`).
- **Multithreading:** 1 to 5 threads (`ThreadPoolExecutor`).
- **Throttling:** a global 150 ms interval between requests, regardless of the number of threads (slot-reservation rate limiter).
- **HTTP 429 handling:** on a "Too Many Requests" response, all threads pause for a set time.
- **Network loss protection:** after 5 network errors in a row, all threads stop and the summary shows a warning.
- **Graceful exit** on Ctrl+C / Ctrl+D: all threads are signalled to stop, and the program exits once in-flight requests finish (up to ~5 s).
- **Summary statistics:** run time, number of files found, and folder size. When the run finishes, the downloads folder opens automatically (Windows / macOS / Linux desktop); inside a container, the program prints the folder path instead.

## Installation

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux / macOS:
source .venv/bin/activate

pip install -r requirements.txt
```

## Usage

Run the program from the project root, otherwise the `all_methods` package will not be found:

```bash
python frame.py
```

The program will then ask for:

1. the number of threads (1–5);
2. the stop mode (Time / Links count / Target size);
3. the content type (Video / Img);
4. the limit value (seconds, number of links, or megabytes).

Downloaded files are saved to `all_methods/downloads/`.

## Running with Docker

```bash
docker compose run --rm --build starter
```

- `run` attaches your terminal to the program, so you can answer its prompts.
- `--rm` removes the container after the program exits.
- `--build` rebuilds the image, so it always contains your latest code.

Downloaded files appear in the `downloads/` folder in the project root (mounted as a volume). Stopping the container with `docker stop` sends `SIGINT`, so the program exits the same graceful way as with Ctrl+C.

## Development

Install the development dependencies (pytest, flake8):

```bash
pip install -r requirements.txt -r requirements-dev.txt
```

Run the tests and the linter:

```bash
python -m pytest -v
python -m flake8
```

## CI

Every push to `main` and every pull request runs a GitHub Actions workflow (`.github/workflows/ci.yml`) with three jobs:

| Job | What it does |
|---|---|
| **Flake8** | Checks code style (PEP 8) |
| **Pytest** | Runs the tests; starts only if Flake8 passes |
| **Docker** | Builds the image and scans it with [Trivy](https://github.com/aquasecurity/trivy); fails on fixable `CRITICAL` or `HIGH` vulnerabilities |

To keep the image free of known fixable vulnerabilities, the Dockerfile installs Debian security updates (`apt-get upgrade`) and removes `pip` after installing dependencies.

## Project structure

```
frame.py                  — entry point: internet check, menu, mode selection
all_methods/
├── base_method.py        — FrameOfLogic base class: threads, throttling, 429, statistics
├── time_method.py        — "by time" mode
├── link_count_method.py  — "by number of links" mode
├── size_method.py        — "by size" mode
└── main_uses_funk.py     — utilities: URL generation, downloading, folder handling
tests/                    — pytest tests
Dockerfile                — container image
compose.yaml              — Docker Compose configuration
requirements.txt          — runtime dependencies
requirements-dev.txt      — development dependencies (pytest, flake8)
```

The modes follow the Template Method pattern: the shared work loop lives in `FrameOfLogic`, and subclasses override only `_should_continue()` (the stop condition) and `_limit_input()` (limit parsing).

## How throttling works

All threads share a single timestamp, `next_time`: the moment when the next request is allowed. Before each request, a thread holds a mutex and:

1. takes its start time as `max(now, next_time)`;
2. moves the shared timestamp forward by the interval (`0.15` s);
3. calculates how long it has to wait,

and then sleeps outside the critical section. This way, requests are evenly spaced no matter how many threads are running, and the lock is held for only microseconds.

On a 429 response, the timestamp is moved forward by the pause (using `max`, so simultaneous 429s do not add up), and all threads pause, not just the one that received the response.

## Configuration

Parameters are set in `FrameOfLogic.__init__` (`all_methods/base_method.py`):

| Parameter | Default | Purpose |
|---|---|---|
| `interval` | `0.15` | interval between requests, s |
| `pause_time` | `6.0` | pause after a 429 response, s |

## Known limitations

- **Soft limits.** Checking the limit and counting downloads happen at different moments, so with several threads the result can slightly exceed the limit (by up to `threads − 1` files). In Target size mode, the last file almost always goes past the limit.
- **In-flight requests.** Threads that have already reserved a slot or are waiting for a response will finish their current request after a stop or a 429 response (up to `threads − 1` requests).
- **A 429 response** counts as a sign of a live connection and resets the network error counter.

## Disclaimer

This project was created for educational purposes. Downloaded files are random content uploaded by imgur users: please respect [imgur's Terms of Service](https://imgur.com/tos) and the rights of the content owners.
