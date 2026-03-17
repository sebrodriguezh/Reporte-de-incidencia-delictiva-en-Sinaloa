from dash import dash_table

def get_top_summary(df, label_col, value_col, total_base):
    fila_top = df.loc[df[value_col].idxmax()]

    valor = int(fila_top[value_col])
    porcentaje = round((valor / total_base) * 100, 1) if total_base > 0 else 0

    return {
        'label': fila_top[label_col],
        'value': valor,
        'percentage': porcentaje
    }

def prepare_table_df(df, sort_col):
    return (
        df
        .sort_values(sort_col, ascending=False)
        .reset_index(drop=True)
    )

def create_data_table(
    df,
    columns,
    page_size=10,
    sort_action="native",
    style_cell=None,
    style_header=None,
    style_table=None,
    ):

    default_style_cell = {
        "textAlign": "left",
        "fontSize": "clamp(14px, 2vw, 18px)",
        "padding": "10px 12px",
        "height": "auto",
        "whiteSpace": "normal",
    }

    default_style_header = {
        "fontFamily": "Franklin-SemiBold",
        "fontSize": "clamp(15px, 2vw, 19px)",
        "padding": "12px 14px",
        "backgroundColor": "#f5f5f5",
    }

    return dash_table.DataTable(
        data=df.to_dict("records"),
        columns=columns,
        page_action="native",
        page_size=page_size,
        sort_action=sort_action,
        style_cell=style_cell or default_style_cell,
        style_header=style_header or default_style_header,
        style_table=style_table or {
            "overflowX": "auto",
            "minWidth": "100%",
        },
    )
