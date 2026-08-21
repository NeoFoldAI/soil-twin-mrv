import pandas as pd
import pytest

from benchmark.real_lucas.features import accepted_features, agricultural_subset, leakage_table, normalise_lucas
from benchmark.real_lucas.io import LucasDataMissing, find_primary_lucas_table


def test_lucas_normalisation_and_agricultural_subset():
    df = pd.DataFrame({
        "OC": [12.0, 35.0],
        "NUTS_0": ["ES", "DE"],
        "GPS_LAT": [41.0, 52.0],
        "GPS_LONG": [-3.0, 11.0],
        "LC0_Desc": ["Cropland", "Woodland"],
        "LU1_Desc": ["Agriculture", "Forestry"],
    })
    normalised, columns = normalise_lucas(df)
    assert columns["soc"] == "OC"
    assert normalised["_soc"].tolist() == [12.0, 35.0]
    agri, rule = agricultural_subset(normalised)
    assert len(agri) == 1
    assert "Cropland" in rule or "cropland" in rule


def test_lucas_leakage_audit_rejects_target_and_lab_shortcuts():
    df = pd.DataFrame({
        "OC": [10.0],
        "POINT_ID": [1],
        "pH_CaCl2": [6.5],
        "N": [1.2],
        "NUTS_0": ["ES"],
        "LC0_Desc": ["Cropland"],
        "GPS_LAT": [41.0],
        "GPS_LONG": [-3.0],
    })
    audit = leakage_table(df).set_index("feature")
    assert audit.loc["OC", "status"] == "rejected"
    assert audit.loc["POINT_ID", "status"] == "rejected"
    assert audit.loc["pH_CaCl2", "status"] == "diagnostic-only"
    features = accepted_features(df)
    assert "OC" not in features
    assert "POINT_ID" not in features


def test_lucas_missing_data_raises_clear_error(tmp_path):
    with pytest.raises(LucasDataMissing):
        find_primary_lucas_table(tmp_path)
