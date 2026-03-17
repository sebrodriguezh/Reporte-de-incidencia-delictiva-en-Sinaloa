import pprint

import pandas as pd
from dash import dcc, html

from components.graphs import create_bar_graph
from components.tables import create_data_table, get_top_summary
from processing.loader import get_operativos_df, get_personas_df
from processing.mapping import MAPEO_ORGANIZACION_PRINCIPAL
from processing.stats import (
    agg_personas_por_organizacion_principal,
    agg_personas_por_subgrupo,
    get_non_null_count,
    get_rango_fechas,
    get_today,
)

codigo_homologacion = pprint.pformat(MAPEO_ORGANIZACION_PRINCIPAL, width=80)


def layout_personas():
    df_personas = get_personas_df()
    df_detenciones = get_operativos_df()

    fecha_corte = get_today()
    fecha_primer_operativo, fecha_ultimo_operativo = get_rango_fechas(df_detenciones)
    total_personas = len(df_personas)
    personas_con_nombre = df_personas["Nombre_Completo"].notna().sum()
    pct_nombre = round(personas_con_nombre / total_personas * 100, 1)
    personas_con_edad = df_personas["Edad"].notna().sum()
    pct_edad = round(personas_con_edad / total_personas * 100, 1)
    personas_con_orden_eua = (df_personas["Orden_Detención_EUA"] == True).sum()
    pct_orden_eua = round(personas_con_orden_eua / total_personas * 100, 1)
    personas_con_alias = df_personas["Alias_o_Cargo"].notna().sum()
    pct_alias = round(personas_con_alias / total_personas * 100, 1)
    personas_con_cartel = get_non_null_count(df_personas, "Cartel_Organization")
    pct_cartel = round(personas_con_cartel / total_personas * 100, 1)
    menores_edad = df_personas[
        df_personas["Edad"].notna()
        & (
            (df_personas["Edad"] == "<17")
            | (pd.to_numeric(df_personas["Edad"], errors="coerce") < 18)
        )
    ].shape[0]

    parrafo_exploratorio_datos = html.P(
        [
            "Al ",
            html.Code(fecha_corte, className="inline-code"),
            ", entre el ",
            html.Code(fecha_primer_operativo, className="inline-code"),
            " y el ",
            html.Code(fecha_ultimo_operativo, className="inline-code"),
            ", se anunciaron ",
            html.Code(total_personas, className="inline-code"),
            " detenciones de personas como resultado de los operativos clave. ",
            "De este total, ",
            html.Code(personas_con_nombre, className="inline-code"),
            " (",
            html.Code(f"{pct_nombre}%", className="inline-code"),
            ") incluyen el nombre de la persona detenida. La edad fue reportada en ",
            html.Code(personas_con_edad, className="inline-code"),
            " registros (",
            html.Code(f"{pct_edad}%", className="inline-code"),
            ") y, dentro de este subconjunto, ",
            html.Code(menores_edad, className="inline-code"),
            " corresponden a menores de edad. En ",
            html.Code(personas_con_orden_eua, className="inline-code"),
            " (",
            html.Code(f"{pct_orden_eua}%", className="inline-code"),
            ") casos existe una orden de extradición a Estados Unidos. En ",
            html.Code(personas_con_alias, className="inline-code"),
            " (",
            html.Code(f"{pct_alias}%", className="inline-code"),
            ") ocasiones se especificó un cargo asociado a la persona, y en ",
            html.Code(personas_con_cartel, className="inline-code"),
            " (",
            html.Code(f"{pct_cartel}%", className="inline-code"),
            "), se incluye información sobre la organización criminal a la que se le vincula.",
        ],
        className="section-paragraph",
    )

    df_semblanzas = df_personas[
        df_personas["Nombre_Completo"].notna() & df_personas["Alias_o_Cargo"].notna()
    ].copy()
    tabla_semblanzas = create_data_table(
        df_semblanzas,
        columns=[{"name": col.replace("_", " "), "id": col} for col in df_semblanzas.columns],
        page_size=10,
    )

    df_agg_carteles = agg_personas_por_organizacion_principal(df_personas)
    top_cartel = get_top_summary(
        df_agg_carteles,
        label_col="Organizacion_Principal",
        value_col="Total_Personas",
        total_base=personas_con_cartel,
    )
    subtitulo_carteles = html.P(
        [
            "De las ",
            html.Code(personas_con_cartel, className="inline-code"),
            " personas detenidas para las que se reportó una organización criminal en los anuncios de resultados clave, ",
            "las detenciones de personas vinculadas al ",
            html.Code(top_cartel["label"].upper(), className="inline-code"),
            " son las que se anuncian con mayor frecuencia en las conferencias matutinas, con ",
            html.Code(top_cartel["value"], className="inline-code"),
            " personas detenidas (",
            html.Code(f"{top_cartel['percentage']}%", className="inline-code"),
            " del total).",
        ],
        className="graph-subtitle",
    )

    fig_carteles = create_bar_graph(
        df_agg_carteles,
        x_col="Total_Personas",
        y_col="Organizacion_Principal",
        orientation="h",
    )
    fig_carteles.update_layout(
        yaxis=dict(
            tickmode="array",
            tickvals=df_agg_carteles["Organizacion_Principal"],
            ticktext=df_agg_carteles["Organizacion_Principal"],
        ),
        height=900,
    )

    df_tabla_carteles = df_agg_carteles.copy()
    df_tabla_carteles["Porcentaje"] = (
        df_tabla_carteles["Total_Personas"] / personas_con_cartel * 100
    ).round(1)
    tabla_carteles = create_data_table(
        df_tabla_carteles.sort_values("Total_Personas", ascending=False),
        columns=[
            {"name": "Organización criminal principal", "id": "Organizacion_Principal"},
            {"name": "Personas detenidas", "id": "Total_Personas"},
            {"name": "Porcentaje del total", "id": "Porcentaje"},
        ],
        page_size=10,
    )

    df_subgrupos_cds, total_cds_subgrupos = agg_personas_por_subgrupo(
        df_personas,
        org_principal="cds",
    )
    top_subgrupo_cds = get_top_summary(
        df_subgrupos_cds,
        label_col="Subgrupo",
        value_col="Total_Personas",
        total_base=total_cds_subgrupos,
    )
    fig_subgrupos_cds = create_bar_graph(
        df_subgrupos_cds,
        x_col="Total_Personas",
        y_col="Subgrupo",
        orientation="h",
    )
    subtitulo_subgrupos_cds = html.P(
        [
            "De las ",
            html.Code(total_cds_subgrupos, className="inline-code"),
            " personas detenidas vinculadas al Cártel de Sinaloa para las que se especificó una facción, ",
            html.Code(top_subgrupo_cds["label"].title(), className="inline-code"),
            " concentra ",
            html.Code(top_subgrupo_cds["value"], className="inline-code"),
            " casos (",
            html.Code(f"{top_subgrupo_cds['percentage']}%", className="inline-code"),
            " del total).",
        ],
        className="graph-subtitle",
    )

    return html.Div(
        [
            html.H1("III. Personas detenidas", className="section-title"),
            html.P(
                """
        En esta sección se analizan las personas detenidas como resultado de los operativos
        anunciados en las conferencias matutinas. Cada registro corresponde a una persona detenida,
        aun cuando no siempre se haya difundido información sobre su identidad.
        Por ello, la ausencia de datos en los campos refleja más los límites en la información pública
        disponible y no la ausencia de la detención.
        """,
                className="section-paragraph",
            ),
            html.P(
                """
        Cuando fue posible, la información disponible sobre cada detención, como el nombre, edad
        o la organización criminal con la que se le vincula a la persona, fue complementada con fuentes
        abiertas. Estas incluyen las fichas informativas difundidas por el Gabinete de Seguridad, notas de
        prensa de medios nacionales y locales, así como publicaciones realizadas en X por el Secretario de Seguridad.
        """,
                className="section-paragraph",
            ),
            html.H2(
                "Alcance y características de las personas detenidas",
                className="section-subtitle",
            ),
            parrafo_exploratorio_datos,
            html.H2("Semblanzas de las personas detenidas", className="section-subtitle"),
            tabla_semblanzas,
            html.H2(
                "Las detenciones de personas vinculadas al Cártel de Sinaloa son las más anunciadas en las conferencias matutinas",
                className="section-subtitle",
            ),
            html.P(
                """
        Para este análisis, se identificó la organización criminal principal asociada a cada persona detenida
        de la que se contó con esta información. Cuando se mencionaron subgrupos o facciones, estos se adscribieron a la organización
        matriz. En los casos donde se reportaron vínculos con más de una organización principal, cada mención
        se cuenta de manera independiente.
        """,
                className="section-paragraph",
            ),
            html.P(
                """
        A continuación se muestra el código empleado para esta homologación:
        """,
                className="section-paragraph",
            ),
            html.Pre(html.Code(codigo_homologacion, className="code-block")),
            subtitulo_carteles,
            dcc.Graph(figure=fig_carteles, responsive=True),
            tabla_carteles,
            html.H2(
                "Los Mayos concentran la mayor parte de las detenciones entre las facciones identificadas del Cártel de Sinaloa",
                className="section-subtitle",
            ),
            subtitulo_subgrupos_cds,
            dcc.Graph(figure=fig_subgrupos_cds, responsive=True),
        ],
        className="section-container content-container",
    )
