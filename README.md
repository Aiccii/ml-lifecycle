# Machine Learning Lifecycle Project

**Course**: Data & AI 5 / Artificial Intelligence
**Team Members**: Souhaib O., Yassine H., Yassine A.
**Dataset**: Telecom Customer Churn (7,043 instances × 21 features)
**Objective**: Build and deploy a complete ML pipeline for customer churn prediction

---

## Project Overview

This project demonstrates a complete machine learning lifecycle for predicting customer churn in a telecom company. The pipeline includes:

1. **Exploratory Data Analysis (EDA)** - Understanding data quality, distributions, and relationships
2. **Data Preprocessing** - Cleaning, imputation, feature engineering, and train/test splitting
3. **Model Selection** - Training and comparing multiple algorithms with hyperparameter tuning
4. **Evaluation** - Comprehensive performance analysis using appropriate metrics for imbalanced classification
5. **Deployment** (Optional) - Exposing the trained model via REST API

---

## Project Structure

```
ml-lifecycle/
├── data/
│   ├── raw/
│   │   └── telecom_customer_churn.csv       # Original dataset
│   └── processed/
│       ├── train.csv                         # Training split (80%, stratified)
│       └── test.csv                          # Test split (20%, stratified)
├── notebooks/
│   ├── 01_eda.ipynb                          # Exploratory Data Analysis
│   ├── 02_preprocessing.ipynb                # Data preprocessing and splitting
│   ├── 03_modeling.ipynb                     # Model training and tuning
│   ├── 04_evaluation.ipynb                   # Model evaluation and comparison
│   └── 05_deployment.ipynb                   # API deployment (optional)
├── src/
│   ├── data_preprocessing.py                 # Preprocessing utilities
│   ├── feature_engineering.py                # Feature transformation functions
│   ├── modeling.py                           # Model training utilities
│   ├── evaluation.py                         # Metrics and visualization functions
│   └── utils.py                              # Shared helper functions
├── app/
│   ├── main.py                               # Flask/FastAPI application (optional)
│   └── requirements.txt                      # API dependencies
├── models/                                   # Saved trained models (.pkl files)
├── CLAUDE.md                                 # Claude Code integration guide
└── README.md                                 # This file
```

---

## Dataset Description

**Source**: Telecom Customer Churn Dataset
**Instances**: 7,043 customers
**Features**: 21 columns (demographics, services, billing, contract details)
**Target Variable**: `Churn` (Yes/No)

**Key Characteristics**:
- Class imbalance: 26.5% churn rate (minority class)
- Multicollinearity: `TotalCharges` correlates with `tenure` (r=0.83) and `MonthlyCharges` (r=0.65)
- Missing values: 11 records in `TotalCharges` (linked to zero-tenure customers)
- High-risk segments: Month-to-month contracts (42.7% churn), fiber optic users (41.9% churn)

---

## Getting Started

### Prerequisites

- Python 3.8+
- Jupyter Notebook or JupyterLab
- Required libraries: see `requirements.txt` (if provided) or install manually:

```bash
pip install pandas numpy matplotlib seaborn scikit-learn imbalanced-learn xgboost statsmodels
```

### Running the Notebooks

Execute notebooks sequentially, as each depends on outputs from the previous step:

```bash
jupyter notebook
```

Then open and run in order:
1. `notebooks/01_eda.ipynb`
2. `notebooks/02_preprocessing.ipynb`
3. `notebooks/03_modeling.ipynb`
4. `notebooks/04_evaluation.ipynb`
5. `notebooks/05_deployment.ipynb` (optional)

**Important**: Use "Restart & Run All" to ensure reproducibility before final submission.

---

## Key Findings from EDA

- **Missing Data**: 11 `TotalCharges` entries for zero-tenure customers (imputed using `MonthlyCharges × tenure`)
- **Outliers**: Retained (represent legitimate high-value, long-tenure customers)
- **Multicollinearity**: Strong correlation between `TotalCharges`, `tenure`, and `MonthlyCharges` (VIF analysis confirms; tree-based models recommended)
- **Class Imbalance**: 26.5% churn rate requires stratified splitting and rebalancing techniques (SMOTE/class weights)
- **High-Risk Churn Segments**:
  - Month-to-month contracts: 42.7% churn
  - Fiber optic customers: 41.9% churn
  - Electronic check payment: 45.3% churn
  - Senior citizens: 41.7% churn

