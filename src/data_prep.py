"""Data loading, deduplication, balanced sampling, splitting, and cleaning."""

import os
import re
import pandas as pd
from sklearn.model_selection import train_test_split

CATEGORIES = ["Health", "Crime", "World", "Education", "Sports"]
SAMPLES_PER_CLASS = None  # None = use all unique headlines per category (4,731 total)


def load_balanced_dataset(raw_dir: str = "data/raw", seed: int = 42) -> pd.DataFrame:
    """Load L3Cube Punjabi SHC CSVs, deduplicate, and filter to target categories."""
    dfs = [
        pd.read_csv(os.path.join(raw_dir, f"Punjabi_SHC_{split}.csv"))
        for split in ("Train", "Valid", "Test")
    ]
    df = pd.concat(dfs, ignore_index=True)
    df = df.dropna(subset=["text", "labels"]).copy()
    df["text"] = df["text"].astype(str).str.strip()
    df["labels"] = df["labels"].astype(str).str.strip()
    df = df[df["text"].str.len() > 5]
    df = df.drop_duplicates(subset=["text"])

    df = df[df["labels"].isin(CATEGORIES)]
    if SAMPLES_PER_CLASS is not None:
        df = pd.concat(
            [
                df[df["labels"] == cat].sample(n=SAMPLES_PER_CLASS, random_state=seed)
                for cat in CATEGORIES
            ],
            ignore_index=True,
        )
    return df.reset_index(drop=True)


def clean_text(text: str) -> str:
    """Remove boilerplate, numbers, punctuation, and extra whitespace."""
    text = str(text)
    text = re.sub(r"\bPrint\b", " ", text)
    text = re.sub(r"\d+", " ", text)
    # Keep Gurmukhi (U+0A00-U+0A7F), Latin letters, and spaces
    text = re.sub(r"[^\u0A00-\u0A7Fa-zA-Z\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def split_first_clean_second(
    df: pd.DataFrame, seed: int = 42
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Split 70/10/20 stratified before cleaning to prevent any data leakage."""
    train_df, temp_df = train_test_split(
        df, test_size=0.30, stratify=df["labels"], random_state=seed
    )
    val_df, test_df = train_test_split(
        temp_df, test_size=2 / 3, stratify=temp_df["labels"], random_state=seed
    )
    for part in (train_df, val_df, test_df):
        part["clean_text"] = part["text"].apply(clean_text)
    return (
        train_df.reset_index(drop=True),
        val_df.reset_index(drop=True),
        test_df.reset_index(drop=True),
    )


if __name__ == "__main__":
    df = load_balanced_dataset()
    tr, va, te = split_first_clean_second(df, seed=42)
    print(f"Total: {len(df)} | Train: {len(tr)}, Val: {len(va)}, Test: {len(te)}")
    print(tr["labels"].value_counts())
