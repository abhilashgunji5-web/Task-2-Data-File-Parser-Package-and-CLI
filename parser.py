import csv
import re
import argparse
from pathlib import Path


def calculate_checksum(data):
    result = 0
    for char in data:
        result ^= ord(char)
    return f"{result:02X}"


def validate_line(line):
    fields = line.strip().split("|")

    if len(fields) != 9:
        return False, "malformed"

    if fields[0] != "R":
        return False, "invalid_record"

    body = "|".join(fields[:-1])

    if calculate_checksum(body) != fields[-1].upper():
        return False, "bad_checksum"

    token = fields[1]
    grower = fields[2]
    time = fields[3]

    if not re.fullmatch(r"\d{4}", token):
        return False, "invalid_token"

    if not re.fullmatch(r"[Gg]\d{4}", grower):
        return False, "invalid_grower"

    if not re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d", time):
        return False, "invalid_time"

    try:
        weight = float(fields[4].replace(",", "."))
        flc = float(fields[5].replace(",", "."))
        moisture = float(fields[6].replace(",", "."))
    except ValueError:
        return False, "invalid_number"

    if not 0.5 <= weight <= 120:
        return False, "invalid_weight"

    if not 0.5 <= moisture <= 20:
        return False, "invalid_moisture"

    if fields[7] not in ("C", "S"):
        return False, "invalid_leaf_type"

    return True, "valid"


def process_files(folder):
    good = []
    broken = []

    for file_path in Path(folder).glob("*.kl3"):
        with open(file_path, encoding="utf-8-sig") as file:
            for line_number, line in enumerate(file, 1):

                line = line.strip()

                if not line or line.startswith("#"):
                    continue

                valid, reason = validate_line(line)

                if valid:
                    good.append([
                        file_path.name, line_number, line
                    ])
                else:
                    broken.append([
                        file_path.name, line_number, reason, line
                    ])

    with open("good_lines.csv", "w", newline="",
              encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["file", "line_number", "record"])
        writer.writerows(good)

    with open("broken_lines.csv", "w", newline="",
              encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow([
            "file", "line_number", "reason", "record"
        ])
        writer.writerows(broken)

    print("Processing completed!")
    print("Valid records:", len(good))
    print("Invalid records:", len(broken))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", help="Exports folder")
    args = parser.parse_args()

    process_files(args.folder)
