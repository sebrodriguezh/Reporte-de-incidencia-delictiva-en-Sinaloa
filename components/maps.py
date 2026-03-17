from collections import namedtuple

import matplotlib.pyplot as plt
import pandas as pd

from processing.loader import get_municipios_gdf, get_operativos_df

ResultadoValido = namedtuple("ResultadoValido", ["Index", "CVEGEO"])


def grafica_4_ciudades(df, gdf_municipios):
    catalogo_estados = pd.Series(
        data=[
            "01",
            "02",
            "03",
            "04",
            "05",
            "06",
            "07",
            "08",
            "09",
            "10",
            "11",
            "12",
            "13",
            "14",
            "15",
            "16",
            "17",
            "18",
            "19",
            "20",
            "21",
            "22",
            "23",
            "24",
            "25",
            "26",
            "27",
            "28",
            "29",
            "30",
            "31",
            "32",
        ],
        index=[
            "Aguascalientes",
            "Baja California",
            "Baja California Sur",
            "Campeche",
            "Coahuila de Zaragoza",
            "Colima",
            "Chiapas",
            "Chihuahua",
            "Ciudad de México",
            "Durango",
            "Guanajuato",
            "Guerrero",
            "Hidalgo",
            "Jalisco",
            "México",
            "Michoacán de Ocampo",
            "Morelos",
            "Nayarit",
            "Nuevo León",
            "Oaxaca",
            "Puebla",
            "Querétaro",
            "Quintana Roo",
            "San Luis Potosí",
            "Sinaloa",
            "Sonora",
            "Tabasco",
            "Tamaulipas",
            "Tlaxcala",
            "Veracruz de Ignacio de la Llave",
            "Yucatán",
            "Zacatecas",
        ],
    ).to_dict()

    gdf_mun = gdf_municipios[["CVE_ENT", "NOMGEO", "CVEGEO", "geometry"]].copy()
    gdf_mun["Clave_Busqueda"] = list(zip(gdf_mun["CVE_ENT"], gdf_mun["NOMGEO"]))
    catalogo_mun_dict = gdf_mun.set_index("Clave_Busqueda")["CVEGEO"].to_dict()

    datos_validos = []

    for row in df.itertuples():
        estados = [estado.strip() for estado in str(row.Lugar_Estado).split(",") if estado.strip()]
        ciudades = [ciudad.strip() for ciudad in str(row.Lugar_Ciudad).split(",") if ciudad.strip()]

        if not ciudades:
            continue

        for ciudad_reportada in ciudades:
            cve_encontrada = None

            for estado_reportado in estados:
                cve_ent = catalogo_estados.get(estado_reportado)
                if cve_ent is None:
                    continue

                clave_busqueda = (cve_ent, ciudad_reportada)
                cve_geo = catalogo_mun_dict.get(clave_busqueda)
                if cve_geo is not None:
                    cve_encontrada = cve_geo
                    break

            if cve_encontrada is not None:
                datos_validos.append(ResultadoValido(Index=row.Index, CVEGEO=cve_encontrada))

    df_validos = pd.DataFrame(datos_validos)
    conteo_mun = df_validos.groupby("CVEGEO").size().reset_index(name="Total_Operativos")

    gdf_mun_4326 = gdf_mun.to_crs(epsg=4326)
    puntos = gdf_mun_4326.geometry.representative_point()
    gdf_mun_4326["Latitud"] = puntos.y
    gdf_mun_4326["Longitud"] = puntos.x

    gdf_mapa = gdf_mun_4326.merge(conteo_mun, on="CVEGEO", how="left")
    gdf_mapa["Total_Operativos"] = gdf_mapa["Total_Operativos"].fillna(0)

    return gdf_mapa


def plot_puntos_municipales(gdf_mapa, gdf_base):
    fig, ax = plt.subplots(figsize=(10, 10))

    gdf_base.to_crs(epsg=4326).plot(
        ax=ax,
        edgecolor="lightgray",
        linewidth=0.2,
        facecolor="none",
    )

    pts = gdf_mapa[gdf_mapa["Total_Operativos"] > 0]
    ax.scatter(
        pts["Longitud"],
        pts["Latitud"],
        s=pts["Total_Operativos"] * 2,
        color="red",
        alpha=0.6,
    )

    ax.set_title("Municipios con Operativos (INEGI)", fontsize=14)
    ax.axis("off")
    plt.show()


if __name__ == "__main__":
    df_detenciones = get_operativos_df()
    gdf_municipios = get_municipios_gdf()
    gdf_resultado = grafica_4_ciudades(df_detenciones, gdf_municipios)
    plot_puntos_municipales(gdf_resultado, gdf_municipios)

    cols = ["CVEGEO", "CVE_ENT", "NOMGEO", "Total_Operativos", "Latitud", "Longitud"]
    print(
        gdf_resultado.loc[gdf_resultado["Total_Operativos"] > 0, cols]
        .sort_values("Total_Operativos", ascending=False)
        .head(20)
    )
    print("Total de municipios con operativos:")
    print((gdf_resultado["Total_Operativos"] > 0).sum())

    print("\nTotal de operativos contabilizados:")
    print(gdf_resultado["Total_Operativos"].sum())
