import pandas as pd
import pytest

from benchmark.real_lucas.ancillary import ancillary_audit, merge_ancillary, prepare_ancillary
from benchmark.real_lucas.b2_spatial_robust import CLIMATE_CORE, feature_families
from benchmark.real_lucas.config import B1_ENVIRONMENTAL_FEATURES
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


def test_ancillary_merge_uses_official_point_identifier_and_safe_features():
    primary = pd.DataFrame({
        "Point_ID": [1001, 1002],
        "_soc": [12.0, 18.0],
        "_lat": [41.0, 42.0],
        "_lon": [2.0, 3.0],
    })
    raw_ancillary = pd.DataFrame({
        "POI": [1001, 1002],
        "CLIMA_Cod": ["Csa", "Cfb"],
        "Elevation": [120.0, 240.0],
        "Slope": [3.5, 7.0],
        "Aspect": [90.0, 180.0],
        "BioGeo": ["Mediterranean", "Continental"],
        "Natura2000_sitecode1": ["SITE_A", None],
        "Natura2000_sitecode2": [None, None],
        "Soil_Group": ["Cambisols", "Luvisols"],
        "Soil_Code": ["CM", "LV"],
        "AlpsConv": ["N", "N"],
        **{f"BIO{i}": [float(i), float(i + 1)] for i in range(1, 20)},
    })

    prepared = prepare_ancillary(raw_ancillary)
    merged = merge_ancillary(primary, prepared)
    audit = ancillary_audit(raw_ancillary, prepared, merged).set_index("feature")

    assert "POI" not in prepared.columns
    assert "Natura2000_sitecode1" not in prepared.columns
    assert "Natura2000_present" in B1_ENVIRONMENTAL_FEATURES
    assert merged.loc[0, "Natura2000_present"] == "yes"
    assert pytest.approx(merged.loc[0, "Aspect_sin"], abs=1e-9) == 1.0
    assert audit.loc["POI", "status"] == "rejected"
    assert audit.loc["Natura2000_sitecode1", "status"] == "rejected"


def test_b2_feature_families_are_predefined_and_compact():
    df = pd.DataFrame({
        "LC": ["B11", "B12"],
        "LU": ["U111", "U112"],
        "NUTS_0": ["ES", "DE"],
        "NUTS_1": ["ES1", "DE1"],
        "NUTS_2": ["ES11", "DE11"],
        "NUTS_3": ["ES111", "DE111"],
        "LC0_Desc": ["Cropland", "Grassland"],
        "LC1_Desc": ["Cereals", "Pasture"],
        "LU1_Desc": ["Agriculture", "Grazing"],
        "_lat": [41.0, 52.0],
        "_lon": [-3.0, 11.0],
        "_country": ["ES", "DE"],
        "_land_cover": ["Cropland", "Grassland"],
        "_land_use": ["Agriculture", "Grazing"],
        "Elevation_ancillary": [100.0, 200.0],
        "Slope": [2.0, 8.0],
        "Aspect_sin": [0.0, 1.0],
        "Aspect_cos": [1.0, 0.0],
        "Soil_Group": ["Cambisols", "Luvisols"],
        "Soil_Code": ["CM", "LV"],
        "BioGeo": ["Mediterranean", "Continental"],
        **{f"BIO{i}": [float(i), float(i + 1)] for i in range(1, 20)},
    })
    families = feature_families(df)
    assert set(CLIMATE_CORE) == {"BIO1", "BIO4", "BIO5", "BIO6", "BIO12", "BIO15", "BIO16", "BIO17"}
    assert all(feature in families["F2_climate_core"] for feature in CLIMATE_CORE)
    assert "BIO2" not in families["F2_climate_core"]
    assert len([f for f in families["F5_full_b1"] if f.startswith("BIO")]) == 19
