import requests


def internet_available(timeout: float = 3.0) -> bool:
    try:
        requests.get("https://www.google.com", timeout=timeout)
        return True
    except requests.RequestException:
        return False
