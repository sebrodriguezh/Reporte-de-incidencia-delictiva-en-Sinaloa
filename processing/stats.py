from collections import namedtuple
from datetime import datetime

import pandas as pd
from dash import html

from processing.mapping import MAPEO_GRUPOS_DELITOS, MAPEO_ORGANIZACION_PRINCIPAL

def get_today():
    return datetime.today().strftime("%d/%m/%Y")

def get_rango_fechas(df):
    """Regresa la primera y última fecha en el CSV."""
    primer_det = df["Fecha"].min()
    ultima_det = df["Fecha"].max()
    primer_det = primer_det.strftime("%d/%m/%Y")
    ultima_det = ultima_det.strftime("%d/%m/%Y")
    return primer_det, ultima_det

def count_records(df):
    """Regresa el número de resultados en el CSV."""
    return len(df)

def build_overview_text(fecha_actual,num_detenciones,primer_det,ultima_det,personas_det,num_aseguramientos):
    """Devuelve un párrafo donde las variables van en estilo inline-code."""
    return html.P([
        "Al ",
        html.Code(fecha_actual, className="inline-code"),
        ", el Secretario Omar García Harfuch ha destacado ",
        html.Code(f"{num_detenciones}", className="inline-code"),
        " operativos clave entre el ",
        html.Code(primer_det, className="inline-code"),
        " y el  ",
        html.Code(ultima_det, className="inline-code"),
        ". En conjunto, estos operativos han derivado en la detención de aproximadamente ",
        html.Code(f"{personas_det}", className="inline-code"),
        " personas y en ",
        html.Code(f"{num_aseguramientos}", className="inline-code"),
        " aseguramientos."
    ], className="section-paragraph")

def get_non_null_count(df, cols):
    if isinstance(cols, str):
        cols = [cols]
    return len(df.dropna(subset=cols))

def get_non_null_count_filtered(df, cols, filter_col, filter_value):
    df_filt = df[
        df[filter_col]
        .astype(str)
        .str.contains(filter_value, case=False, na=False)
    ]
    return get_non_null_count(df_filt, cols)

def filter_by_estado(df, estado):
    return df[
        df['Lugar_Estado']
        .astype(str)
        .str.contains(estado, case=False, na=False)
    ]
def agg_operativos_por_conferencia(df):
    conteo = (
        df.groupby('Conferencia_Matutina').size().reset_index(name='Total_Operativos')
    )

    return conteo

def agg_operativos_por_entidad(df):
    estados_expandidos = (
        df['Lugar_Estado'].astype(str).str.split(',').explode().str.strip()
    )
    conteo_entidades = estados_expandidos.value_counts()
    conteo_entidades = conteo_entidades.reset_index()
    conteo_entidades.columns = ['Entidad', 'Total_Operativos']

    conteo_entidades = conteo_entidades.sort_values(
        by='Total_Operativos',
        ascending=True
    )

    return conteo_entidades

def agg_operativos_mensuales_por_entidad(df):

    df_temp = df.copy()

    df_temp['Fecha'] = pd.to_datetime(df_temp['Fecha'])
    df_temp['Mes'] = df_temp['Fecha'].dt.month
    df_temp['Año'] = df_temp['Fecha'].dt.year

    estados_expandidos = (
        df_temp['Lugar_Estado']
        .astype(str)
        .str.split(',')
        .explode()
        .str.strip()
    )

    df_long = pd.DataFrame({
        'Entidad': estados_expandidos,
        'Año': df_temp.loc[estados_expandidos.index, 'Año'],
        'Mes': df_temp.loc[estados_expandidos.index, 'Mes'],
    })

    conteo = (
        df_long
        .groupby(['Entidad', 'Año', 'Mes'])
        .size()
        .reset_index(name='Total_Operativos')
    )

    fechas = pd.date_range(
        start=df_temp['Fecha'].min().to_period('M').to_timestamp(),
        end=df_temp['Fecha'].max().to_period('M').to_timestamp(),
        freq='MS'
    )

    entidades = conteo['Entidad'].unique()

    universo = pd.MultiIndex.from_product(
        [entidades, fechas],
        names=['Entidad', 'Fecha_Completa']
    ).to_frame(index=False)

    universo['Año'] = universo['Fecha_Completa'].dt.year
    universo['Mes'] = universo['Fecha_Completa'].dt.month
    
    df_final = universo.merge(
        conteo,
        on=['Entidad', 'Año', 'Mes'],
        how='left'
    )

    return df_final

