from pathlib import Path

import pandas as pd


def main():
    data_folder = Path("data/processed")

    files = [
        "processor_verification.csv",
        "ram_verification.csv",
        "ssd_verification.csv",
        "screen_size_verification.csv",
    ]

    for filename in files:
        file_path = data_folder / filename
        data = pd.read_csv(file_path)

        print(f"\n{filename}")
        print(data["verification_status"].value_counts(dropna=False))


if __name__ == "__main__":
    main()