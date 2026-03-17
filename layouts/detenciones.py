import pandas as pd
from dash import dcc, html

from components.graphs import create_bar_graph, create_line_graph
from components.tables import create_data_table, prepare_table_df, get_top_summary
from processing.loader import get_municipios_gdf, get_operativos_df
from processing.mapping import MAPEO_CONFERENCIA_FECHA, MAPEO_GRUPOS_DELITOS
from processing.stats import (
    agg_operativos_mensuales_por_entidad,
    agg_operativos_por_conferencia,
    agg_operativos_por_entidad,
    agg_operativos_por_institucion,
    agg_operativos_por_municipio,
    agg_resultados_por_categoria,
    filter_by_estado,
    get_non_null_count,
    get_non_null_count_filtered,
    get_valor_asegurado_stats,
    preparar_tabla_clasificacion_delitos,
)

def layout_detenciones():
    df_detenciones = get_operativos_df()
    gdf_municipios = get_municipios_gdf()

    df_agg_operativos_conferencia = agg_operativos_por_conferencia(df_detenciones)
    fig1 = create_bar_graph(
        df_agg_operativos_conferencia,
        x_col='Conferencia_Matutina',
        y_col='Total_Operativos',
        orientation='v',
        labels = {
            'Conferencia_Matutina': 'Fecha de la conferencia matutina',
            'Total_Operativos': 'Operativos anunciados'
        }
    )
    tick_vals = list(MAPEO_CONFERENCIA_FECHA.keys())
    tick_text = [MAPEO_CONFERENCIA_FECHA[v] for v in tick_vals]
    fig1.update_layout(
        xaxis=dict(
            tickmode='array',
            tickvals=tick_vals,
            ticktext=tick_text,
        )
    )
    df_tabla_1 = df_agg_operativos_conferencia.copy()
    df_tabla_1['Fecha_Conferencia'] = (
        df_tabla_1['Conferencia_Matutina']
        .map(MAPEO_CONFERENCIA_FECHA)
    )
    tabla_1 = create_data_table(
        df_tabla_1,
        columns=[
            {"name": "Fecha de la conferencia matutina", "id": "Fecha_Conferencia"},
            {"name": "Número de operativos", "id": "Total_Operativos"},
        ],
        page_size=10
    )

    df_agg_operativos_entidad = agg_operativos_por_entidad(df_detenciones)
    total_entidades_mencionadas = df_agg_operativos_entidad['Entidad'].nunique()

    top_entidad = get_top_summary(
        df_agg_operativos_entidad,
        label_col='Entidad',
        value_col='Total_Operativos',
        total_base=len(df_detenciones)
    )

    subtitulo_fig2 = html.P([
        "De las ",
        html.Code("32", className="inline-code"),
        " entidades federativas, se han anunciado operativos clave en ",
        html.Code(f"{total_entidades_mencionadas}", className="inline-code"),
        " . ",
        html.Code(top_entidad['label'], className="inline-code"),
        " concentra el mayor número de anuncios, con ",
        html.Code(f"{top_entidad['value']}", className="inline-code"),
        " operativos reportados."], className="graph-subtitle")

    fig2 = create_bar_graph(
        df_agg_operativos_entidad,
        x_col='Total_Operativos',
        y_col='Entidad',
        orientation='h',
        labels = {
            "Total_Operativos": "Operativos anunciados",
            "Entidad": ""
        }
    )

    fig2.update_layout(
        yaxis=dict(
            tickmode='array',
            tickvals=df_agg_operativos_entidad['Entidad'],
            ticktext=df_agg_operativos_entidad['Entidad']
            ),
        height=900
    )

    df_table_entidades = prepare_table_df(
        df_agg_operativos_entidad, 'Total_Operativos'
    )

    tabla_entidades = create_data_table(
        df_table_entidades,
        columns=[
            {"name": "Entidad federativa", "id": "Entidad"},
            {"name": "Número de operativos anunciados", "id": "Total_Operativos"},
        ],
        page_size=10
    )

    df_agg_operativos_mensuales = agg_operativos_mensuales_por_entidad(df_detenciones)
    fig3 = create_line_graph(
        df_agg_operativos_mensuales,
        x_col='Fecha_Completa',
        y_col='Total_Operativos',
        color='Entidad',
        line_shape='linear',
        height=1000, 
        labels = {
            'Fecha_Completa': 'Mes del operativo',
            'Total_Operativos': 'Número de operativos'
        }
    )

    fig3.update_traces(
        mode='lines+markers',
        marker=dict(size=6)
    )
    fig3.update_layout(
        xaxis=dict(
            tickformat='%b %Y',
        )
    )

    for trace in fig3.data:
        if trace.name != 'Sinaloa':
            trace.visible = 'legendonly'

    df_agg_operativos_municipio = agg_operativos_por_municipio(df_detenciones, gdf_municipios) 

    datos_top_10 = (
        df_agg_operativos_municipio
        .nlargest(10, 'Total_Operativos')
        .sort_values('Total_Operativos', ascending=True)
    )

    total_operativos = len(df_detenciones)

    operativos_con_ciudad = get_non_null_count(
        df_detenciones,
        ['Lugar_Ciudad', 'Lugar_Estado']
    )

    top_municipio = get_top_summary(
        df_agg_operativos_municipio,
        label_col='Municipio',
        value_col='Total_Operativos',
        total_base=operativos_con_ciudad
    )

    subtitulo_municipios = html.P(
    [
        "De los ",
        html.Code(total_operativos, className="inline-code"),
        " resultados clave registrados, ",
        html.Code(operativos_con_ciudad, className="inline-code"),
        " incluyeron información a nivel municipal. Dentro de este subconjunto, ",
        html.Code(top_municipio['label'], className="inline-code"),
        " concentra ",
        html.Code(top_municipio['value'], className="inline-code"),
        " operativos anunciados."
        ],
        className="graph-subtitle"
    )

    df_tabla_municipios = prepare_table_df(df_agg_operativos_municipio, 'Total_Operativos')
    tabla_municipios = create_data_table(
        df_tabla_municipios,
        columns=[
            {"name": "Municipio", "id":"Municipio"},
            {"name": "Número de operativos", "id": "Total_Operativos"}
        ], 
        page_size=10
    )

    fig4 = create_bar_graph(
        datos_top_10,
        x_col='Total_Operativos',
        y_col='Municipio',
        orientation='h'
    )

    datos_graph_5 = agg_resultados_por_categoria(df_detenciones)
    df_tabla_resultados = prepare_table_df(datos_graph_5, 'Total_Operativos')
    tabla_resultados = create_data_table(
        df_tabla_resultados,
        columns=[
            {"name": "Grupo delictivo", "id": "Grupo_Delictivo"},
            {"name": "Número de operativos", "id": "Total_Operativos"},
        ],
        page_size=10
    )

    df_tabla_clasificacion = preparar_tabla_clasificacion_delitos(
        MAPEO_GRUPOS_DELITOS
    )
    tabla_clasificacion = create_data_table(
        df_tabla_clasificacion,
        columns=[
            {"name": "Categoría", "id": "Categoría"},
            {"name": "Resultados incluidos", "id": "Resultados incluidos"},
        ],
        page_size=10
    )

    resultados_con_info = get_non_null_count(
        df_detenciones,
        'Delito'
    )

    top_resultado = get_top_summary(
        datos_graph_5,
        label_col='Grupo_Delictivo',
        value_col='Total_Operativos',
        total_base=resultados_con_info
    )

    fig5 = create_bar_graph(
        datos_graph_5,
        x_col='Total_Operativos',
        y_col='Grupo_Delictivo',
        orientation='h'
    )
    subtitulo_resultados = html.P(
        [
            "De los ",
            html.Code(total_operativos, className="inline-code"),
            " resultados clave registrados, ",
            html.Code(resultados_con_info, className="inline-code"),
            " incluyeron información sobre lo que derivó del operativo. ",
            "Dentro de este subconjunto, el mayor número de operativos resultó en ",
            html.Code(top_resultado['label'], className="inline-code"),
            ", con ",
            html.Code(top_resultado['value'], className="inline-code"),
            " registros."
        ],
        className="graph-subtitle"
    )

    df_graph_6_sinaloa = filter_by_estado(df_detenciones, 'Sinaloa')

    df_agg_resultados_sinaloa = agg_resultados_por_categoria(df_graph_6_sinaloa)
    df_tabla_sinaloa_delitos = prepare_table_df(
        df_agg_resultados_sinaloa,
        'Total_Operativos'
    )
    tabla_sinaloa_delitos = create_data_table(
        df_tabla_sinaloa_delitos,
        columns=[
            {"name": "Grupo Delictivo", "id":"Grupo_Delictivo"},
            {"name": "Número de operativos", "id": "Total_Operativos"}
        ],
        page_size=10
    )
    fig6 = create_bar_graph(
        df_agg_resultados_sinaloa,
        x_col='Total_Operativos',
        y_col = 'Grupo_Delictivo',
        orientation='h'
    )

    df_agg_operativos_institucion = agg_operativos_por_institucion(df_detenciones)
    df_tabla_instituciones = prepare_table_df(
        df_agg_operativos_institucion,
        'Total_Operativos'
    )
    tabla_instituciones = create_data_table(
        df_tabla_instituciones,
        columns=[
            {"name": "Dependencia", "id":"Fuente"},
            {"name": "Número de operativos", "id": "Total_Operativos"},
        ],
        page_size=10
    )

    resultados_con_fuente = get_non_null_count(
        df_detenciones,
        'Fuente'
    )

    top_institucion = get_top_summary(
        df_agg_operativos_institucion,
        label_col='Fuente',
        value_col='Total_Operativos',
        total_base=resultados_con_fuente
    )

    subtitulo_instituciones = html.P(
        [
            "De los ",
            html.Code(total_operativos, className="inline-code"),
            " resultados clave registrados, ",
            html.Code(resultados_con_fuente, className="inline-code"),
            " incluyeron información sobre las instituciones participantes. Dentro de este subconjunto, ",
            html.Code(top_institucion['label'].upper(), className="inline-code"),
            " concentra ",
            html.Code(top_institucion['value'], className="inline-code"),
            " menciones (",
            html.Code(f"{top_institucion['percentage']}%", className="inline-code"),
            " del total)."
        ],
        className="graph-subtitle"
    )

    fig7 = create_bar_graph(
        df_agg_operativos_institucion, 
        x_col='Total_Operativos',
        y_col='Fuente',
        orientation='h'
    )

    df_graph_8_sinaloa = filter_by_estado(df_detenciones, 'Sinaloa')
    df_agg_operativos_institucion_sinaloa = agg_operativos_por_institucion(df_graph_8_sinaloa)
    df_tabla_sinaloa_autoridades = prepare_table_df(
        df_agg_operativos_institucion_sinaloa,
        'Total_Operativos'
    )
    tabla_sinaloa_autoridades = create_data_table(
        df_tabla_sinaloa_autoridades,
        columns=[
            {"name": "Dependencia", "id": "Fuente"},
            {"name": "Número de operativos", "id": "Total_Operativos"}
        ],
        page_size=10
    )
    df_con_fuente = df_detenciones.dropna(subset=['Fuente'])
    total_con_fuente = len(df_con_fuente)

    total_sinaloa = get_non_null_count_filtered(
        df_detenciones,
        'Fuente',
        'Lugar_Estado',
        'Sinaloa'
    )

    top_institucion_sinaloa = get_top_summary(
        df_agg_operativos_institucion_sinaloa,
        label_col='Fuente',
        value_col='Total_Operativos',
        total_base=total_sinaloa
    )

    subtitulo_sinaloa_autoridades = html.P(
        [
            "Del total de ",
            html.Code(total_con_fuente, className="inline-code"),
            " operativos que incluyeron información sobre las dependencias participantes, ",
            html.Code(total_sinaloa, className="inline-code"),
            " corresponden a Sinaloa. Dentro de este subconjunto, ",
            html.Code(top_institucion_sinaloa['label'].upper(), className="inline-code"),
            " es la dependencia con mayor participación, con ",
            html.Code(top_institucion_sinaloa['value'], className="inline-code"),
            " menciones (",
            html.Code(f"{top_institucion_sinaloa['percentage']}%", className="inline-code"),
            " del total en la entidad)."
        ],
        className="graph-subtitle"
    )

    fig8 = create_bar_graph(
        df_agg_operativos_institucion_sinaloa,
        x_col='Total_Operativos',
        y_col='Fuente',
        orientation='h'
    )

    operativos_con_valor = get_non_null_count(
        df_detenciones,
        'Valor_Asegurado_MXN'
    )

    porcentaje_con_valor = round(
        (operativos_con_valor / total_operativos) * 100,
        1
    )

    stats_valor = get_valor_asegurado_stats(df_detenciones)

    subtitulo_valor_asegurado = html.P(
        [
            "Del total de ",
            html.Code(total_operativos, className="inline-code"),
            " operativos anunciados, ",
            html.Code(stats_valor['count'], className="inline-code"),
            " (",
            html.Code(f"{porcentaje_con_valor}%", className="inline-code"),
            ") incluye información sobre el valor económico de los aseguramientos. ",
            "En algunos casos, los montos fueron reportados en dólares estadounidenses y convertidos a pesos mexicanos utilizando la tasa de cambio vigente, ",
            "por lo que las cifras son aproximaciones. ",
            "Dentro de este subconjunto, el valor promedio asegurado fue de ",
            html.Code(f"${stats_valor['mean']:,.0f}", className="inline-code"),
            ", con un mínimo de ",
            html.Code(f"${stats_valor['min']:,.0f}", className="inline-code"),
            " y un máximo de ",
            html.Code(f"${stats_valor['max']:,.0f}", className="inline-code"),
            "."
        ],
        className="section-paragraph"
    )

    df_tabla_valor_asegurado = df_detenciones.dropna(
        subset=['Valor_Asegurado_MXN']
    ).copy()

    df_tabla_valor_asegurado['Fecha'] = (
        pd.to_datetime(df_tabla_valor_asegurado['Fecha'])
        .dt.date
    )

    tabla_valor_asegurado = create_data_table(
        df_tabla_valor_asegurado,
        columns=[
            {"name": col.replace('_', ' '), "id": col}
            for col in df_tabla_valor_asegurado.columns
        ],
        page_size=10
    )


    return html.Div([
        html.H1("II. Operativos clave", className="section-title"),

        html.P("""
        En esta sección se presentan las gráficas y análisis sobre los operativos clave reportados en las conferencias matutinas. 
        Cada registro corresponde a un opertivo anunciado como relevante, independientemente de los resultados que de él se hayan derivado, y constituye 
        la unidad básica de observación para el reporte.
        """, className="section-paragraph"),

        html.H2("Los operativos clave se reportan de manera regular, con cuatro incrementos notables ", className="section-subtitle"),
        html.P(
        """
        Algunas conferencias, como las del 9 de enero, 22 de abril, 8 de julio y 7 de octubre de 2025, concentran un mayor número de operativos reportados.
        """, className="graph-subtitle"),

        dcc.Graph(figure=fig1, responsive=True),
        html.Div(
            tabla_1, 
            className="table-section"
        ),

        html.H2("Sinaloa concentra la mayor cantidad de operativos anunciados, casi duplicando a la segunda entidad", className="section-subtitle"),
        subtitulo_fig2,
        dcc.Graph(figure=fig2, responsive=True),
        html.Div(
            tabla_entidades,
            className="table-section"
        ),

        html.H2("Los operativos anunciados para Sinaloa muestran una tendencia a la baja", className="section-subtitle"),
        html.P("""
            Si se asume que los operativos destacados en las conferencias matutinas funcionan como un proxy de las prioridades del Gabinete de Seguridad, 
            los cambios mes con mes sugieren una disminución en la atención relativa otorgada a Sinaloa a partir de diciembre de 2024.
            """, className="graph-subtitle"),
        dcc.Graph(figure=fig3, responsive=True),
        html.H2("Culiacán concentra la mayor parte de los operativos clave a nivel municipal", className="section-subtitle"),
        subtitulo_municipios,
        dcc.Graph(figure=fig4, responsive=True),
        tabla_municipios,
        html.H2("La mayor parte de los resultados anunciados corresponden a detenciones y aseguramientos", className="section-subtitle"),
        html.P(
            """
            La información que el Gabinete de Seguridad presenta como resultado de los operativos clave es diversa y responde a la propia naturaleza de 
            las acciones reportadas. Un mismo operativo puede estar orientado a la localización de una persona específica, derivar en una detención, incluir 
            aseguramientos de distinto tipo o combinar varios de estos elementos. En otros casos, lo que se reporta tiene su origen en procesos judiciales o en 
            la implementación de estrategias federales específicas, sin que necesariamente se reporte un resultado único.
            """, className="section-paragraph"
        ),
        html.P(
            """
            Con el objetivo de organizar esta información y facilitar su comparación, se propuso una clasificación que agrupa los distintos resultados anunciados en categorías más amplias.
            A partir de lo observado en las conferencias, los resultados se agruparon en detenciones, detenciones prioritarias, aseguramientos, acciones judiciales, estrategias federales y
            tráfico transnacional y delitos financieros.
            """, className="section-paragraph"
        ),
        html.P(
            """
            A continuación se muestra el criterio utilizado para agrupar los distintos resultados anunciados:
            """, className="section-paragraph"
        ),
        tabla_clasificacion,
        dcc.Graph(figure=fig5, responsive=True),
        subtitulo_resultados,
        tabla_resultados,
        html.H2("En contraste, en el caso de Sinaloa, el tercer resultado más frecuente son las detenciones prioritarias", className="section-subtitle"),
        dcc.Graph(figure=fig6, responsive=True),
        tabla_sinaloa_delitos,
        html.H2("La participación institucional en los operativos anunciados se concentra en dependencias federales, con SEDENA a la cabeza", className="section-subtitle"),
        subtitulo_instituciones,
        dcc.Graph(figure=fig7, responsive=True),
        tabla_instituciones,
        html.H2("En Sinaloa, la Fiscalía Estatal aparece de forma marginal, muy por debajo de otras instituciones", className="section-subtitle"),
        subtitulo_sinaloa_autoridades,
        dcc.Graph(figure=fig8, responsive=True),
        tabla_sinaloa_autoridades,
        html.H2(
            "Valor económico de los aseguramientos anunciados",
            className="section-subtitle"
        ),
        subtitulo_valor_asegurado,
        tabla_valor_asegurado,


    ], className="section-container content-container")