def get_catalogos_geograficos(gdf_municipios):
    
    catalogo_estados = pd.Series(
        data=[
            '01','02','03','04','05','06','07','08','09','10','11','12','13','14',
            '15','16','17','18','19','20','21','22','23','24','25','26','27','28',
            '29','30','31','32'
        ],
        index=[
            'Aguascalientes', 'Baja California', 'Baja California Sur', 'Campeche', 'Coahuila de Zaragoza',
            'Colima', 'Chiapas', 'Chihuahua', 'Ciudad de México', 'Durango', 'Guanajuato', 'Guerrero', 
            'Hidalgo', 'Jalisco', 'México', 'Michoacán de Ocampo', 'Morelos', 'Nayarit', 'Nuevo León',
            'Oaxaca', 'Puebla', 'Querétaro', 'Quintana Roo', 'San Luis Potosí', 'Sinaloa', 'Sonora',
            'Tabasco', 'Tamaulipas', 'Tlaxcala', 'Veracruz de Ignacio de la Llave', 'Yucatán', 'Zacatecas'
        ]
    ).to_dict()

    gdf_mun = gdf_municipios[
        ['CVE_ENT', 'NOMGEO', 'CVEGEO']
    ].copy()

    gdf_mun['Clave_Busqueda'] = list(zip(gdf_mun['CVE_ENT'], gdf_mun['NOMGEO']))

    catalogo_mapa = gdf_mun.set_index('Clave_Busqueda')['CVEGEO'].to_dict()

    catalogo_barras = gdf_mun.set_index('Clave_Busqueda')['NOMGEO'].to_dict()

    return catalogo_estados, catalogo_mapa, catalogo_barras
    
def agg_operativos_por_municipio(df, gdf_municipios):

    ResultadoEtiquetado = namedtuple('ResultadoEtiquetado', ['Etiqueta'])

    catalogo_estados, _, catalogo_mun_dict = get_catalogos_geograficos(gdf_municipios)

    df_temp = df[['Lugar_Ciudad', 'Lugar_Estado']].copy()
    df_temp = df_temp.dropna(subset=['Lugar_Ciudad', 'Lugar_Estado'])

    datos_etiquetados = []

    for row in df_temp.itertuples():
        estados = [e.strip() for e in str(row.Lugar_Estado).split(',') if e.strip()]
        ciudades = [c.strip() for c in str(row.Lugar_Ciudad).split(',') if c.strip()]

        for ciudad in ciudades:
            for estado in estados:
                cve_ent = catalogo_estados.get(estado)
                clave = (cve_ent, ciudad)

                if clave in catalogo_mun_dict:
                    etiqueta = f"{catalogo_mun_dict[clave]} ({estado})"
                    datos_etiquetados.append(ResultadoEtiquetado(Etiqueta=etiqueta))
                    break

    df_etiquetas = pd.DataFrame(datos_etiquetados)

    conteo = (
        df_etiquetas
        .value_counts(subset=['Etiqueta'])
        .reset_index(name='Total_Operativos')
        .rename(columns={'Etiqueta': 'Municipio'})
        .sort_values('Total_Operativos', ascending=False)
    )

    return conteo

def agg_resultados_por_categoria(df):

    df_temp = df.copy()
    df_temp = df_temp.dropna(subset=['Delito'])

    resultados_expandidos = (
        df_temp['Delito'].astype(str).str.split(',').explode().str.strip()
    )

    conteo_resultados = resultados_expandidos.value_counts()
    
    df_conteo = conteo_resultados.reset_index()
    df_conteo.columns = ['Resultado', 'Total_Eventos']

    df_conteo['Grupo'] = df_conteo['Resultado'].map(MAPEO_GRUPOS_DELITOS).fillna('otros') 

    df_agrupado = (
        df_conteo
        .groupby('Grupo')['Total_Eventos'].sum()
        .reset_index()
    )
    df_agrupado.columns = ['Grupo_Delictivo', 'Total_Operativos']

    df_agrupado = df_agrupado.sort_values(
        by='Total_Operativos',
        ascending=True
        )
    
    return df_agrupado

