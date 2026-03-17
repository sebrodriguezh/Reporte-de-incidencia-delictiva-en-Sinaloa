import geopandas as gpd
import pandas as pd

from config import (
    CLEAN_ASEGURAMIENTOS_PATH,
    CLEAN_OPERATIVOS_PATH,
    CLEAN_PERSONAS_PATH,
    ENTIDADES_SHAPEFILE_PATH,
    MUNICIPIOS_SHAPEFILE_PATH,
    RAW_ASEGURAMIENTOS_PATH,
    RAW_OPERATIVOS_PATH,
    RAW_PERSONAS_PATH,
)
from processing.loader import load_dataframe
from processing.mapping import (
    MAPEO_CANTIDAD_AUSENTE,
    MAPEO_CANTIDAD_PRESENTE,
    MAPEO_CORRECCION_CIUDADES,
    MAPEO_CORRECCION_ENTIDADES,
    MAPEO_EXCEPCIONES_DELITO,
    MAPEO_HOMOLOGACION_CARTEL,
    MAPEO_HOMOLOGACION_FUENTE,
)

pd.set_option("display.max_rows", 2500)
pd.set_option("display.width", 2400)


def limpiar_y_sobreescribir_columna(df, columna, mapeo, nombres_validos, tipo_ubicacion):
    """Limpia columnas con valores compuestos contra listas de INEGI."""
    df_expandido = df[columna].astype(str).str.split(",").explode().str.strip()
    corregidos = df_expandido.map(mapeo)
    finales = corregidos.fillna(df_expandido)

    nombres_no_encontrados = set(finales.unique()).difference(nombres_validos)
    if nombres_no_encontrados:
        print(f"\nPENDIENTE DE CORRECCIÓN: Las siguientes {tipo_ubicacion} NO están en INEGI:")
        df_errores = pd.DataFrame({"Pendiente": list(nombres_no_encontrados)}).sort_values(
            by="Pendiente"
        )
        print(df_errores.to_string(index=False, header=False))

    agrupados = (
        finales.astype(str)
        .groupby(finales.index)
        .apply(lambda values: ", ".join(sorted(values.unique())))
    )
    df[columna] = agrupados


def limpiar_columna_texto(df, columna, mapeo_excepciones=None, mapeo_homologacion=None):
    col_normalizada = df[columna].astype(str).str.lower().str.strip()

    if mapeo_excepciones:
        col_limpia_temp = col_normalizada.map(mapeo_excepciones).fillna(col_normalizada)
    else:
        col_limpia_temp = col_normalizada

    col_limpia_final = (
        col_limpia_temp.str.replace(r"\s+y\s+|/", ",", regex=True)
        .str.replace(r"\.", ",", regex=True)
        .str.replace(r"\s+por\s+|\s+a\s+", " ", regex=True)
        .str.replace(r",+", ",", regex=True)
        .str.strip(",")
        .str.strip()
    )

    df_expandido = col_limpia_final.str.split(",").explode().str.strip()
    if mapeo_homologacion:
        homologados = df_expandido.map(mapeo_homologacion)
        df_expandido_final = homologados.fillna(df_expandido)
    else:
        df_expandido_final = df_expandido

    agrupados = (
        df_expandido_final.astype(str)
        .groupby(df_expandido_final.index)
        .apply(lambda values: ", ".join(sorted(values.unique())))
    )

    df[columna] = agrupados


def main():
    df_operativos = load_dataframe(RAW_OPERATIVOS_PATH)
    df_personas = load_dataframe(RAW_PERSONAS_PATH)
    df_aseguramientos = load_dataframe(RAW_ASEGURAMIENTOS_PATH)
    gdf_municipios = gpd.read_file(MUNICIPIOS_SHAPEFILE_PATH)
    gdf_entidades = gpd.read_file(ENTIDADES_SHAPEFILE_PATH)

    print("Datos de operativos y shapefiles cargados correctamente.")

    ciudades_validas_inegi = set(gdf_municipios["NOMGEO"].unique().tolist())
    entidades_validas_inegi = set(gdf_entidades["NOMGEO"].unique().tolist())

    limpiar_y_sobreescribir_columna(
        df_operativos,
        "Lugar_Ciudad",
        MAPEO_CORRECCION_CIUDADES,
        ciudades_validas_inegi,
        "municipios",
    )
    limpiar_y_sobreescribir_columna(
        df_operativos,
        "Lugar_Estado",
        MAPEO_CORRECCION_ENTIDADES,
        entidades_validas_inegi,
        "entidades",
    )

    limpiar_columna_texto(df_operativos, "Delito", MAPEO_EXCEPCIONES_DELITO)
    limpiar_columna_texto(df_operativos, "Fuente", None, MAPEO_HOMOLOGACION_FUENTE)
    limpiar_columna_texto(df_personas, "Cartel_Organization", None, MAPEO_HOMOLOGACION_CARTEL)

    df_aseguramientos["Tipo_Articulo"] = (
        df_aseguramientos["Tipo_Articulo"].astype(str).str.lower().str.strip()
    )

    es_numerico = df_aseguramientos["Cantidad"].notna()
    df_aseguramientos.loc[es_numerico, "Tipo_Articulo"] = (
        df_aseguramientos.loc[es_numerico, "Tipo_Articulo"].replace(MAPEO_CANTIDAD_PRESENTE)
    )
    df_aseguramientos.loc[~es_numerico, "Tipo_Articulo"] = (
        df_aseguramientos.loc[~es_numerico, "Tipo_Articulo"].replace(MAPEO_CANTIDAD_AUSENTE)
    )

    df_operativos["Valor_Asegurado_MXN"] = df_operativos["Valor_Asegurado_MXN"].astype(float)

    df_operativos.to_csv(CLEAN_OPERATIVOS_PATH, index=False, encoding="utf-8")
    df_aseguramientos.to_csv(CLEAN_ASEGURAMIENTOS_PATH, index=False, encoding="utf-8")
    df_personas.to_csv(CLEAN_PERSONAS_PATH, index=False, encoding="utf-8")

    print("Archivos limpios actualizados.")


if __name__ == "__main__":
    main()
