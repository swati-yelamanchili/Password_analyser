import hashlib

try:
    import requests
except ImportError:
    requests = None


def check_breach(password):
    if requests is None:
        return -1

    sha1 = hashlib.sha1(password.encode("utf-8")).hexdigest().upper()
    prefix = sha1[:5]
    suffix = sha1[5:]

    url = "https://api.pwnedpasswords.com/range/" + prefix

    try:
        response = requests.get(url, timeout=5)
    except requests.RequestException:
        return -1

    if response.status_code != 200:
        return -1

    for line in response.text.splitlines():
        h, separator, count = line.partition(":")
        if separator == ":" and h == suffix:
            return int(count)

    return 0
