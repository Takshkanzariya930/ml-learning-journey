"""Tests for the churn prediction API.

Put this file at projects/churn_prediction_api/tests/test_api.py and run,
from projects/churn_prediction_api:

    pip install pytest httpx
    pytest -q
"""
import os
import sys

import pytest

# app.py loads "model/churn_model.joblib" by a relative path when it is
# imported, so run from the API folder and make it importable.
API_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(API_DIR)
sys.path.insert(0, API_DIR)

from fastapi.testclient import TestClient  # noqa: E402
import app.app as api  # noqa: E402

client = TestClient(api.app)

VALID_CUSTOMER = {
    "Gender": "Female",
    "Senior_Citizen": "No",
    "Partner": "No",
    "Dependents": "No",
    "Tenure_Months": 3,
    "Phone_Service": "Yes",
    "Multiple_Lines": "No",
    "Internet_Service": "Fiber optic",
    "Online_Security": "No",
    "Online_Backup": "No",
    "Device_Protection": "No",
    "Tech_Support": "No",
    "Streaming_TV": "No",
    "Streaming_Movies": "No",
    "Contract": "Month-to-month",
    "Paperless_Billing": "Yes",
    "Payment_Method": "Electronic check",
    "Monthly_Charges": 80.0,
}


class FakeModel:
    """Stands in for the real model and returns a fixed P(churn)."""

    def __init__(self, churn_probability):
        self.p = churn_probability
        self.last_input = None

    def predict_proba(self, df):
        self.last_input = df
        return [[1 - self.p, self.p]]


@pytest.fixture
def fake_model(monkeypatch):
    def _use(p):
        fake = FakeModel(p)
        monkeypatch.setattr(api, "model", fake)
        return fake
    return _use


# Basic endpoints

def test_home():
    r = client.get("/")
    assert r.status_code == 200
    assert r.json() == {"message": "Churn Prediction API"}


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "OK"


# Threshold logic (cutoff 0.3 on P(churn))

@pytest.mark.parametrize(
    "p, expected",
    [
        (0.10, "No-Churn"),
        (0.29, "No-Churn"),
        (0.30, "Churn"),   # exactly at the cutoff counts as churn
        (0.31, "Churn"),
        (0.68, "Churn"),   # under 0.5 would also be churn; old 0.5/0.7 bugs fail here
        (0.95, "Churn"),
    ],
)
def test_prediction_around_threshold(fake_model, p, expected):
    fake_model(p)
    r = client.post("/predict", json=VALID_CUSTOMER)
    assert r.status_code == 200
    assert r.json()["Prediction"] == expected


def test_churn_confidence_is_churn_probability(fake_model):
    fake_model(0.45)
    body = client.post("/predict", json=VALID_CUSTOMER).json()
    assert body["Prediction"] == "Churn"
    assert body["Confidence"] == pytest.approx(0.45)
    assert body["ChurnProbability"] == pytest.approx(0.45)


def test_no_churn_confidence_is_no_churn_probability(fake_model):
    fake_model(0.20)
    body = client.post("/predict", json=VALID_CUSTOMER).json()
    assert body["Prediction"] == "No-Churn"
    assert body["Confidence"] == pytest.approx(0.80)
    assert body["ChurnProbability"] == pytest.approx(0.20)


def test_total_charges_sent_to_model(fake_model):
    fake = fake_model(0.5)
    client.post("/predict", json=VALID_CUSTOMER)
    df = fake.last_input
    assert df["Total Charges"].iloc[0] == pytest.approx(3 * 80.0)
    assert df["Tenure Months"].iloc[0] == 3


# Input validation

@pytest.mark.parametrize(
    "field, bad_value",
    [
        ("Gender", "Other"),
        ("Contract", "Weekly"),
        ("Tenure_Months", -1),
        ("Monthly_Charges", -5.0),
    ],
)
def test_bad_input_rejected(field, bad_value):
    payload = {**VALID_CUSTOMER, field: bad_value}
    r = client.post("/predict", json=payload)
    assert r.status_code == 422


def test_missing_field_rejected():
    payload = dict(VALID_CUSTOMER)
    payload.pop("Contract")
    r = client.post("/predict", json=payload)
    assert r.status_code == 422


# Smoke test with the real model file

def test_real_model_gives_valid_probabilities():
    r = client.post("/predict", json=VALID_CUSTOMER)
    assert r.status_code == 200
    body = r.json()
    p = body["ChurnProbability"]
    assert 0.0 <= p <= 1.0
    assert body["Prediction"] == ("Churn" if p >= 0.3 else "No-Churn")


def test_real_model_risk_order():
    """A risky customer should score higher than a loyal one."""
    loyal = {
        **VALID_CUSTOMER,
        "Tenure_Months": 60,
        "Contract": "Two year",
        "Internet_Service": "DSL",
        "Online_Security": "Yes",
        "Tech_Support": "Yes",
        "Payment_Method": "Bank transfer (automatic)",
        "Monthly_Charges": 55.0,
    }
    risky_p = client.post("/predict", json=VALID_CUSTOMER).json()["ChurnProbability"]
    loyal_p = client.post("/predict", json=loyal).json()["ChurnProbability"]
    assert risky_p > loyal_p
