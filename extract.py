import requests

URL = "https://api.frankfurter.dev/v1/latest"


def fetch_rates():
    response = requests.get(URL, timeout=10)
    response.raise_for_status()
    return response.json()


if __name__ == "__main__":
    data = fetch_rates()
    print(data["date"], data["base"])
    for currency, rate in data["rates"].items():
        print(currency, rate)