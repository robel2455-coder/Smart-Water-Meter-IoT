
import numpy as np
import pandas as pd


def add_sensor_errors(data, missing_rate=0.03, noise_rate=0.02, seed=42):
    """
    Імітація пропущених значень та аномальних показників сенсорів.
    """

    np.random.seed(seed)
    noisy_data = data.copy()

    sensor_columns = [
        "flow_l_min",
        "pressure_bar",
        "temperature_c"
    ]

    # Генерація пропущених значень
    for column in sensor_columns:
        missing_indices = np.random.choice(
            noisy_data.index,
            size=int(len(noisy_data) * missing_rate),
            replace=False
        )
        noisy_data.loc[missing_indices, column] = np.nan

    # Генерація аномальних значень
    for column in sensor_columns:
        noise_indices = np.random.choice(
            noisy_data.index,
            size=int(len(noisy_data) * noise_rate),
            replace=False
        )

        noisy_data.loc[noise_indices, column] *= np.random.uniform(
            2.0, 4.0, size=len(noise_indices)
        )

    return noisy_data


def clean_sensor_data(data):
    """
    Попередня обробка та очищення даних на Edge-рівні.
    """

    cleaned_data = data.copy()

    limits = {
        "flow_l_min": (0, 10),
        "pressure_bar": (0, 10),
        "temperature_c": (0, 80)
    }

    # Виявлення фізично некоректних значень
    for column, (minimum, maximum) in limits.items():
        invalid = (
            (cleaned_data[column] < minimum) |
            (cleaned_data[column] > maximum)
        )

        cleaned_data.loc[invalid, column] = np.nan

    # Заповнення пропусків інтерполяцією
    sensor_columns = list(limits.keys())

    cleaned_data[sensor_columns] = (
        cleaned_data[sensor_columns]
        .interpolate(method="linear", limit_direction="both")
    )

    # Додаткова перевірка залишкових пропусків
    cleaned_data[sensor_columns] = (
        cleaned_data[sensor_columns].ffill().bfill()
    )

    # Перерахунок накопиченого об'єму після очищення витрати
    time_difference = (
        cleaned_data["timestamp"].diff().dt.total_seconds()
    )

    interval = time_difference.median()

    cleaned_data["total_volume_l"] = (
        cleaned_data["flow_l_min"] * interval / 60
    ).cumsum()

    return cleaned_data


if __name__ == "__main__":
    from sensor_simulation import generate_sensor_data

    original_data = generate_sensor_data()

    # Імітація помилок сенсорів
    noisy_data = add_sensor_errors(original_data)

    # Очищення даних
    cleaned_data = clean_sensor_data(noisy_data)

    print("EDGE COMPUTING — DATA PROCESSING")
    print("-" * 60)

    print(f"Original records: {len(original_data)}")
    print(f"Records with errors: {len(noisy_data)}")
    print(f"Cleaned records: {len(cleaned_data)}")

    print("\nMISSING VALUES BEFORE CLEANING:")
    print(noisy_data.isnull().sum())

    print("\nMISSING VALUES AFTER CLEANING:")
    print(cleaned_data.isnull().sum())

    print("\nCLEANED DATA:")
    print(cleaned_data.head(10).to_string(index=False))

    print("\nEdge processing completed successfully!")
