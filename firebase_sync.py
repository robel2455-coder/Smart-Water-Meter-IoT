
import sqlite3
import gzip
import zlib
import bz2
import base64
import json

from pathlib import Path
from datetime import datetime, timezone

import firebase_admin
from firebase_admin import credentials, firestore


BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "data" / "smart_water_meter.db"
KEY_PATH = BASE_DIR / "firebase_service_account.json"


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

    records = [
        {
            "timestamp": row[0],
            "parameter": row[1],
            "value": row[2]
        }
        for row in rows
    ]

    return records


def compress_data(records):
    raw_data = json.dumps(
        records,
        ensure_ascii=False
    ).encode("utf-8")

    algorithms = {
        "gzip": gzip.compress,
        "zlib": zlib.compress,
        "bzip2": bz2.compress
    }

    compressed_results = {
        name: compressor(raw_data)
        for name, compressor in algorithms.items()
    }

    best_algorithm = min(
        compressed_results,
        key=lambda name: len(compressed_results[name])
    )

    return (
        raw_data,
        compressed_results[best_algorithm],
        best_algorithm
    )


def initialize_firebase():
    if not KEY_PATH.exists():
        raise FileNotFoundError(
            "Firebase service account key not found: "
            f"{KEY_PATH}"
        )

    if not firebase_admin._apps:
        credential = credentials.Certificate(str(KEY_PATH))
        firebase_admin.initialize_app(credential)

    return firestore.client()


def upload_to_firebase(db, records, raw_data, compressed_data, algorithm):
    encoded_data = base64.b64encode(
        compressed_data
    ).decode("utf-8")

    document = {
        "project": "Smart Water Meter IoT",
        "compression_algorithm": algorithm,
        "payload_base64": encoded_data,
        "original_size_bytes": len(raw_data),
        "compressed_size_bytes": len(compressed_data),
        "records_count": len(records),
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    doc_ref = db.collection("water_meter_data").document(
        "optimized_dataset"
    )

    doc_ref.set(document)

    print("\nFIREBASE UPLOAD")
    print("-" * 50)
    print(f"Collection: water_meter_data")
    print(f"Document: optimized_dataset")
    print(f"Records uploaded: {len(records)}")
    print(f"Compression: {algorithm}")
    print(f"Original size: {len(raw_data)} bytes")
    print(f"Compressed size: {len(compressed_data)} bytes")
    print("Data uploaded successfully!")


if __name__ == "__main__":
    records = load_data()

    raw_data, compressed_data, algorithm = compress_data(records)

    firebase_db = initialize_firebase()

    upload_to_firebase(
        firebase_db,
        records,
        raw_data,
        compressed_data,
        algorithm
    )
