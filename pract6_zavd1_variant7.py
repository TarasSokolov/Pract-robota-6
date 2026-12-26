import csv
import os

INPUT_CSV_FILE = "exports_2019.csv"
OUTPUT_CSV_FILE = "exports_2019_minmax_variant7.csv"
TARGET_YEAR = 2019

COL_COUNTRY = "Country"
COL_YEAR = "Year"
COL_VALUE = "Exports of goods and services (% of GDP)"


def read_exports_for_year(filename, target_year):
    """Зчитує записи з CSV-файлу ПР №5 та відбирає коректні значення за рік."""
    records = []

    with open(filename, "r", newline="", encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)

        if not reader.fieldnames:
            raise ValueError("CSV-файл порожній або не містить заголовків.")

        required_cols = {COL_COUNTRY, COL_YEAR, COL_VALUE}
        if not required_cols.issubset(set(reader.fieldnames)):
            raise ValueError(
                f"У файлі {filename} відсутні очікувані стовпці: {required_cols}"
            )

        for row in reader:
            country = (row.get(COL_COUNTRY) or "").strip()
            year_raw = (row.get(COL_YEAR) or "").strip()
            value_raw = (row.get(COL_VALUE) or "").strip()

            if not country or not year_raw or not value_raw:
                continue

            try:
                year = int(year_raw)
                value = float(value_raw)
            except ValueError:
                continue

            if year == target_year:
                records.append({
                    "Type": "",
                    "Country": country,
                    "Year": year,
                    "Value": value,
                })

    if not records:
        raise ValueError(
            f"У файлі {filename} не знайдено числових даних за {target_year} рік."
        )

    return records


def find_min_max_records(records):
    """Знаходить записи з найнижчим та найвищим значенням показника."""
    min_value = min(item["Value"] for item in records)
    max_value = max(item["Value"] for item in records)

    min_records = []
    max_records = []

    for item in records:
        if item["Value"] == min_value:
            rec = dict(item)
            rec["Type"] = "Minimum"
            min_records.append(rec)
        if item["Value"] == max_value:
            rec = dict(item)
            rec["Type"] = "Maximum"
            max_records.append(rec)

    return min_records, max_records


def save_results_csv(filename, min_records, max_records):
    """Записує результати пошуку (мінімум і максимум) у новий CSV-файл."""
    fieldnames = ["Category", COL_COUNTRY, COL_YEAR, COL_VALUE]

    with open(filename, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()

        for item in min_records + max_records:
            writer.writerow({
                "Category": item["Type"],
                COL_COUNTRY: item["Country"],
                COL_YEAR: item["Year"],
                COL_VALUE: item["Value"],
            })


def show_csv_file(filename):
    """Виводить вміст створеного CSV-файлу в консоль."""
    print(f"\n===== {filename} =====")
    with open(filename, "r", newline="", encoding="utf-8") as csvfile:
        print(csvfile.read())


def main():
    input_name = input(
        f"Введіть назву вхідного CSV-файлу [Enter для {INPUT_CSV_FILE}]: "
    ).strip()
    if not input_name:
        input_name = INPUT_CSV_FILE

    output_name = input(
        f"Введіть назву вихідного CSV-файлу [Enter для {OUTPUT_CSV_FILE}]: "
    ).strip()
    if not output_name:
        output_name = OUTPUT_CSV_FILE

    try:
        if not os.path.exists(input_name):
            raise FileNotFoundError(f"Файл '{input_name}' не знайдено.")

        records = read_exports_for_year(input_name, TARGET_YEAR)
        min_records, max_records = find_min_max_records(records)

        print(f"\nОброблено країн за {TARGET_YEAR} рік: {len(records)}")
        print("Найнижче значення:")
        for item in min_records:
            print(f"  - {item['Country']} ({item['Year']}): {item['Value']}")

        print("Найвище значення:")
        for item in max_records:
            print(f"  - {item['Country']} ({item['Year']}): {item['Value']}")

        save_results_csv(output_name, min_records, max_records)
        print(f"\nРезультати збережено у файл '{output_name}'.")
        show_csv_file(output_name)

    except (FileNotFoundError, PermissionError, OSError) as error:
        print("Помилка відкриття або запису файлу:", error)
    except (ValueError, KeyError, TypeError) as error:
        print("Помилка оброблення даних:", error)


if __name__ == "__main__":
    main()