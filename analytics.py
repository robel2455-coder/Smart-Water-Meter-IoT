
import sqlite3
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


DB_PATH = Path(__file__).parent / "data" / "smart_water_meter.db"
RESULTS_DIR = Path(__file__).parent / "results"


def load_data():
    connection = sqlite3.connect(DB_PATH)

    query = """
        SELECT
            measurements.timestamp,
            sensors.parameter,
            measurements.value
        FROM measurements
        JOIN sensors
            ON measurements.sensor_id = sensors.sensor_id
        ORDER BY measurements.timestamp
    """

    data = pd.read_sql_query(query, connection)
    connection.close()

    return data


def analyze_data(data):
    wide_data = data.pivot(
        index="timestamp",
        columns="parameter",
        values="value"
    )

    print("SMART WATER METER — DATA ANALYSIS")
    print("-" * 55)
    print(f"Total records: {len(data)}")

    print("\nSTATISTICAL INDICATORS:")
    print(wide_data.describe().round(2))

    print("\nWATER CONSUMPTION:")
    print(f"Average flow: {wide_data['flow_l_min'].mean():.2f} L/min")
    print(f"Maximum flow: {wide_data['flow_l_min'].max():.2f} L/min")
    print(f"Average pressure: {wide_data['pressure_bar'].mean():.2f} bar")
    print(f"Average temperature: {wide_data['temperature_c'].mean():.2f} °C")

    return wide_data


def create_charts(data):
    RESULTS_DIR.mkdir(exist_ok=True)

    charts = [
        ("flow_l_min", "Water flow", "L/min"),
        ("pressure_bar", "Water pressure", "bar"),
        ("temperature_c", "Water temperature", "°C"),
        ("total_volume_l", "Total water volume", "L")
    ]

    for column, title, unit in charts:
        plt.figure(figsize=(10, 5))
        plt.plot(data.index, data[column], linewidth=1.2)
        plt.title(title)
        plt.xlabel("Measurement time")
        plt.ylabel(unit)
        plt.xticks(rotation=45)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()

        filename = RESULTS_DIR / f"{column}.png"
        plt.savefig(filename, dpi=150)
        plt.close()

        print(f"Chart saved: {filename.name}")


if __name__ == "__main__":
    sensor_data = load_data()
    analyzed_data = analyze_data(sensor_data)
    create_charts(analyzed_data)

    print("\nAnalytics completed successfully!")
