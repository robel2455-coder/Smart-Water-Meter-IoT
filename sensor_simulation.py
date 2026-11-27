
import numpy as np
import pandas as pd
from datetime import datetime, timedelta


def generate_sensor_data(records=500, interval_seconds=5, seed=42):
    """
    Імітація отримання даних від сенсорів розумного лічильника води.
    """

    np.random.seed(seed)

    start_time = datetime.now().replace(microsecond=0)

    timestamps = [
        start_time + timedelta(seconds=i * interval_seconds)
        for i in range(records)
    ]

    # Імітація витрати води, л/хв
    flow = np.random.normal(loc=4.0, scale=1.2, size=records)
    flow = np.clip(flow, 0, 9)

    # Загальний об'єм води, л
    total_volume = np.cumsum(flow * interval_seconds / 60)

    # Імітація тиску, bar
    pressure = np.random.normal(loc=3.0, scale=0.4, size=records)

    # Імітація температури води, °C
    temperature = np.random.normal(loc=20.0, scale=1.5, size=records)

    # Створення DataFrame
    data = pd.DataFrame({
        "timestamp": timestamps,
        "flow_l_min": flow.round(2),
        "total_volume_l": total_volume.round(2),
        "pressure_bar": pressure.round(2),
        "temperature_c": temperature.round(2)
    })

    return data


if __name__ == "__main__":
    sensor_data = generate_sensor_data()

    print("SMART WATER METER — SENSOR DATA")
    print("-" * 60)

    print(sensor_data.head(10).to_string(index=False))

    print("\nDATASET INFORMATION")
    print("-" * 60)

    print(f"Number of records: {len(sensor_data)}")
    print(f"Average flow: {sensor_data['flow_l_min'].mean():.2f} L/min")
    print(f"Average pressure: {sensor_data['pressure_bar'].mean():.2f} bar")
    print(f"Average temperature: {sensor_data['temperature_c'].mean():.2f} °C")

    print("\nSensor data generated successfully!")
