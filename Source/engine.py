import json


def load_map(filename):
    """Đọc bản đồ JSON thành một từ điển Python."""
    with open(filename, encoding="utf-8") as file:
        return json.load(file)
