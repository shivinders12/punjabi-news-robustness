# Punjabi News Classification: Robustness Under Romanization, Typos & Code-Mixing

**Live Demo:** https://punjabi-news-robustness.onrender.com/

A controlled machine learning robustness study evaluating 7 classical ML models (UML501) on **4,731 deduplicated Punjabi news headlines** across **Word TF-IDF** vs. **Character n-gram TF-IDF** under clean, Romanized, typo-perturbed, English code-mixed, and combined test conditions—plus noise-augmented retraining, K-Means clustering, Apriori pattern mining, and two interactive web apps.

---

## Key Results (3-Seed Mean ± SD, 4,731 Headlines)

| Model (Char TF-IDF 2–5g) | Clean | Typos (20%) | English-Mix | Romanized (Before Aug) | Romanized (After Aug) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **LinearSVM** | 93.6% | 92.9% | 85.9% → **93.1%** | 47.4% | **92.1%** |
| **ANN (MLP)** | **93.7%** | **93.1%** | 84.4% → **92.9%** | 45.3% | **91.7%** |
| **Logistic Regression** *(deployed)* | 92.9% | 92.5% | 86.5% → **93.0%** | 46.1% | **91.2%** |
| **KNN (k=5)** | 90.8% | 89.2% | — | 52.4% | **89.5%** |
| **Naive Bayes** | 89.7% | 87.9% | — | 42.6% | **88.4%** |
| **Random Forest** | 85.3% | 84.1% | — | 46.6% | **79.2%** |
| **Decision Tree** | 74.0% | 72.1% | — | 42.7% | **72.3%** |

- **K-Means (`k=5`, unlabeled Char TF-IDF):** Purity = `77.3%`, NMI = `0.5211`, ARI = `0.4434`
- **Dataset:** `L3Cube-IndicNews` Punjabi Short Headlines (`SHC`), deduplicated from 34,019 raw rows to 6,899 unique rows, using 5 categories (`Health`, `Crime`, `World`, `Education`, `Sports`) with `class_weight="balanced"`.

---

## Project Structure

```text
├── app.py                                      # Single-headline robustness demo (http://localhost:8000)
├── newsroom_app.py                             # Batch CSV/TXT/PDF newsroom sorter (http://localhost:8001)
├── Punjabi_News_Logistic_Regression.ipynb      # End-to-end Logistic Regression notebook
├── Punjabi_News_Classification_Report.docx     # Full project report
├── Punjabi_News_Classification_v2.pptx         # Project presentation (12 slides)
├── sample_punjabi_newspaper.csv                # Sample CSV for batch sorter demo
├── sample_punjabi_newspaper.pdf                # Sample Unicode PDF for batch sorter demo
├── data/raw/                                   # L3Cube-IndicNews Punjabi SHC CSV splits
├── models/punjabi_news_clf.joblib              # Saved noise-augmented Logistic Regression bundle
├── results/                                    # Experiment CSVs, JSONs, and plots/
└── src/
    ├── data_prep.py                            # Deduplication & split-first, clean-second (70/10/20)
    ├── noise.py                                # Romanization, typos (5/10/20%), English-mix, combined
    ├── run_experiments.py                      # 7 models × 2 TF-IDF types × 7 conditions × 3 seeds
    ├── noise_augmentation.py                   # Noise-augmented retraining experiment
    ├── extras_and_plots.py                     # K-Means, Apriori, and matplotlib/seaborn charts
    ├── train_save_model.py                     # Trains & saves the deployed web model
    ├── generate_report_and_ppt.py              # Builds .docx report
    └── make_pro_ppt.py                         # Builds 12-slide presentation
```

---

## Quick Start

### 1. Run the Interactive Web Apps
```bash
# Single-headline robustness tester (http://localhost:8000)
python app.py

# Newsroom batch CSV/TXT/PDF multi-label sorter (http://localhost:8001)
python newsroom_app.py
```

### 2. Reproduce All Experiments & Plots
```bash
python src/run_experiments.py
python src/noise_augmentation.py
python src/extras_and_plots.py
python src/train_save_model.py
```
