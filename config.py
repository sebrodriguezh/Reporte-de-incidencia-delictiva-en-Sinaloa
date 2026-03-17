from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

APP_TITLE = (
    "Reporte sobre las acciones clave de la Estrategia Nacional de Seguridad "
    "presentadas en conferencias matutinas"
)
EXTERNAL_STYLESHEETS = [
    "https://fonts.googleapis.com/css2?family=PT+Serif:wght@400;700&display=swap",
]

RAW_OPERATIVOS_PATH = DATA_DIR / "Gabinete_Seguridad_Capturas_Relevantes - OPERATIVOS.csv"
RAW_PERSONAS_PATH = DATA_DIR / "Gabinete_Seguridad_Capturas_Relevantes - PERSONAS.csv"
RAW_ASEGURAMIENTOS_PATH = DATA_DIR / "Gabinete_Seguridad_Capturas_Relevantes - ASEGURAMIENTOS.csv"

CLEAN_OPERATIVOS_PATH = DATA_DIR / "OPERATIVOS_LIMPIO.csv"
CLEAN_PERSONAS_PATH = DATA_DIR / "PERSONAS_LIMPIO.csv"
CLEAN_ASEGURAMIENTOS_PATH = DATA_DIR / "ASEGURAMIENTOS_LIMPIO.csv"

MUNICIPIOS_SHAPEFILE_PATH = DATA_DIR / "00mun.shp"
ENTIDADES_SHAPEFILE_PATH = DATA_DIR / "00ent.shp"
