import pandas as pd
from pathlib import Path

RAW_FILE = Path("data/raw/books_raw_2026-12-22_00-54-10-254966.csv")
OUTPUT_DIR = Path("data/processed")


def convert_types(df):
    df["key"] = df["key"].astype("string")
    df["title"] = df["title"].astype("string")

    for column in ["first_publish_year", "ratings_average", "ratings_count"]:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    return df


def remove_missing(df):
    return df.dropna(subset=[
        "key", "title", "first_publish_year",
        "ratings_average", "ratings_count"
    ])


def remove_duplicates(df):
    return df.drop_duplicates()


def filter_values(df):
    return df[
        (df["first_publish_year"] > 0) &
        (df["first_publish_year"] <= 2026) &
        (df["ratings_average"].between(1, 5)) &
        (df["ratings_count"] > 0)
    ]


# При подготовке конвейера очистки и проверок использовался ChatGPT.
def main():
    df = pd.read_csv(RAW_FILE)
    raw_count = len(df)

    journal = []

    steps = [
        ("Преобразование типов", convert_types),
        ("Удаление пропусков", remove_missing),
        ("Удаление полных дубликатов", remove_duplicates),
        ("Удаление некорректных значений", filter_values)
    ]

    for name, function in steps:
        before = len(df)
        df = function(df)

        journal.append({
            "step": name,
            "rows_before": before,
            "rows_after": len(df),
            "rows_removed": before - len(df)
        })

    assert not df.isna().any().any()
    assert df["key"].str.strip().ne("").all()
    assert df["key"].is_unique
    assert df["first_publish_year"].between(1, 2026).all()
    assert df["ratings_average"].between(1, 5).all()
    assert (df["ratings_count"] > 0).all()
    assert len(df) > 0

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    df.to_csv(OUTPUT_DIR / "books_clean.csv", index=False)

    journal_df = pd.DataFrame(journal)
    journal_df.to_csv(
        OUTPUT_DIR / "cleaning_journal.csv", index=False
    )

    print(journal_df.to_string(index=False))
    print("Строк до очистки:", raw_count)
    print("Строк после очистки:", len(df))
    print("Все проверки пройдены.")


if __name__ == "__main__":
    main()
