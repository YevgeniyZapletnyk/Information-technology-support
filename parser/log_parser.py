import pandas as pd
import re

def parse_log(file_path):
    data = []

    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            match = re.match(r"(\S+ \S+) (\w+) (.+) (\d+)", line.strip())
            if match:
                date, level, msg, value = match.groups()
                data.append([date, level, msg, int(value)])

    if not data:
        raise ValueError("Empty or invalid log file")

    df = pd.DataFrame(data, columns=["date", "level", "message", "value"])
    df["level_code"] = df["level"].map({"INFO": 1, "WARNING": 2, "ERROR": 3})
    df["msg_len"] = df["message"].apply(len)

    return df