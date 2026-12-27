
import requests
import re
from datetime import datetime

def scrape(url):
    response = requests.get(url)
    if response.status_code == 200:
        html_content = response.content
        start = html_content.find(b"<tbody>")+ len(b"<tbody>")
        end = html_content.find(b"</tbody>")
        tbody_content = html_content[start:end]
        rows = tbody_content.split(b"<tr>")
        file_name = ""
        date_str = ""
        

        for row in rows:
            columns = re.split(b"<td[^>]*>", row)
            cells = [re.sub(b"<[^>]*>", b"", col).strip().decode("utf-8") for col in columns[1:]]
            if len(cells) >= 4:
                if not cells[0].lower().endswith(".csv"):
                    continue
                if file_name == "":
                    file_name = cells[0]
                    date_str = cells[1]
                    print(type(date_str))
                    continue
                current_date = datetime.strptime(date_str, "%Y-%m-%d %H:%M")
                new_date = datetime.strptime(cells[1], "%Y-%m-%d %H:%M")
                if new_date.timestamp() > current_date.timestamp()  or (new_date == current_date and cells[0] < file_name):
                    file_name = cells[0]
                    date_str = cells[1]
        return file_name           


                

        