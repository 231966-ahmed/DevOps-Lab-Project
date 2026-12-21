
import io
from pathlib import Path

import pandas as pd
import pytest

from backend.app import app

SAMPLE_CSV = Path(__file__).resolve().parent / "fixtures" / "sample.csv"


@pytest.fixture
def client():
    app.config["TESTING"] = True

    with app.test_client() as test_client:
        yield test_client


@pytest.fixture
def sample_csv():
    return pd.read_csv(SAMPLE_CSV).head(5)


def upload_csv(client, dataframe, model="random_forest", filename="sample.csv"):
    csv_data = dataframe.to_csv(index=False).encode("utf-8")

    return client.post(
        "/predict",
        data={
            "file": (io.BytesIO(csv_data), filename),
            "model": model
        },
        content_type="multipart/form-data"
    )


def test_home_endpoint(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json["status"] == "running"


def test_available_models_endpoint(client):
    response = client.get("/models")

    assert response.status_code == 200
    assert "random_forest" in response.json["available_models"]
    assert "xgboost" in response.json["available_models"]


def test_missing_csv_file(client):
    response = client.post("/predict", data={})

    assert response.status_code == 400
    assert "No CSV file uploaded" in response.json["error"]


def test_invalid_file_type(client, sample_csv):
    response = upload_csv(
        client,
        sample_csv,
        filename="sample.txt"
    )

    assert response.status_code == 400
    assert "Please upload a CSV file" in response.json["error"]


def test_missing_required_features(client):
    incomplete_data = pd.DataFrame({
        "flow_duration": [1.5],
        "label": ["Normal"]
    })

    response = upload_csv(client, incomplete_data)

    assert response.status_code == 400
    assert "Missing required columns" in response.json["error"]


def test_invalid_model_selection(client, sample_csv):
    response = upload_csv(
        client,
        sample_csv,
        model="invalid_model"
    )

    assert response.status_code == 400
    assert "Invalid model" in response.json["error"]


def test_empty_csv(client):
    empty_data = pd.DataFrame(columns=["flow_duration"])

    response = upload_csv(client, empty_data)

    assert response.status_code == 400
    assert "CSV file is empty" in response.json["error"]


@pytest.mark.parametrize(
    "model_name",
    ["random_forest", "xgboost"]
)
def test_real_model_prediction(client, sample_csv, model_name):
    response = upload_csv(
        client,
        sample_csv,
        model=model_name
    )

    assert response.status_code == 200

    result = response.json

    assert result["success"] is True
    assert result["model_used"] == model_name
    assert result["total_records"] == 5
    assert len(result["results"]) == 5
    assert len(result["prediction_counts"]) > 0

    for index, prediction in enumerate(result["results"], start=1):
        assert prediction["row"] == index
        assert isinstance(prediction["prediction"], str)
        assert prediction["prediction"] != ""
