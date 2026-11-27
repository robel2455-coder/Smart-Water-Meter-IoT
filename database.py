
import sqlite3
from pathlib import Path

from sensor_simulation import generate_sensor_data
from edge_processing import add_sensor_errors, clean_sensor_data


DB_PATH = Path(__file__).parent / "data" / "smart_water_meter.db"


def create_database():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sensors (
            sensor_id INTEGER PRIMARY KEY,
            sensor_name TEXT NOT NULL,
            parameter TEXT NOT NULL,
            unit TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS measurements (
            measurement_id INTEGER PRIMARY KEY AUTOINCREMENT,
            sensor_id INTEGER NOT NULL,
            timestamp TEXT NOT NULL,
            value REAL NOT NULL,
            FOREIGN KEY (sensor_id) REFERENCES sensors(sensor_id)
        )
    """)

    sensors = [
        (1, "YF-S201", "flow_l_min", "L/min"),
        (2, "Water volume", "total_volume_l", "L"),
        (3, "Pressure sensor", "pressure_bar", "bar"),
        (4, "DS18B20", "temperature_c", "°C")
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO sensors
        (sensor_id, sensor_name, parameter, unit)
        VALUES (?, ?, ?, ?)
    """, sensors)

    connection.commit()
    return connection


def save_measurements(connection, data):
    cursor = connection.cursor()

    parameters = [
        (1, "flow_l_min"),
        (2, "total_volume_l"),
        (3, "pressure_bar"),
        (4, "temperature_c")
    ]

    records = []

    for _, row in data.iterrows():
        timestamp = row["timestamp"].isoformat()

        for sensor_id, column in parameters:
            records.append((
                sensor_id,
                timestamp,
                float(row[column])
            ))

    cursor.executemany("""
        INSERT INTO measurements
        (sensor_id, timestamp, value)
        VALUES (?, ?, ?)
    """, records)

    connection.commit()


def show_database_info(connection):
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM sensors")
    sensor_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM measurements")
    measurement_count = cursor.fetchone()[0]

    print("\nDATABASE INFORMATION")
    print("-" * 50)
    print(f"Number of sensors: {sensor_count}")
    print(f"Number of measurements: {measurement_count}")

    cursor.execute("""
        SELECT
            sensors.sensor_name,
            sensors.parameter,
            COUNT(measurements.measurement_id)
        FROM sensors
        LEFT JOIN measurements
            ON sensors.sensor_id = measurements.sensor_id
        GROUP BY sensors.sensor_id
    """)

    print("\nMEASUREMENTS BY SENSOR:")
    for row in cursor.fetchall():
        print(f"{row[0]} ({row[1]}): {row[2]} records")


if __name__ == "__main__":
    original_data = generate_sensor_data()
    noisy_data = add_sensor_errors(original_data)
    cleaned_data = clean_sensor_data(noisy_data)

    connection = create_database()

    save_measurements(connection, cleaned_data)
    show_database_info(connection)

    connection.close()

    print(f"\nSQLite database saved: {DB_PATH}")
    print("Database created successfully!")