def preparar_tabla_clasificacion_delitos(mapeo):
    filas = {}

    for valor_original, grupo in mapeo.items():
        filas.setdefault(grupo, []).append(valor_original)

    df = (
        pd.DataFrame([
            {
                "Categoría": grupo,
                "Resultados incluidos": ", ".join(sorted(valores))
            }
            for grupo, valores in filas.items()
        ])
        .sort_values("Categoría")
        .reset_index(drop=True)
    )

    return df

def agg_operativos_por_institucion(df):
    df_temp = df.copy()
    df_temp = df_temp.dropna(subset=['Fuente'])

    resultados_expandidos = (
        df_temp['Fuente'].astype(str).str.split(',').explode().str.strip()
    )

    conteo_resultados = resultados_expandidos.value_counts()
    df_conteo = conteo_resultados.reset_index()
    df_conteo.columns = ['Fuente', 'Total_Operativos']
    df_conteo = df_conteo.sort_values(
        by='Total_Operativos',
        ascending=True
    )

    return df_conteo

def get_valor_asegurado_stats(df, col='Valor_Asegurado_MXN'):
    df_valores = df.dropna(subset=[col])

    total_con_valor = len(df_valores)

    stats = {
        'count': total_con_valor,
        'mean': df_valores[col].mean(),
        'min': df_valores[col].min(),
        'max': df_valores[col].max()
    }

    return stats

def get_organizaciones_principales(valor):
    if pd.isna(valor):
        return []

    partes = [p.strip().lower() for p in valor.split(',')]
    orgs = set()

    for p in partes:
        if p in MAPEO_ORGANIZACION_PRINCIPAL:
            orgs.add(MAPEO_ORGANIZACION_PRINCIPAL[p])
        else:
            orgs.add(p)

    return list(orgs)

def agg_personas_por_organizacion_principal(df_personas, col_org='Cartel_Organization'):
    series_org = (
        df_personas[col_org]
        .apply(get_organizaciones_principales)
        .explode()
        .dropna()
    )

    df_conteo = (
        series_org
        .value_counts()
        .reset_index()
    )

    df_conteo.columns = [
        'Organizacion_Principal',
        'Total_Personas'
    ]

    df_conteo = df_conteo.sort_values(
        'Total_Personas',
        ascending=True
    )

    return df_conteo

def extract_subgrupos(valor, org_principal):
    if pd.isna(valor):
        return []

    partes = [p.strip().lower() for p in valor.split(',')]

    subgrupos_validos = []

    for p in partes:
        if p == org_principal:
            continue

        if MAPEO_ORGANIZACION_PRINCIPAL.get(p) == org_principal:
            subgrupos_validos.append(p)

    return subgrupos_validos


def agg_personas_por_subgrupo(df_personas, org_principal, col_org='Cartel_Organization'):
    df_org = df_personas[
        df_personas[col_org]
        .str.contains(org_principal, case=False, na=False)
    ].copy()

    df_org['Subgrupo'] = df_org[col_org].apply(
        lambda x: extract_subgrupos(x, org_principal)
    )

    df_subgrupos = (
        df_org
        .explode('Subgrupo')
        .dropna(subset=['Subgrupo'])
    )

    df_conteo = (
        df_subgrupos['Subgrupo']
        .value_counts()
        .reset_index()
    )

    df_conteo.columns = ['Subgrupo', 'Total_Personas']

    df_conteo = df_conteo.sort_values(
        'Total_Personas',
        ascending=True
    )

    return df_conteo, len(df_subgrupos)

