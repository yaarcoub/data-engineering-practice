import os
from downloader import download_file
download_uris = [
    "https://divvy-tripdata.s3.amazonaws.com/Divvy_Trips_2018_Q4.zip",
    "https://divvy-tripdata.s3.amazonaws.com/Divvy_Trips_2019_Q1.zip",
    "https://divvy-tripdata.s3.amazonaws.com/Divvy_Trips_2019_Q2.zip",
    "https://divvy-tripdata.s3.amazonaws.com/Divvy_Trips_2019_Q3.zip",
    "https://divvy-tripdata.s3.amazonaws.com/Divvy_Trips_2019_Q4.zip",
    "https://divvy-tripdata.s3.amazonaws.com/Divvy_Trips_2020_Q1.zip",
    "https://divvy-tripdata.s3.amazonaws.com/Divvy_Trips_2220_Q1.zip",
]





def main():
    if not os.path.exists("downloads"):
        os.makedirs("downloads",exist_ok=True)
    for url in download_uris:
        try:
            csv_files = download_file(url)
            print(f"Downloaded and extracted CSV files from {url}: {csv_files}")
        except ValueError as e:
            print(f"Error processing {url}: {e}")
        except Exception as e:
            print(f"Unexpected error processing {url}: {e}")


if __name__ == "__main__":
    main()
