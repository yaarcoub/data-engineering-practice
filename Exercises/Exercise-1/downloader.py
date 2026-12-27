import os
from urllib.parse import urlparse
import requests
import zipfile





def download_file(url):
    filename = os.path.basename(urlparse(url).path)

    if not filename :
        raise ValueError(f"Invalid URL: {url}. Cannot extract filename.") 
    if not filename.endswith(".zip"):
        raise ValueError(f"Invalid URL: {url}. Only ZIP files can be downloaded.")
    filepath = os.path.join("downloads", filename)
    if os.path.exists(filepath):
            print(f"{filename} already exists. Skipping download.")
            return
    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()
        with open(filepath, "wb") as f:
            
            f.write(response.content)
        csv_files = []
        with zipfile.ZipFile(filepath, "r") as zip_file:
            
            for name in zip_file.namelist():
                if name.lower().endswith(".csv") :
                    if ".." in name or name.startswith("/") or name.startswith("\\"):
                        raise ValueError(f"Invalid file path in ZIP file: {name}.")

                    zip_file.extract(name, "downloads")
                    csv_files.append(name)
        if not csv_files:
            os.remove(filepath)
            raise ValueError(f"No CSV files found in the ZIP file downloaded from {url}.")
        os.remove(filepath) 
        return csv_files
    except zipfile.BadZipFile:
        if os.path.exists(filepath):
            os.remove(filepath)
        raise ValueError(f"Downloaded file from {url} is not a valid ZIP file.")
    except requests.exceptions.RequestException as e:
        if os.path.exists(filepath):
            os.remove(filepath)
        print(f"Error downloading {url}: {e}")
        raise