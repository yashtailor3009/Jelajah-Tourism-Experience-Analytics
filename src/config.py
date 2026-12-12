"""
config.py
---------
Central configuration. Every path, colour and business constant lives here so
that the SQL scripts, the Streamlit app, the PDF report and the deck all stay
consistent. Change a value once and every deliverable picks it up.
"""
from pathlib import Path

# --------------------------------------------------------------------------- #
# Paths (resolved relative to the project root, so the repo is portable)
# --------------------------------------------------------------------------- #
ROOT_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT_DIR / "data" / "raw"
PROCESSED_DIR = ROOT_DIR / "data" / "processed"
DB_PATH = PROCESSED_DIR / "tourism.db"
SQL_DIR = ROOT_DIR / "sql"
MODEL_DIR = ROOT_DIR / "models"
ASSETS_DIR = ROOT_DIR / "assets"
REPORT_DIR = ROOT_DIR / "reports"

# Raw file name -> logical table name
RAW_FILES = {
    "transaction": "Transaction.xlsx",
    "user": "User.xlsx",
    "item": "Item.xlsx",
    "updated_item": "Updated_Item.xlsx",
    "type": "Type.xlsx",
    "mode": "Mode.xlsx",
    "city": "City.xlsx",
    "country": "Country.xlsx",
    "region": "Region.xlsx",
    "continent": "Continent.xlsx",
}

# --------------------------------------------------------------------------- #
# Data-quality fix: Item.AttractionCityId uses a *local* code (1, 2, 3) that
# does NOT match City.CityId (CityId 1 = Douala, Cameroon). The addresses prove
# the attractions are in Bali, Malang and Yogyakarta, so we remap them to the
# real CityId values that exist in City.xlsx (all CountryId 101 = Indonesia).
# --------------------------------------------------------------------------- #
ATTRACTION_CITY_MAP = {
    1: {"CityId": 3013, "CityName": "Bali"},
    2: {"CityId": 3156, "CityName": "Malang"},
    3: {"CityId": 3296, "CityName": "Yogyakarta"},
}

# Indonesian climate seasons (used for seasonality insights)
SEASON_MAP = {m: ("Dry Season" if 4 <= m <= 10 else "Wet Season") for m in range(1, 13)}
MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
               "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

# --------------------------------------------------------------------------- #
# Brand identity: "Jelajah" (Indonesian for *explore*). Colours are drawn from
# the destinations themselves: lagoon water, rice terraces, volcanic stone,
# temple sunsets.
# --------------------------------------------------------------------------- #
BRAND = {
    "name": "Jelajah",
    "tagline": "Tourism Experience Analytics",
    "ink": "#13293D",        # volcanic stone (text / dark surfaces)
    "lagoon": "#0B7A75",     # primary
    "terrace": "#7BA05B",    # secondary
    "marigold": "#F2A541",   # highlight
    "lava": "#E4572E",       # alert / negative
    "mist": "#EEF4F3",       # light surface
    "white": "#FFFFFF",
}
# Ordered categorical palette for charts
PALETTE = ["#0B7A75", "#F2A541", "#7BA05B", "#E4572E", "#3D5A80", "#9C6644",
           "#5FB3A6", "#C5D86D", "#B5838D", "#6D597A"]
MODE_COLORS = {"Couples": "#0B7A75", "Family": "#F2A541", "Friends": "#7BA05B",
               "Solo": "#3D5A80", "Business": "#E4572E"}

RANDOM_STATE = 42
