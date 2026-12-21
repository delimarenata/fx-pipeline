import requests

URL = "https://api.frankfurter.dev/v2/providers/ecb/rates"


def fetch_rates(start="2026-10-01"):
    params = {"from": start, "base": "EUR"}
    response = requests.get(URL, params=params, timeout=30)
    response.raise_for_status()
    return response.json()


if __name__ == "__main__":
    data = fetch_rates()
    print(len(data), "records")
    print(data[:3])