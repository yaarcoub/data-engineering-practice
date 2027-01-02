import zipfile
import pandas as pd



def read_file(zip_file_path, chunksize=100_000):
    with zipfile.ZipFile(zip_file_path, 'r') as zip_ref:
        csv_name = zip_ref.namelist()[0]
        with zip_ref.open(csv_name) as file:
           return  pd.read_csv(file)
                



