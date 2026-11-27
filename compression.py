
import sqlite3
import gzip
import zlib
import bz2
import time
from pathlib import Path


BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "data" / "smart_water_meter.db"
RESULTS_DIR = BASE_DIR / "results"


def load_data():
    connection = sqlite3.connect(DB_PATH)

    cursor = connection.cursor()
    cursor.execute("""
        SELECT
            measurements.timestamp,
            sensors.parameter,
            measurements.value
        FROM measurements
        JOIN sensors
            ON measurements.sensor_id = sensors.sensor_id
        ORDER BY measurements.timestamp
    """)

    rows = cursor.fetchall()
    connection.close()

    header = "timestamp,parameter,value\n"
    content = header + "".join(
        f"{timestamp},{parameter},{value}\n"
        for timestamp, parameter, value in rows
    )

    return content.encode("utf-8")


def compare_compression(data):
    RESULTS_DIR.mkdir(exist_ok=True)

    algorithms = {
        "gzip": gzip.compress,
        "zlib": zlib.compress,
        "bzip2": bz2.compress
    }

    results = []

    print("DATA COMPRESSION COMPARISON")
    print("-" * 60)
    print(f"Original data size: {len(data)} bytes\n")

    for name, compressor in algorithms.items():
        start_time = time.perf_counter()
        compressed = compressor(data)
        compression_time = time.perf_counter() - start_time

        compressed_size = len(compressed)
        ratio = compressed_size / len(data) * 100
        saved = 100 - ratio

        output_path = RESULTS_DIR / f"water_data_{name}.bin"
        output_path.write_bytes(compressed)

        results.append({
            "algorithm": name,
            "size": compressed_size,
            "ratio": ratio,
            "saved": saved,
            "time": compression_time
        })

        print(f"Algorithm: {name.upper()}")
        print(f"Compressed size: {compressed_size} bytes")
        print(f"Compression ratio: {ratio:.2f}%")
        print(f"Space saved: {saved:.2f}%")
        print(f"Time: {compression_time:.6f} seconds")
        print("-" * 40)

    best = min(results, key=lambda item: item["size"])

    print("\nBEST COMPRESSION ALGORITHM")
    print(f"{best['algorithm'].upper()}")
    print(f"Compressed size: {best['size']} bytes")
    print(f"Space saved: {best['saved']:.2f}%")

    return results, best


if __name__ == "__main__":
    original_data = load_data()
    results, best = compare_compression(original_data)

    print("\nCompression comparison completed successfully!")
