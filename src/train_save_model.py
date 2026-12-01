"""Train and save the noise-augmented Char TF-IDF LogisticRegression model for the web app."""

import os
import joblib
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import LabelEncoder

from data_prep import CATEGORIES, load_balanced_dataset, split_first_clean_second
from noise import apply_condition
from run_experiments import get_vectorizer


def main():
    os.makedirs("models", exist_ok=True)
    df = load_balanced_dataset(raw_dir="data/raw", seed=42)
    train_df, val_df, _ = split_first_clean_second(df, seed=42)

    # Combine train + val for the demo model (test set stays untouched)
    full_train = list(train_df["clean_text"]) + list(val_df["clean_text"])
    full_labels = list(train_df["labels"]) + list(val_df["labels"])

    aug_texts = list(full_train)
    aug_labels = list(full_labels)
    for cond in ("romanized", "typo_10", "english_mix"):
        aug_texts.extend(
            apply_condition(txt, cond, seed=42 + idx)
            for idx, txt in enumerate(full_train)
        )
        aug_labels.extend(full_labels)

    le = LabelEncoder().fit(CATEGORIES)
    y = le.transform(aug_labels)

    vec = get_vectorizer("char")
    X = vec.fit_transform(aug_texts)

    clf = LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42)
    clf.fit(X, y)

    out_path = os.path.join("models", "punjabi_news_clf.joblib")
    joblib.dump({"vectorizer": vec, "model": clf, "label_encoder": le}, out_path)
    print(f"Saved model to {out_path}")


if __name__ == "__main__":
    main()
