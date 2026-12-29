import json
import pandas as pd
from pathlib import Path


def flatten_json(data, parent_key="", sep="_"):

    result = {}
    for key, value in data.items():
        new_key = f"{parent_key}{sep}{key}" if parent_key else key
        if isinstance(value, dict):
            result.update(flatten_json(value, new_key, sep))
        elif isinstance(value, list):
            if all(not isinstance(x, (dict, list)) for x in value):
                for i, element in enumerate(value):
                    result[f"{new_key}_{i}"] = element
            else:
                result[new_key] = value
        else:
            result[new_key] = value
    return result



def json_to_csv(json_path):

    json_path = Path(json_path)
    with open(json_path, "r", encoding="utf-8") as file:
        data = json.load(file)
    if isinstance(data, dict):
        data = [data]

    flattened_data = [
        flatten_json(record)
        for record in data
    ]

    df = pd.DataFrame(flattened_data)
    csv_path = json_path.with_suffix(".csv")
    df.to_csv(csv_path, index=False, encoding="utf-8-sig")

    return csv_path