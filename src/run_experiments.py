"""Run full TF-IDF (word vs char) x 7 models x 7 noise conditions over 3 seeds."""

import json
import os
import time
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
from sklearn.naive_bayes import MultinomialNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.svm import LinearSVC
from sklearn.tree import DecisionTreeClassifier

from data_prep import CATEGORIES, load_balanced_dataset, split_first_clean_second
from noise import apply_condition

SEEDS = [42, 123, 456]
CONDITIONS = [
    "clean",
    "romanized",
    "typo_5",
    "typo_10",
    "typo_20",
    "english_mix",
    "combined",
]


def get_vectorizer(feature_type: str) -> TfidfVectorizer:
    if feature_type == "word":
        return TfidfVectorizer(
            analyzer="word",
            ngram_range=(1, 2),
            max_features=8000,
            sublinear_tf=True,
        )
    if feature_type == "char":
        return TfidfVectorizer(
            analyzer="char_wb",
            ngram_range=(2, 5),
            max_features=12000,
            sublinear_tf=True,
        )
    raise ValueError(f"Unknown feature_type: {feature_type}")


def get_models(seed: int) -> dict:
    return {
        "NaiveBayes": MultinomialNB(),
        "LogisticRegression": LogisticRegression(
            max_iter=1000, class_weight="balanced", random_state=seed
        ),
        "LinearSVM": LinearSVC(class_weight="balanced", random_state=seed),
        "DecisionTree": DecisionTreeClassifier(max_depth=40, random_state=seed),
        "RandomForest": RandomForestClassifier(
            n_estimators=100, max_depth=40, n_jobs=-1, random_state=seed
        ),
        "KNN": KNeighborsClassifier(n_neighbors=5),
        "ANN_MLP": MLPClassifier(
            hidden_layer_sizes=(128,),
            max_iter=20,
            early_stopping=True,
            random_state=seed,
        ),
    }


def run_all():
    os.makedirs("results", exist_ok=True)
    t0 = time.time()
    records = []
    cm_store = {}

    df = load_balanced_dataset(raw_dir="data/raw", seed=42)
    le = LabelEncoder()
    le.fit(CATEGORIES)

    for seed in SEEDS:
        train_df, val_df, test_df = split_first_clean_second(df, seed=seed)
        y_train = le.transform(train_df["labels"].values)
        y_test = le.transform(test_df["labels"].values)

        # Pre-generate noisy test texts for this seed
        noisy_test_texts = {
            cond: [
                apply_condition(txt, cond, seed=seed + idx)
                for idx, txt in enumerate(test_df["clean_text"])
            ]
            for cond in CONDITIONS
        }

        for feat in ("word", "char"):
            vec = get_vectorizer(feat)
            X_train = vec.fit_transform(train_df["clean_text"])
            X_tests = {
                cond: vec.transform(noisy_test_texts[cond]) for cond in CONDITIONS
            }

            models = get_models(seed)
            for model_name, clf in models.items():
                m_start = time.time()
                clf.fit(X_train, y_train)
                train_time = time.time() - m_start

                clean_acc = None
                for cond in CONDITIONS:
                    preds = clf.predict(X_tests[cond])
                    acc = accuracy_score(y_test, preds)
                    f1 = f1_score(y_test, preds, average="macro", zero_division=0)
                    if cond == "clean":
                        clean_acc = acc
                    drop = clean_acc - acc
                    records.append(
                        {
                            "seed": seed,
                            "feature": feat,
                            "model": model_name,
                            "condition": cond,
                            "accuracy": acc,
                            "macro_f1": f1,
                            "drop": drop,
                            "train_sec": train_time,
                        }
                    )
                    if seed == SEEDS[0] and cond in ("clean", "romanized", "typo_20", "english_mix"):
                        cm = confusion_matrix(y_test, preds, labels=list(range(len(CATEGORIES))))
                        cm_store[f"{feat}_{model_name}_{cond}"] = cm.tolist()

        print(f"Finished seed {seed} in {time.time() - t0:.1f}s")

    raw_df = pd.DataFrame(records)
    raw_df.to_csv("results/raw_results.csv", index=False)

    summary = (
        raw_df.groupby(["feature", "model", "condition"], as_index=False)
        .agg(
            acc_mean=("accuracy", "mean"),
            acc_sd=("accuracy", "std"),
            f1_mean=("macro_f1", "mean"),
            f1_sd=("macro_f1", "std"),
            drop_mean=("drop", "mean"),
            drop_sd=("drop", "std"),
        )
    )
    summary.to_csv("results/summary_results.csv", index=False)

    with open("results/confusion_matrices.json", "w", encoding="utf-8") as f:
        json.dump({"labels": le.classes_.tolist(), "matrices": cm_store}, f, indent=2)

    print(f"Saved results to results/ in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    run_all()
