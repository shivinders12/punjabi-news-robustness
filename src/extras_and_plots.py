"""Generate plots, run K-Means + Apriori extras, and write summary tables."""

import json
import os
from collections import Counter
from itertools import combinations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score

from data_prep import CATEGORIES, clean_text, load_balanced_dataset
from run_experiments import get_vectorizer

plt.rcParams["figure.dpi"] = 150
sns.set_theme(style="whitegrid")


def run_kmeans_extra(df: pd.DataFrame) -> dict:
    """Run K-Means (k=5) on unlabeled clean headlines and compare with true labels."""
    texts = df["text"].apply(clean_text)
    vec = get_vectorizer("char")
    X = vec.fit_transform(texts)
    km = KMeans(n_clusters=len(CATEGORIES), n_init=10, random_state=42)
    clusters = km.fit_predict(X)
    y_true = df["labels"].values
    ari = adjusted_rand_score(y_true, clusters)
    nmi = normalized_mutual_info_score(y_true, clusters)
    # Cluster purity
    ct = pd.crosstab(clusters, y_true)
    purity = ct.max(axis=1).sum() / len(df)
    return {"ARI": round(float(ari), 4), "NMI": round(float(nmi), 4), "Purity": round(float(purity), 4)}


def run_apriori_extra(df: pd.DataFrame, min_support: float = 0.03) -> dict:
    """Find top frequent 2-word itemsets per category (Apriori-style)."""
    # Common Gurmukhi stopwords to skip
    stopwords = {
        "ਦੇ", "ਦੀ", "ਦਾ", "ਵਿੱਚ", "ਨੂੰ", "ਨੇ", "ਤੋਂ", "ਨਾਲ", "ਅਤੇ", "ਤੇ", "ਲਈ",
        "ਹੈ", "ਹਨ", "ਕੀਤਾ", "ਕੀਤੀ", "ਹੋਇਆ", "ਹੋਈ", "ਗਿਆ", "ਕਿਹਾ", "ਵੀ", "ਇੱਕ", "ਨਹੀਂ",
    }
    results = {}
    for cat in CATEGORIES:
        sub = df[df["labels"] == cat]["text"].apply(clean_text)
        txns = [
            set(w for w in t.split() if len(w) > 1 and w not in stopwords)
            for t in sub
        ]
        n = len(txns)
        min_cnt = max(3, int(min_support * n))
        word_cnt = Counter()
        for t in txns:
            for w in t:
                word_cnt[w] += 1
        freq_1 = {w for w, c in word_cnt.items() if c >= min_cnt}

        pair_cnt = Counter()
        for t in txns:
            items = sorted(t & freq_1)
            for a, b in combinations(items, 2):
                pair_cnt[(a, b)] += 1

        top_pairs = [
            {"pair": f"{a} + {b}", "support": round(c / n, 3), "count": c}
            for (a, b), c in pair_cnt.most_common(5)
        ]
        results[cat] = top_pairs
    return results


