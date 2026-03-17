from dash import html


def Header(title_text="Nombre del Proyecto"):
    """Renderiza el encabezado principal de la aplicación."""

    return html.Div(
        [
            html.Div(
                [
                    html.H1(title_text, id="header-title"),
                ],
                id="header-inner",
            )
        ],
        id="header-container",
    )