def agg_aseguramientos_por_categoria(df_aseguramientos, mapeo_categoria, col_articulo='Tipo_Articulo', col_cantidad='Cantidad', solo_con_cantidad=False):
    df_temp = df_aseguramientos.copy()

    if solo_con_cantidad:
        df_temp = df_temp[df_temp[col_cantidad].notna()]

    df_temp['Categoria'] = (
        df_temp[col_articulo]
        .map(mapeo_categoria)
        .fillna('otros')
    )

    df_conteo = (
        df_temp
        .groupby('Categoria')
        .size()
        .reset_index(name='Total_Aseguramientos')
        .sort_values('Total_Aseguramientos', ascending=True)
    )

    return df_conteo

def filter_aseguramientos_por_estado(df_aseguramientos, df_operativos, estado):
    cols_geo = ['OperativoID', 'Lugar_Estado']
    df_geo = df_operativos[cols_geo].dropna(subset=['Lugar_Estado'])
    df_merge = df_aseguramientos.merge(df_geo, on='OperativoID', how='left')
    df_estado = df_merge[df_merge['Lugar_Estado'].astype(str).str.contains(estado, case=False, na=False)]

    return df_estado

def agg_cantidades_por_articulo_y_unidad(df_aseguramientos, mapeo_categoria, col_articulo='Tipo_Articulo', col_cantidad='Cantidad', col_unidad='Unidad_Medida'):
    df_temp = df_aseguramientos.copy()
    df_temp = df_temp[df_temp[col_cantidad].notna()].copy()
    df_temp[col_cantidad] = pd.to_numeric(df_temp[col_cantidad], errors='coerce')
    df_temp = df_temp[df_temp[col_cantidad].notna()]
    df_temp['Categoria'] = (
        df_temp[col_articulo]
        .map(mapeo_categoria)
        .fillna('otros')
    )
    df_agg = (
        df_temp
        .groupby(['Categoria', col_articulo, col_unidad])[col_cantidad]
        .sum()
        .reset_index(name='Cantidad_Total')
        .sort_values('Cantidad_Total', ascending=False)
    )

    return df_agg

def agg_aseguramientos_categoria_mensual(df_aseguramientos, df_operativos, mapeo_categoria, solo_con_cantidad=False):

    df_temp = df_aseguramientos.merge(df_operativos[['OperativoID', 'Fecha']],on='OperativoID',how='left')

    if solo_con_cantidad:
        df_temp = df_temp[df_temp['Cantidad'].notna()]

    df_temp['Fecha'] = pd.to_datetime(df_temp['Fecha'])
    df_temp['Año'] = df_temp['Fecha'].dt.year
    df_temp['Mes'] = df_temp['Fecha'].dt.month

    df_temp['Categoria'] = (
        df_temp['Tipo_Articulo']
        .map(mapeo_categoria)
        .fillna('otros')
    )

    conteo = (
        df_temp
        .groupby(['Categoria', 'Año', 'Mes'])
        .size()
        .reset_index(name='Total_Menciones')
    )

    fechas = pd.date_range(
        start=df_temp['Fecha'].min().to_period('M').to_timestamp(),
        end=df_temp['Fecha'].max().to_period('M').to_timestamp(),
        freq='MS'
    )

    categorias = conteo['Categoria'].unique()

    universo = pd.MultiIndex.from_product(
        [categorias, fechas],
        names=['Categoria', 'Fecha_Completa']
    ).to_frame(index=False)

    universo['Año'] = universo['Fecha_Completa'].dt.year
    universo['Mes'] = universo['Fecha_Completa'].dt.month

    df_final = universo.merge(
        conteo,
        on=['Categoria', 'Año', 'Mes'],
        how='left'
    ).fillna({'Total_Menciones': 0})

    return df_final

def calcular_porcentaje_mensual(df, col_fecha='Fecha_Completa', col_categoria='Categoria', col_valor='Total_Menciones'):
    df_temp = df.copy()

    # Total mensual
    df_temp['Total_Mes'] = (
        df_temp
        .groupby(col_fecha)[col_valor]
        .transform('sum')
    )

    # Porcentaje
    df_temp['Porcentaje'] = (
        df_temp[col_valor] / df_temp['Total_Mes'] * 100
    ).round(1)

    return df_temp
