import re
import logging
import pandas as pd
import matplotlib.pyplot as plt
from io import BytesIO
import base64
from datetime import datetime
import webbrowser
import os

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------
LOG_FILE = "server.log"
REPORT_FILE = "dashboard_report.html"

LOG_PATTERN = re.compile(
    r"(?P<timestamp>\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})\s+"
    r"(?P<ip>\d+\.\d+\.\d+\.\d+)\s+"
    r"(?P<method>GET|POST|PUT|DELETE)\s+.*\s+"
    r"(?P<status>\d{3})"
)

# --------------------------------------------------
# LOGGING SETUP
# --------------------------------------------------
logging.basicConfig(
    filename="log_analyzer_execution.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

# --------------------------------------------------
# PARSE LOG FILE
# --------------------------------------------------
def parse_log_file():
    records, total, invalid = [], 0, 0
    with open(LOG_FILE, "r", encoding="utf-8", errors="ignore") as file:
        for line in file:
            total += 1
            match = LOG_PATTERN.search(line)
            if match:
                records.append(match.groupdict())
            else:
                invalid += 1
    return pd.DataFrame(records), total, invalid

# --------------------------------------------------
# ANALYZE DATA
# --------------------------------------------------
def analyze_data(df):
    df["status"] = df["status"].astype(int)
    error_df = df[df["status"] >= 400]
    return (
        error_df,
        error_df["status"].value_counts(),
        error_df["ip"].value_counts().head(5)
    )

# --------------------------------------------------
# GENERATE BAR & PIE CHARTS
# --------------------------------------------------
def generate_charts(error_freq):
    colors = ["#1e3c72", "#e63946", "#f4a261", "#2a9d8f", "#8e44ad"]

    plt.figure()
    error_freq.plot(kind="bar", color=colors)
    plt.title("HTTP Error Distribution")
    plt.xlabel("Error Code")
    plt.ylabel("Count")
    plt.tight_layout()
    buf1 = BytesIO()
    plt.savefig(buf1, format="png")
    plt.close()

    plt.figure()
    plt.pie(
        error_freq.values,
        labels=error_freq.index,
        autopct="%1.1f%%",
        colors=colors,
        startangle=140
    )
    plt.title("HTTP Error Distribution")
    plt.tight_layout()
    buf2 = BytesIO()
    plt.savefig(buf2, format="png")
    plt.close()

    return (
        base64.b64encode(buf1.getvalue()).decode(),
        base64.b64encode(buf2.getvalue()).decode()
    )

# --------------------------------------------------
# GENERATE DASHBOARD REPORT (ALIGNED HEADINGS)
# --------------------------------------------------
def generate_dashboard(total, invalid, error_df, error_freq, top_ips, bar, pie):
    now = datetime.now().strftime("%d %b %Y %H:%M:%S")

    error_rows = "".join(
        f"<tr><td>{k}</td><td>{v}</td></tr>" for k, v in error_freq.items()
    )
    ip_rows = "".join(
        f"<tr><td>{k}</td><td>{v}</td></tr>" for k, v in top_ips.items()
    )

    html = f"""
<!DOCTYPE html>
<html>
<head>
<title>Log Analysis Dashboard</title>
<style>
body {{
    font-family: Segoe UI, Arial;
    background: linear-gradient(135deg, #eef2f7, #f8fafc);
    margin: 0;
}}

header {{
    background: linear-gradient(135deg, #1e3c72, #2a5298);
    color: white;
    padding: 30px;
    text-align: center;
}}

h1, h2, h3 {{
    margin: 10px 0;
    font-weight: 600;
}}

.container {{
    width: 90%;
    margin: auto;
}}

.card {{
    background: white;
    padding: 25px;
    margin: 25px 0;
    border-radius: 14px;
    box-shadow: 0 15px 40px rgba(0,0,0,0.1);
}}

.card h2 {{
    text-align: left;
    border-bottom: 2px solid #e5e7eb;
    padding-bottom: 8px;
    margin-bottom: 15px;
    color: #1e3c72;
}}

.summary {{
    display: flex;
    justify-content: space-between;
    gap: 20px;
    text-align: center;
}}

.summary div {{
    flex: 1;
    background: #f1f5f9;
    padding: 20px;
    border-radius: 12px;
}}

.summary span {{
    font-size: 30px;
    font-weight: bold;
    color: #1e3c72;
}}

table {{
    width: 100%;
    border-collapse: collapse;
}}

th {{
    background: #1e3c72;
    color: white;
    padding: 12px;
}}

td {{
    padding: 10px;
    border-bottom: 1px solid #e5e7eb;
}}

.chart {{
    display: flex;
    justify-content: space-between;
    gap: 30px;
}}

.chart h3 {{
    text-align: center;
    margin-bottom: 10px;
}}

footer {{
    text-align: center;
    padding: 15px;
    color: #64748b;
}}
</style>
</head>

<body>

<header>
  <h1>Server Log Analysis Dashboard</h1>
  <p>Generated on {now}</p>
</header>

<div class="container">

<div class="card summary">
  <div>Total Requests<br><span>{total}</span></div>
  <div>Total Errors<br><span>{len(error_df)}</span></div>
  <div>Invalid Logs<br><span>{invalid}</span></div>
</div>

<div class="card">
  <h2>Error-wise Frequency</h2>
  <table>
    <tr><th>Error Code</th><th>Count</th></tr>
    {error_rows}
  </table>
</div>

<div class="card">
  <h2>Top 5 IPs Generating Errors</h2>
  <table>
    <tr><th>IP Address</th><th>Error Count</th></tr>
    {ip_rows}
  </table>
</div>

<div class="card">
  <h2>Error Distribution</h2>
  <div class="chart">
    <div>
      <h3>Bar Chart</h3>
      <img src="data:image/png;base64,{bar}" width="100%">
    </div>
    <div>
      <h3>Pie Chart</h3>
      <img src="data:image/png;base64,{pie}" width="100%">
    </div>
  </div>
</div>

</div>

<footer>
Log File Analyzer | IT Operations Automation
</footer>

</body>
</html>
"""
    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        f.write(html)

# --------------------------------------------------
# MAIN
# --------------------------------------------------
def main():
    df, total, invalid = parse_log_file()
    error_df, error_freq, top_ips = analyze_data(df)
    bar, pie = generate_charts(error_freq)
    generate_dashboard(total, invalid, error_df, error_freq, top_ips, bar, pie)
    webbrowser.open(f"file:///{os.path.abspath(REPORT_FILE)}")

if __name__ == "__main__":
    main()
