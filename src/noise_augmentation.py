"""Noise augmentation experiment: add messy copies to training data and re-evaluate."""

import os
import time
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score
from sklearn.preprocessing import LabelEncoder

from data_prep import CATEGORIES, load_balanced_dataset, split_first_clean_second
from noise import apply_condition
from run_experiments import CONDITIONS, SEEDS, get_models, get_vectorizer


def run_augmentation():
    os.makedirs("results", exist_ok=True)
    t0 = time.time()
    df = load_balanced_dataset(raw_dir="data/raw", seed=42)
    le = LabelEncoder()
    le.fit(CATEGORIES)
    records = []

    for seed in SEEDS:
        train_df, _, test_df = split_first_clean_second(df, seed=seed)

        # Build augmented training set: clean + romanized + typo_10 + english_mix
        aug_texts = list(train_df["clean_text"])
        aug_labels_raw = list(train_df["labels"])
        for aug_cond in ("romanized", "typo_10", "english_mix"):
            aug_texts.extend(
                apply_condition(txt, aug_cond, seed=seed + idx)
                for idx, txt in enumerate(train_df["clean_text"])
            )
            aug_labels_raw.extend(train_df["labels"])

        aug_labels = le.transform(aug_labels_raw)
        y_test = le.transform(test_df["labels"].values)
        noisy_test_texts = {
            cond: [
                apply_condition(txt, cond, seed=seed + idx)
                for idx, txt in enumerate(test_df["clean_text"])
            ]
            for cond in CONDITIONS
        }

        for feat in ("word", "char"):
            vec = get_vectorizer(feat)
            X_train = vec.fit_transform(aug_texts)
            X_tests = {
                cond: vec.transform(noisy_test_texts[cond]) for cond in CONDITIONS
            }

            for model_name, clf in get_models(seed).items():
                clf.fit(X_train, aug_labels)
                clean_acc = None
                for cond in CONDITIONS:
                    preds = clf.predict(X_tests[cond])
                    acc = accuracy_score(y_test, preds)
                    f1 = f1_score(y_test, preds, average="macro", zero_division=0)
                    if cond == "clean":
                        clean_acc = acc
                    records.append(
                        {
                            "seed": seed,
                            "feature": feat,
                            "model": model_name,
                            "condition": cond,
                            "accuracy": acc,
                            "macro_f1": f1,
                            "drop": clean_acc - acc,
                        }
                    )

    raw_aug = pd.DataFrame(records)
    raw_aug.to_csv("results/aug_raw_results.csv", index=False)

    summary_aug = (
        raw_aug.groupby(["feature", "model", "condition"], as_index=False)
        .agg(
            acc_mean=("accuracy", "mean"),
            acc_sd=("accuracy", "std"),
            f1_mean=("macro_f1", "mean"),
            f1_sd=("macro_f1", "std"),
            drop_mean=("drop", "mean"),
            drop_sd=("drop", "std"),
        )
    )
    summary_aug.to_csv("results/aug_summary_results.csv", index=False)
    print(f"Saved augmentation results in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    run_augmentation()
