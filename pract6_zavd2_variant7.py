import json
import os

INPUT_JSON_FILE = "weather_data_variant7.json"
SEARCH_JSON_FILE = "weather_search_variant7.json"

# Початковий словник з Практичної роботи №3 (Варіант 7)
weather_data = {
    "День 1": [14.0, 3.5],
    "День 2": [6.2, -1.0],
    "День 3": [0.0, 2.0],
    "День 4": [11.5, -3.2],
    "День 5": [8.0, 0.5],
}


def determine_precipitation_type(temperature):
    """Визначає тип опадів за правилом ПР №3 (Варіант 7)."""
    if temperature > 0:
        return "Дощ"
    return "Сніг"


def convert_weather_dict_to_records(weather):
    """Перетворює словник weather_data у список словників для JSON."""
    records = []
    for day, data in weather.items():
        precipitation = float(data[0])
        temperature = float(data[1])
        records.append({
            "day": day,
            "precipitation_mm": precipitation,
            "temperature_c": temperature,
            "precipitation_type": determine_precipitation_type(temperature),
        })
    return records


def save_json_file(filename, data):
    """Зберігає об'єкт Python у JSON-файл з обробкою помилок."""
    try:
        with open(filename, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=4)
        return True
    except (PermissionError, OSError, TypeError) as error:
        print(f"Помилка запису JSON-файлу '{filename}': {error}")
        return False


def load_json_file(filename):
    """Зчитує дані з JSON-файлу з обробкою помилок."""
    try:
        with open(filename, "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        print(f"Помилка: JSON-файл '{filename}' не знайдено.")
    except (PermissionError, OSError) as error:
        print(f"Помилка відкриття JSON-файлу '{filename}': {error}")
    except json.JSONDecodeError as error:
        print(f"Помилка декодування JSON у файлі '{filename}': {error}")
    return None


def print_json_content(filename):
    """Виводить вміст JSON-файлу на екран у читабельному форматі."""
    data = load_json_file(filename)
    if data is None:
        return None
    print(f"\n===== {filename} =====")
    print(json.dumps(data, ensure_ascii=False, indent=4))
    return data


def search_records(records, field, query):
    """Виконує пошук записів за обраним полем."""
    if field == "precipitation_type":
        normalized = query.strip().lower()
        return [
            item for item in records
            if item.get("precipitation_type", "").lower() == normalized
        ]
    if field == "day":
        normalized = query.strip().lower()
        return [
            item for item in records
            if normalized in item.get("day", "").lower()
        ]
    if field == "temperature_c":
        threshold = float(query)
        return [
            item for item in records
            if item.get("temperature_c", 0.0) <= threshold
        ]
    if field == "precipitation_mm":
        threshold = float(query)
        return [
            item for item in records
            if item.get("precipitation_mm", 0.0) >= threshold
        ]
    raise ValueError("Невідоме поле для пошуку.")


def main():
    input_name = input(
        f"Введіть назву JSON-файлу для збереження словника "
        f"[Enter для {INPUT_JSON_FILE}]: "
    ).strip()
    if not input_name:
        input_name = INPUT_JSON_FILE

    output_name = input(
        f"Введіть назву JSON-файлу для результатів пошуку "
        f"[Enter для {SEARCH_JSON_FILE}]: "
    ).strip()
    if not output_name:
        output_name = SEARCH_JSON_FILE

    records = convert_weather_dict_to_records(weather_data)
    if not save_json_file(input_name, records):
        return

    loaded_records = print_json_content(input_name)
    if not isinstance(loaded_records, list):
        print("Помилка: очікувався список записів у JSON.")
        return

    print("\nОберіть поле для пошуку:")
    print("1. precipitation_type (Дощ / Сніг)")
    print("2. day (наприклад, День 1)")
    print("3. temperature_c (температура <= заданого значення)")
    print("4. precipitation_mm (опади >= заданого значення)")

    choice = input("Ваш вибір (1-4): ").strip()
    field_map = {
        "1": "precipitation_type",
        "2": "day",
        "3": "temperature_c",
        "4": "precipitation_mm",
    }

    if choice not in field_map:
        print("Помилка: невірний вибір поля.")
        return

    field = field_map[choice]
    query = input("Введіть значення для пошуку: ").strip()
    if not query:
        print("Помилка: пошуковий запит не може бути порожнім.")
        return

    try:
        matches = search_records(loaded_records, field, query)
    except ValueError:
        print("Помилка введення: для числового поля потрібно ввести число.")
        return

    search_payload = {
        "student": "Соколов Тарас",
        "group": "КН-57-6",
        "variant": 7,
        "source_file": os.path.basename(input_name),
        "search_field": field,
        "search_query": query,
        "matches_count": len(matches),
        "results": matches,
    }

    if save_json_file(output_name, search_payload):
        print(f"\nЗнайдено записів: {len(matches)}")
        print_json_content(output_name)


if __name__ == "__main__":
    main()