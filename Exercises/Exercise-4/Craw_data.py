from pathlib import Path

def Craw_fun(directories, pattern):
    result = []
    for item in directories:
        item = Path(item)
        if item.is_file() and item.suffix.lower() == pattern.lower():
            result.append(item)
        elif item.is_dir():
            sub_items = list(item.iterdir())
            result.extend(Craw_fun(sub_items, pattern))
    return result

print()
