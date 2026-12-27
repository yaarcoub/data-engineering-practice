import requests
import pandas
import os
from Scraping import scrape


def main():
    url = "https://www.ncei.noaa.gov/data/local-climatological-data/access/2021/"
    if not os.path.exists("downloads"):
        os.makedirs("downloads", exist_ok=True)
    file_name = scrape(url)
    url = url + file_name

    try:
       respond = requests.get(url)
       respond.raise_for_status()
       file_path = os.path.join("downloads", file_name)
       with open(file_path, "wb") as f:
           f.write(respond.content)
       data = pandas.read_csv(file_path)
       print(data.head())   
       data["HourlyDryBulbTemperature"] = pandas.to_numeric(data["HourlyDryBulbTemperature"], errors='coerce')
       if data["HourlyDryBulbTemperature"].notna().sum() == 0:
         raise ValueError("No usable temperature values found.")
       highest_temp = data["HourlyDryBulbTemperature"].max()
       matching_records = data[
       data["HourlyDryBulbTemperature"] == highest_temp
        ]
       print(f"Highest temperature recorded: {highest_temp}")
       print("Matching records:")
       print(matching_records)

    except requests.exceptions.RequestException as e:
        print(f"Error downloading {url}: {e}")
        raise       


if __name__ == "__main__":
    main()
