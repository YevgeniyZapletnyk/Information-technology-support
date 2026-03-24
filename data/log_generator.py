import random
from datetime import datetime, timedelta

LEVELS = ["INFO", "WARNING", "ERROR"]
MESSAGES = {
    "INFO": [
        "User login",
        "File uploaded",
        "Session started",
        "Request processed",
        "Connection established",
        "Backup completed"
    ],
    "WARNING": [
        "CPU usage high",
        "Memory usage increased",
        "Disk space low",
        "Slow response time",
        "Too many requests"
    ],
    "ERROR": [
        "Database connection failed",
        "Failed password attempt",
        "Service unavailable",
        "Timeout error",
        "Unauthorized access detected"
    ]
}

def generate_logs(count=200, output_file="fake_server_logs.txt"):
    start_time = datetime(2026, 3, 20, 10, 0, 0)

    with open(output_file, "w", encoding="utf-8") as f:
        for i in range(count):
            current_time = start_time + timedelta(seconds=i * random.randint(5, 20))
            level = random.choices(
                ["INFO", "WARNING", "ERROR"],
                weights=[70, 20, 10],
                k=1
            )[0]

            message = random.choice(MESSAGES[level])

            if level == "INFO":
                value = random.randint(50, 200)
            elif level == "WARNING":
                value = random.randint(250, 600)
            else:
                value = random.randint(700, 1200)

            if random.random() < 0.05:
                value = random.randint(3000, 10000)
                message = "Critical anomaly spike"

            log_line = f"{current_time.strftime('%Y-%m-%d %H:%M:%S')} {level} {message} {value}\n"
            f.write(log_line)

    print(f"Згенеровано {count} логів у файл: {output_file}")

if __name__ == "__main__":
    generate_logs()