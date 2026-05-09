import json
import os


def save_report(df, path):
    _, extension = os.path.splitext(str(path))
    extension = extension.lower()

    if extension == ".json":
        records = df.to_dict(orient="records")
        with open(path, "w", encoding="utf-8") as file:
            json.dump(records, file, ensure_ascii=False, indent=2)
        return

    df.to_csv(path, index=False)
