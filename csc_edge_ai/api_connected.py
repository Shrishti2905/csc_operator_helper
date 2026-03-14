import requests


def api_connected(url: str = "https://www.google.com", timeout: float = 3.0) -> bool:
    try:
        requests.get(url, timeout=timeout)
        return True
    except requests.RequestException:
        return False
