from functools import lru_cache

import geopandas as gpd
import pandas as pd

from config import (
    CLEAN_ASEGURAMIENTOS_PATH,
    CLEAN_OPERATIVOS_PATH,
    CLEAN_PERSONAS_PATH,
    MUNICIPIOS_SHAPEFILE_PATH,
)


def load_dataframe(path):
    df = pd.read_csv(path)
    if "Fecha" in df.columns:
        df["Fecha"] = pd.to_datetime(df["Fecha"], errors="coerce")
    return df


@lru_cache(maxsize=1)
def get_operativos_df():
    return load_dataframe(CLEAN_OPERATIVOS_PATH)


@lru_cache(maxsize=1)
def get_personas_df():
    return load_dataframe(CLEAN_PERSONAS_PATH)


@lru_cache(maxsize=1)
def get_aseguramientos_df():
    return load_dataframe(CLEAN_ASEGURAMIENTOS_PATH)


@lru_cache(maxsize=1)
def get_municipios_gdf():
    return gpd.read_file(MUNICIPIOS_SHAPEFILE_PATH)
