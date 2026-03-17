import dash
from dash import Dash, dcc, html

from components.header import Header
from config import APP_TITLE, EXTERNAL_STYLESHEETS
from layouts.aseguramientos import layout_aseguramientos
from layouts.detenciones import layout_detenciones
from layouts.home import layout_home
from layouts.personas import layout_personas

TAB_LAYOUTS = {
    "home": layout_home,
    "detenciones": layout_detenciones,
    "personas": layout_personas,
    "aseguramientos": layout_aseguramientos,
}

app = Dash(
    __name__,
    external_stylesheets=EXTERNAL_STYLESHEETS,
    meta_tags=[{"name": "viewport", "content": "width=device-width, initial-scale=1"}],
)
app.title = APP_TITLE
server = app.server

app.layout = html.Div(
    [
        Header(APP_TITLE),
        html.Div(
            [
                html.Div(
                    [
                        dcc.Tabs(
                            id="tabs",
                            value="home",
                            children=[
                                dcc.Tab(label="INICIO", value="home", className="custom-tab"),
                                dcc.Tab(label="OPERATIVOS", value="detenciones", className="custom-tab"),
                                dcc.Tab(label="PERSONAS", value="personas", className="custom-tab"),
                                dcc.Tab(label="ASEGURAMIENTOS", value="aseguramientos", className="custom-tab"),
                            ],
                            className="tab-bar",
                        )
                    ],
                    className="tabs-shell content-container",
                )
            ],
            id="tabs-container",
        ),
        html.Div(id="content"),
    ]
)


@app.callback(
    dash.dependencies.Output("content", "children"),
    dash.dependencies.Input("tabs", "value"),
)
def switch_tab(tab):
    render_layout = TAB_LAYOUTS.get(tab, layout_home)
    return render_layout()


if __name__ == "__main__":
    app.run(debug=True)
