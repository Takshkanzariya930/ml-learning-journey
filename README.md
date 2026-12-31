# ML Learning Journey

My machine learning and deep learning work, from Python basics to a deployed model. The `projects/` folder holds five complete projects, and `learning/` holds the notebooks I studied from.

By **Taksh Kanzariya**, Computer Engineering student at A.D. Patel Institute of Technology, India.

**Live demo:** [Customer Churn Prediction app](https://churn-prediction-api-g2s5.onrender.com/) (it may take a moment to wake up)

---

## Projects

| Project | Task | Final model | Test result |
| --- | --- | --- | --- |
| [CIFAR-10 Image Classifier](projects/cifar10_image_classifier) | 10-class image classification | 3-block CNN (PyTorch) | 78.2% accuracy |
| [Customer Churn Prediction](projects/customer_churn_prediction) | Binary classification | Logistic Regression, threshold 0.3 | Recall 0.75, precision 0.52, ROC-AUC 0.84 |
| [Churn Prediction API](projects/churn_prediction_api) | Deployment | The churn model behind an API and web app | 18 automated tests |
| [House Price Regression](projects/house_price_regression) | Regression | Linear Regression on log price | RMSE $23,127, R² 0.93 |
| [Credit Default Prediction](projects/credit_default_prediction) | Imbalanced classification | Random Forest, threshold 0.35 | Recall 0.78, precision 0.34, ROC-AUC 0.77 |

### CIFAR-10 Image Classifier

- Built a small CNN from scratch and ran three controlled experiments: baseline, augmentation, and augmentation with weight decay
- Augmentation raised validation accuracy from 73% to 79%; weight decay added no clear gain
- Used the test set only for the final model, then analysed its errors with a confusion matrix (cat vs dog is the main weakness)

### Customer Churn Prediction and API

- Removed leakage columns, then compared Logistic Regression, Random Forest and XGBoost
- Chose Logistic Regression: its ROC-AUC matched XGBoost's, with higher recall and a simpler model
- Lowered the decision threshold from 0.5 to 0.3, which raised churn recall from 0.60 to 0.75 and reduced precision from 0.64 to 0.52
- Served the model with FastAPI and a Streamlit frontend, packaged it with Docker and deployed it on Render

### House Price Regression

- Compared six model types, each with and without a log-transformed target
- Log-transforming the price cut Linear Regression's RMSE from $29,677 to $23,127, the best result of all twelve

### Credit Default Prediction

- Compared Logistic Regression with Random Forest on an imbalanced dataset
- Chose a low threshold to catch more defaulters, accepting more false alarms

> **Evaluation note:** in the churn, credit and house price projects, I chose the threshold or final model using the test set, so those results are probably slightly optimistic. The CIFAR-10 project fixes this with a separate validation set.

---

## Learning Notebooks

| Folder | Topics |
| --- | --- |
| [01_python_for_ml](learning/01_python_for_ml) | Python, NumPy, Pandas, data cleaning, visualization |
| [02_math_for_ml](learning/02_math_for_ml) | Vectors and matrices, statistics, probability, gradients |
| [03_machine_learning](learning/03_machine_learning) | Linear and logistic regression, KNN, trees, Random Forest, gradient boosting, cross-validation, SHAP, error analysis, imbalanced data, drift |
| [04_deep_learning](learning/04_deep_learning) | PyTorch tensors, autograd, training loops, regularization, optimization, CNNs, transfer learning, learning-rate scheduling |

In the transfer learning notebook, a fine-tuned ResNet-18 reached 88% validation accuracy on CIFAR-10, compared with 74% for a CNN trained from scratch.

---

## Tech Stack

- **Languages and data:** Python, Pandas, NumPy
- **Machine learning:** scikit-learn, XGBoost, SHAP
- **Deep learning:** PyTorch, torchvision
- **Deployment:** FastAPI, Pydantic, Streamlit, Docker, Render
- **Testing:** pytest
- **Visualization:** Matplotlib, Seaborn

---

## Running the Projects

```bash
git clone https://github.com/Takshkanzariya930/ml-learning-journey.git
cd ml-learning-journey
```

**Churn API and web app**

```bash
cd projects/churn_prediction_api
docker build -t churn-app .
docker run -p 8501:8501 churn-app
```

Then open `http://localhost:8501`.

**Churn API tests**

```bash
cd projects/churn_prediction_api
pip install -r requirements.txt pytest httpx
pytest -q
```

**Notebooks**

```bash
pip install jupyter pandas numpy scikit-learn xgboost shap matplotlib seaborn openpyxl xlrd
```

CSV files are not stored in this repository, so prepare the data first:

| Project | Data setup |
| --- | --- |
| Customer churn | Convert `data/Telco_customer_churn.xlsx` to CSV (command below) |
| Credit default | Convert `data/default of credit card clients.xls` to CSV (command below) |
| House prices | Download `train.csv` from [Kaggle](https://www.kaggle.com/c/house-prices-advanced-regression-techniques/data) into `projects/house_price_regression/data/` |
| CIFAR-10 | Follow the [project README](projects/cifar10_image_classifier#how-to-run); needs a CUDA GPU |

Run this in Python from the repository root:

```python
import pandas as pd

churn = "projects/customer_churn_prediction/data/"
pd.read_excel(churn + "Telco_customer_churn.xlsx").to_csv(
    churn + "Telco_customer_churn.csv", index=False)

credit = "projects/credit_default_prediction/data/"
pd.read_excel(credit + "default of credit card clients.xls", index_col=0).to_csv(
    credit + "data.csv")
```

---

## Repository Structure

```
ml-learning-journey
├── learning
│   ├── 01_python_for_ml
│   ├── 02_math_for_ml
│   ├── 03_machine_learning
│   └── 04_deep_learning
├── projects
│   ├── churn_prediction_api
│   ├── cifar10_image_classifier
│   ├── credit_default_prediction
│   ├── customer_churn_prediction
│   └── house_price_regression
└── README.md
```