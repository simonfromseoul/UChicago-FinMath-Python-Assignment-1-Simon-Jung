import csv
from datetime import datetime
from models import MarketDataPoint  # assumes models.py is alongside this file

def load_market_data(csv_path):
    """Reads CSV (timestamp,symbol,price) -> list of MarketDataPoint sorted by time."""
    data = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            ts = datetime.fromisoformat(row["timestamp"])  # e.g. 2024-01-01T09:30:00
            sym = row["symbol"]
            price = float(row["price"])
            data.append(MarketDataPoint(ts, sym, price))
    data.sort(key=lambda x: x.timestamp) # sort by time
    return data


data = load_market_data("/Users/simonjung/PycharmProjects/pythonProject/FinMath Python Assignment 1/market_data.csv")
print(len(data))