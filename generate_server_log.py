import random
from datetime import datetime, timedelta

LOG_FILE = "server.log"
TOTAL_LINES = 50000

ips = [f"192.168.1.{i}" for i in range(1, 50)]
methods = ["GET", "POST", "PUT"]
paths = ["/", "/login", "/home", "/dashboard", "/api/data"]
status_codes = [200, 200, 200, 404, 403, 500]  # more success, some errors

start_time = datetime.now() - timedelta(days=1)

with open(LOG_FILE, "w") as f:
    for i in range(TOTAL_LINES):
        # 2% corrupted lines
        if random.random() < 0.02:
            f.write("CORRUPTED LOG ENTRY WITHOUT FORMAT\n")
            continue

        timestamp = (start_time + timedelta(seconds=i)).strftime("%Y-%m-%d %H:%M:%S")
        ip = random.choice(ips)
        method = random.choice(methods)
        path = random.choice(paths)
        status = random.choice(status_codes)

        log_line = f"{timestamp} {ip} {method} {path} {status}\n"
        f.write(log_line)

print(f"Generated {TOTAL_LINES} lines in server.log")