---

## Preprocessing Pipeline

**Implemented in**: `src/data_preprocessing.py` and `notebooks/02_preprocessing.ipynb`

**Steps**:
1. **Whitespace stripping** - Clean all text columns
2. **Category normalization** - Collapse "No internet/phone service" to "No"
3. **Type casting** - Convert numeric columns (handle `TotalCharges` errors)
4. **Missing value imputation** - `TotalCharges = MonthlyCharges × tenure` for 11 records
5. **Feature enrichment** - Derive 3 new features:
   - `num_add_on_services`: Count of subscribed services (0-6)
   - `has_internet_service`: Binary indicator
   - `contract_month_to_month`: Binary indicator
6. **Stratified train/test split** - 80/20 split with `random_state=42`

**Outputs**:
- `data/processed/train.csv` (5,634 rows × 24 columns)
- `data/processed/test.csv` (1,409 rows × 24 columns)

---

## Model Selection Strategy

**Approach**: Compare multiple algorithms suitable for imbalanced binary classification

**Candidate Models** (to be implemented in `03_modeling.ipynb`):
- Logistic Regression (baseline linear model)
- Random Forest (ensemble, handles multicollinearity)
- XGBoost / LightGBM (gradient boosting, handles imbalance with `scale_pos_weight`)
- Support Vector Machine (optional, with RBF kernel)
- Neural Network (optional, if computational resources allow)

**Hyperparameter Tuning**: GridSearchCV or RandomizedSearchCV with StratifiedKFold cross-validation

**Evaluation Metrics**: ROC-AUC, Precision, Recall, F1-Score (prioritize recall to catch churners)

---

## Evaluation Criteria

**Metrics** (from rubric):
- Data Understanding & EDA: 15%
- Implementation & Data Pipeline: 20%
- Model Selection & Justification: 15%
- Evaluation & Analysis: 20%
- Individual Oral Defense: 30%
- Deployment (Bonus): +5%

**Quality Standards**:
- All notebooks execute without errors (Restart & Run All)
- Clear markdown explanations before code blocks
- Justifications for all major decisions
- Reproducibility (random seeds set, relative paths)
- No data leakage (fit transformers only on training data)

---

## Team Contributions

**Souhaib O.** - Data & Preprocessing Lead:
- Notebook 01: EDA with visualizations, correlation analysis, VIF analysis
- Notebook 02: Preprocessing Part 1 (cleaning, imputation, train/test split)
- Modules: `src/data_preprocessing.py`, `src/utils.py`

**Yassine A.** - Feature Engineering & Model Selection Lead:
- Notebook 02: Preprocessing Part 2 (encoding, scaling, pipeline integration)
- Notebook 03: Model training, hyperparameter tuning, model comparison
- Modules: `src/feature_engineering.py`, `src/modeling.py`

**Yassine H.** - Evaluation & Deployment Lead:
- Notebook 04: Comprehensive evaluation, ROC curves, feature importance
- Notebook 05: API deployment (optional)
- Modules: `src/evaluation.py`, `app/main.py`

---

## Reproducibility Notes

- **Random Seeds**: All stochastic operations use `random_state=42`
- **Paths**: Relative paths used throughout (no hardcoded absolute paths)
- **Dependencies**: Install packages listed in Prerequisites section
- **Execution Order**: Run notebooks 01 → 05 sequentially

---

## Future Improvements

- Add automated unit tests for `src/` modules
- Implement SHAP values for model interpretability
- Deploy API to cloud platform (AWS/GCP/Azure)
- Add monitoring and drift detection for production use
- Explore deep learning approaches (LSTM for temporal patterns)

---

## License

This project is submitted as coursework for Data & AI 5 / Artificial Intelligence.

---

## Contact

For questions or collaboration, contact:
- Souhaib O.
- Yassine H.
- Yassine A.

**Submission Date**: October 27, 2025
