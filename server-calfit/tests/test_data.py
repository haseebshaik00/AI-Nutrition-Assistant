from pathlib import Path

import pandas as pd
import pytest
from pandas.errors import MergeError

from app.model import FEATURES, load_training_data


def test_source_data_merges_to_expected_feature_matrix():
    features, target = load_training_data()
    assert list(features.columns) == FEATURES
    assert len(features) == len(target) == 15000
    assert set(features["Gender"].unique()) == {0, 1}
    assert (features["BMI"] > 0).all()
    assert target.notna().all()


def test_duplicate_user_ids_are_rejected(tmp_path: Path):
    pd.DataFrame({
        "User_ID": [1, 1], "Gender": ["male", "male"], "Age": [30, 30],
        "Height": [170, 170], "Weight": [70, 70], "Duration": [30, 30],
        "Heart_Rate": [120, 120], "Body_Temp": [38.5, 38.5],
    }).to_csv(tmp_path / "exercise.csv", index=False)
    pd.DataFrame({"User_ID": [1], "Calories": [200]}).to_csv(
        tmp_path / "calories.csv", index=False
    )
    with pytest.raises(MergeError):
        load_training_data(tmp_path)
