import plotly.express as px

def create_bar_graph(df,x_col, y_col, orientation, labels=None, **kwargs):
    fig = px.bar(
        df,
        x=x_col,
        y=y_col, 
        orientation=orientation,
        labels=labels,
        **kwargs
    )

    return fig

def create_line_graph(df, x_col, y_col, color, line_shape='linear', height=500, labels=None, **kwargs):
    fig = px.line(
        df,
        x=x_col,
        y=y_col,
        color=color,
        line_shape=line_shape,
        height=height,
        labels=labels,
        **kwargs
    )

    return fig