def make_plots():
    os.makedirs("results/plots", exist_ok=True)
    summary = pd.read_csv("results/summary_results.csv")
    aug = pd.read_csv("results/aug_summary_results.csv")

    # 1. Accuracy vs Typo Noise Level (Word vs Char for top models)
    typo_conds = ["clean", "typo_5", "typo_10", "typo_20"]
    typo_labels = ["Clean (0%)", "Typos 5%", "Typos 10%", "Typos 20%"]
    top_models = ["LogisticRegression", "LinearSVM", "NaiveBayes", "RandomForest", "ANN_MLP"]

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8), sharey=True)
    for ax, feat, title in zip(axes, ["word", "char"], ["Word TF-IDF", "Char n-gram TF-IDF (2-5)"]):
        sub = summary[(summary["feature"] == feat) & (summary["condition"].isin(typo_conds))]
        for m in top_models:
            m_sub = sub[sub["model"] == m].set_index("condition").loc[typo_conds]
            ax.plot(typo_labels, m_sub["acc_mean"] * 100, marker="o", label=m)
        ax.set_title(title)
        ax.set_ylabel("Accuracy (%)")
        ax.set_ylim(20, 100)
        ax.tick_params(axis="x", rotation=15)
        ax.legend(fontsize=8)
    fig.suptitle("Accuracy vs. Typo Noise Level", fontsize=13)
    plt.tight_layout()
    plt.savefig("results/plots/1_accuracy_vs_typos.png")
    plt.close()

    # 2. Accuracy Drop: Word vs Char TF-IDF across Messy Conditions
    messy_conds = ["romanized", "typo_20", "english_mix", "combined"]
    sub_best = summary[
        (summary["model"].isin(["LogisticRegression", "LinearSVM", "NaiveBayes", "ANN_MLP"]))
        & (summary["condition"].isin(messy_conds))
    ].copy()
    sub_best["drop_pct"] = sub_best["drop_mean"] * 100
    g = sns.catplot(
        data=sub_best,
        x="condition",
        y="drop_pct",
        hue="feature",
        col="model",
        kind="bar",
        col_wrap=2,
        height=3.6,
        aspect=1.2,
    )
    g.set_axis_labels("Noise Condition", "Accuracy Drop (%)")
    g.fig.subplots_adjust(top=0.9)
    g.fig.suptitle("Accuracy Drop: Word vs. Character TF-IDF (Lower is Better)")
    plt.savefig("results/plots/2_drop_word_vs_char.png")
    plt.close()

    # 3. Before vs After Noise Augmentation (Char TF-IDF)
    base_char = summary[(summary["feature"] == "char") & (summary["condition"].isin(messy_conds))].copy()
    base_char["training"] = "Clean Only"
    aug_char = aug[(aug["feature"] == "char") & (aug["condition"].isin(messy_conds))].copy()
    aug_char["training"] = "Noise Augmented"
    comb = pd.concat([base_char, aug_char], ignore_index=True)
    comb_sub = comb[comb["model"].isin(["LogisticRegression", "LinearSVM", "ANN_MLP"])]

    g2 = sns.catplot(
        data=comb_sub,
        x="condition",
        y="acc_mean",
        hue="training",
        col="model",
        kind="bar",
        height=3.8,
        aspect=1.0,
    )
    g2.set_axis_labels("Test Condition", "Accuracy")
    g2.fig.subplots_adjust(top=0.85)
    g2.fig.suptitle("Effect of Noise Augmentation on Char TF-IDF Models")
    plt.savefig("results/plots/3_noise_augmentation.png")
    plt.close()

    # 4. Confusion Matrix Comparison (LinearSVM Char: Clean vs Romanized)
    with open("results/confusion_matrices.json", "r", encoding="utf-8") as f:
        cm_data = json.load(f)
    labels = cm_data["labels"]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    for ax, key, title in zip(
        axes,
        ["char_LinearSVM_clean", "char_LinearSVM_romanized"],
        ["LinearSVM (Char) - Clean", "LinearSVM (Char) - Romanized"],
    ):
        cm = np.array(cm_data["matrices"][key])
        sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", xticklabels=labels, yticklabels=labels, ax=ax)
        ax.set_title(title)
        ax.set_xlabel("Predicted")
        ax.set_ylabel("True")
    plt.tight_layout()
    plt.savefig("results/plots/4_confusion_matrices.png")
    plt.close()


def main():
    df = load_balanced_dataset(raw_dir="data/raw", seed=42)
    km_res = run_kmeans_extra(df)
    ap_res = run_apriori_extra(df)
    with open("results/extras.json", "w", encoding="utf-8") as f:
        json.dump({"kmeans": km_res, "apriori": ap_res}, f, ensure_ascii=False, indent=2)
    make_plots()
    print("K-Means:", km_res)
    print("Plots saved to results/plots/")


if __name__ == "__main__":
    main()
