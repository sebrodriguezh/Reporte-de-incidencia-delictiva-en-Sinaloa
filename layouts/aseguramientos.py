from dash import dcc, html

from components.graphs import create_bar_graph
from components.tables import create_data_table
from processing.loader import get_aseguramientos_df, get_operativos_df
from processing.mapping import MAPEO_CATEGORIA_ASEGURAMIENTO_CANTIDAD
from processing.stats import (
    agg_aseguramientos_categoria_mensual,
    agg_aseguramientos_por_categoria,
    agg_cantidades_por_articulo_y_unidad,
    calcular_porcentaje_mensual,
    filter_aseguramientos_por_estado,
    preparar_tabla_clasificacion_delitos,
)


def layout_aseguramientos():
    df_aseguramientos = get_aseguramientos_df()
    df_detenciones = get_operativos_df()

    df_agg_categorias_cantidad = agg_aseguramientos_por_categoria(
        df_aseguramientos,
        MAPEO_CATEGORIA_ASEGURAMIENTO_CANTIDAD,
    )
    df_tabla_clasificacion_cantidad = preparar_tabla_clasificacion_delitos(
        MAPEO_CATEGORIA_ASEGURAMIENTO_CANTIDAD
    )
    tabla_clasificacion_cantidad = create_data_table(
        df_tabla_clasificacion_cantidad,
        columns=[
            {"name": "Categoría", "id": "Categoría"},
            {"name": "Resultados incluidos", "id": "Resultados incluidos"},
        ],
        page_size=12,
    )

    fig_aseguramientos = create_bar_graph(
        df_agg_categorias_cantidad,
        x_col="Total_Aseguramientos",
        y_col="Categoria",
        orientation="h",
    )

    total_aseguramientos = df_agg_categorias_cantidad["Total_Aseguramientos"].sum()
    df_tabla_aseguramientos = df_agg_categorias_cantidad.copy()
    df_tabla_aseguramientos["Porcentaje"] = (
        df_tabla_aseguramientos["Total_Aseguramientos"] / total_aseguramientos * 100
    ).round(1)
    tabla_aseguramientos = create_data_table(
        df_tabla_aseguramientos.sort_values("Total_Aseguramientos", ascending=False),
        columns=[
            {"name": "Categoría de aseguramiento", "id": "Categoria"},
            {"name": "Número de aseguramientos", "id": "Total_Aseguramientos"},
            {"name": "Porcentaje del total", "id": "Porcentaje"},
        ],
        page_size=12,
    )

    df_aseguramientos_sinaloa = filter_aseguramientos_por_estado(
        df_aseguramientos,
        df_detenciones,
        "Sinaloa",
    )
    df_agg_aseguramientos_sinaloa = agg_aseguramientos_por_categoria(
        df_aseguramientos_sinaloa,
        MAPEO_CATEGORIA_ASEGURAMIENTO_CANTIDAD,
    )
    fig_aseguramientos_sinaloa = create_bar_graph(
        df_agg_aseguramientos_sinaloa,
        x_col="Total_Aseguramientos",
        y_col="Categoria",
        orientation="h",
    )

    total_aseguramientos_sinaloa = df_agg_aseguramientos_sinaloa["Total_Aseguramientos"].sum()
    df_tabla_aseguramientos_sinaloa = df_agg_aseguramientos_sinaloa.copy()
    df_tabla_aseguramientos_sinaloa["Porcentaje"] = (
        df_tabla_aseguramientos_sinaloa["Total_Aseguramientos"] / total_aseguramientos_sinaloa * 100
    ).round(1)
    tabla_aseguramientos_sinaloa = create_data_table(
        df_tabla_aseguramientos_sinaloa.sort_values("Total_Aseguramientos", ascending=False),
        columns=[
            {"name": "Categoría de aseguramiento", "id": "Categoria"},
            {"name": "Número de aseguramientos", "id": "Total_Aseguramientos"},
            {"name": "Porcentaje del total", "id": "Porcentaje"},
        ],
        page_size=12,
    )

    df_mensual_nacional = agg_aseguramientos_categoria_mensual(
        df_aseguramientos,
        df_detenciones,
        MAPEO_CATEGORIA_ASEGURAMIENTO_CANTIDAD,
    )
    df_mensual_pct = calcular_porcentaje_mensual(df_mensual_nacional)
    fig_mensual_pct = create_bar_graph(
        df_mensual_pct,
        x_col="Fecha_Completa",
        y_col="Porcentaje",
        color="Categoria",
        orientation="v",
        barmode="stack",
        height=1000,
    )
    fig_mensual_pct.update_layout(yaxis=dict(range=[0, 100]))

    df_cantidades_nacional = agg_cantidades_por_articulo_y_unidad(
        df_aseguramientos,
        MAPEO_CATEGORIA_ASEGURAMIENTO_CANTIDAD,
    )
    df_cantidades_nacional_ordenado = df_cantidades_nacional.sort_values(
        by=["Categoria", "Cantidad_Total"],
        ascending=[True, False],
    )
    tabla_cantidades = create_data_table(
        df_cantidades_nacional_ordenado,
        columns=[
            {"name": "Categoría", "id": "Categoria"},
            {"name": "Artículo", "id": "Tipo_Articulo"},
            {"name": "Unidad", "id": "Unidad_Medida"},
            {"name": "Cantidad total", "id": "Cantidad_Total"},
        ],
        page_size=15,
    )

    return html.Div(
        [
            html.H1("IV. Aseguramientos", className="section-title"),
            html.P(
                """
        En este apartado se revisan los aseguramientos que resultaron de los operativos clave anunciados
        en las mañaneras. Para este caso, se incluyeron todos los registros tal como se anunciaron, sin
        importar si se les asignó una cantidad específica. Esta decisión permitió preservar la mayor cantidad
        de información, aunque genera dos tipos distintos de registros. Por ello, de aquí en adelante, se separan
        explícitamente los aseguramientos con cantidad de aquellos que no la tienen, necesario para asegurar
        que las interpretaciones se apeguen a los datos reportados.
        """,
                className="section-paragraph",
            ),
            tabla_clasificacion_cantidad,
            dcc.Graph(figure=fig_aseguramientos, responsive=True),
            tabla_aseguramientos,
            dcc.Graph(figure=fig_aseguramientos_sinaloa, responsive=True),
            tabla_aseguramientos_sinaloa,
            dcc.Graph(figure=fig_mensual_pct, responsive=True),
            tabla_cantidades,
        ],
        className="section-container content-container",
    )
