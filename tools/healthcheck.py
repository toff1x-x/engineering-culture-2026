"""Перевірка живості сервісу.

    python3 tools/healthcheck.py http://127.0.0.1:8000

Стукає в /health і виходить з кодом 0, якщо відповідь 200 прийшла вчасно,
і з кодом 1 в усіх інших випадках: інший код, таймаут, нікого немає на порту.
"""

import sys
import urllib.error
import urllib.request

TIMEOUT_SECONDS = 3


def check(base_url: str) -> tuple[bool, str]:
    url = base_url.rstrip("/") + "/health"
    try:
        with urllib.request.urlopen(url, timeout=TIMEOUT_SECONDS) as response:
            status = response.status
    except urllib.error.HTTPError as error:
        status = error.code
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        reason = getattr(error, "reason", error)
        return False, f"{url} не відповідає: {reason}"
    if status == 200:
        return True, f"{url} живий"
    return False, f"{url} відповів {status}"


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("Використання: python3 tools/healthcheck.py http://127.0.0.1:8000", file=sys.stderr)
        return 2
    healthy, message = check(argv[1])
    print(("OK " if healthy else "FAIL ") + message, file=sys.stdout if healthy else sys.stderr)
    return 0 if healthy else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
