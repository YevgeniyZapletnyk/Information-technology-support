import os

def validate_file(path):
    if not os.path.exists(path):
        raise FileNotFoundError("Файл не знайдено")
    if os.path.getsize(path) == 0:
        raise ValueError("Файл порожній")
