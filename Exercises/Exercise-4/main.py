import pandas as pd
import json
from Craw_data import Craw_fun
from json_to_csv import json_to_csv


def main():
    list_files = Craw_fun(["data"], ".json")
    for file in list_files :
        json_to_csv(file)

if __name__ == "__main__":
    main()
