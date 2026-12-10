# Note: API key is read from the OPENWEATHER_API_KEY environment variable. Run python weatherForecast.py 

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections import OrderedDict
from datetime import datetime, timedelta, timezone

from dotenv import load_dotenv

load_dotenv()  # reads OPENWEATHER_API_KEY from .env into the environment

API_URL = "https://api.openweathermap.org/data/2.5/forecast"
CITY = "Jakarta,ID"
DAYS = 5


def fetch_forecast(api_key: str) -> dict:
    params = urllib.parse.urlencode({"q": CITY, "appid": api_key, "units": "metric"})
    with urllib.request.urlopen(f"{API_URL}?{params}", timeout=10) as resp:
        return json.load(resp)


def daily_temperatures(data: dict) -> "OrderedDict[datetime, float]":
    """Group the 3-hour forecasts by local date and average them into one temperature per day."""
    tz = timezone(timedelta(seconds=data["city"]["timezone"]))
    today = datetime.now(tz).date()

    grouped: "OrderedDict" = OrderedDict()
    for item in data["list"]:
        local_dt = datetime.fromtimestamp(item["dt"], tz)
        if local_dt.date() <= today:  # start from tomorrow
            continue
        grouped.setdefault(local_dt.date(), []).append(item["main"]["temp"])

    return OrderedDict(
        (day, sum(temps) / len(temps)) for day, temps in list(grouped.items())[:DAYS]
    )


def main() -> None:
    api_key = os.getenv("OPENWEATHER_API_KEY")
    if not api_key:
        sys.exit("Error: OPENWEATHER_API_KEY not found. Add it to your .env file.")

    try:
        data = fetch_forecast(api_key)
    except urllib.error.HTTPError as e:
        sys.exit(f"API error {e.code}: {e.reason}")
    except urllib.error.URLError as e:
        sys.exit(f"Network error: {e.reason}")

    print("Weather Forecast:")
    for day, temp in daily_temperatures(data).items():
        print(f"{day:%a, %d %b %Y}: {temp:.2f}°C")


if __name__ == "__main__":
    main()