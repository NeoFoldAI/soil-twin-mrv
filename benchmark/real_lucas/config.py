from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data" / "external" / "lucas2015"
DOCS_DIR = ROOT / "docs" / "real_benchmark"
FIGURE_DIR = DOCS_DIR / "figures"

SELECTED_COUNTRIES = {
    "ES": "Spain",
    "PT": "Portugal",
    "AT": "Austria",
    "DE": "Germany",
    "RO": "Romania",
    "SI": "Slovenia",
}

SOC_CANDIDATES = ["OC", "SOC", "ORGANIC_CARBON", "ORGANIC CARBON", "Organic carbon", "oc"]
COUNTRY_CANDIDATES = ["NUTS_0", "NUTS0", "COUNTRY", "CNTR_CODE", "MS", "country"]
LAT_CANDIDATES = ["_lat", "GPS_LAT", "TH_LAT", "LAT", "latitude", "Latitude", "Y_WGS84", "POINT_Y"]
LON_CANDIDATES = ["_lon", "GPS_LONG", "GPS_LON", "TH_LONG", "LON", "LONG", "longitude", "Longitude", "X_WGS84", "POINT_X"]
LAND_COVER_CANDIDATES = ["LC0_Desc", "LC1_Desc", "LC_Desc", "LC", "LAND_COVER", "land_cover"]
LAND_USE_CANDIDATES = ["LU1_Desc", "LU_Desc", "LU", "LAND_USE", "land_use"]

REJECT_EXACT = {
    "POINT_ID", "Point_ID", "point_id", "SOIL_ID", "Soil_ID", "soil_id",
    "OC", "SOC", "ORGANIC_CARBON", "Organic carbon", "organic_carbon",
    "N", "P", "K", "PH", "pH(CaCl2)", "pH(H2O)", "pH_CaCl2", "pH_H2O", "pH_H20", "CaCO3", "CACO3",
    "EC", "Clay", "Sand", "Silt", "Coarse",
}

REJECT_SUBSTRINGS = [
    "organic", "carbon", "soc", "point_id", "soil_id", "sample_id",
    "nitrogen", "phosph", "potassium", "caco", "ph_", "ph ", "ph(", "clay",
    "sand", "silt", "coarse", "texture",
]

DIAGNOSTIC_ONLY = {"pH(CaCl2)", "pH(H2O)", "pH_CaCl2", "pH_H2O", "N", "P", "K", "CaCO3", "EC", "Clay", "Sand", "Silt", "Coarse"}

AGRICULTURAL_KEYWORDS = [
    "cropland", "arable", "crop", "cereals", "maize", "rice", "permanent crop",
    "orchard", "vineyard", "olive", "agriculture", "agricultural",
]
