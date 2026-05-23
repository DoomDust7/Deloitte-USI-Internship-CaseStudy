import dash
from dash import dcc, html, Input, Output, callback
import dash_bootstrap_components as dbc
import plotly.express as px
import plotly.graph_objects as go
from data_loader import (
    ytd_units_by_manufacturer_region,
    units_by_month_all_manufacturers,
    available_years,
)

dash.register_page(__name__, path="/dashboard/ytd-category", title="YTD Category")

NIKE_ORANGE = "#f96302"
PALETTE = px.colors.qualitative.Set2


def layout():
    years = available_years()
    latest = years[-1] if years else 2015

    return html.Div([
        dbc.Row([
            dbc.Col(html.H5("YTD Category Dashboard", className="fw-bold mb-0"), md=8),
            dbc.Col([
                dbc.Select(
                    id="ytd-year-select",
                    options=[{"label": str(y), "value": y} for y in years],
                    value=latest,
                    className="form-select-sm",
                ),
            ], md=4, className="text-end"),
        ], className="align-items-center mb-4"),

        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Total Units YTD by Manufacturer & Region", className="fw-semibold small"),
                    dbc.CardBody(dcc.Graph(id="ytd-treemap", config={"displayModeBar": False})),
                ], className="shadow-sm h-100"),
            ], md=5),
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Total Units by Month & Manufacturer (Top 6)", className="fw-semibold small"),
                    dbc.CardBody(dcc.Graph(id="ytd-line-chart", config={"displayModeBar": False})),
                ], className="shadow-sm h-100"),
            ], md=7),
        ], className="g-3"),
    ])


@callback(
    Output("ytd-treemap", "figure"),
    Input("ytd-year-select", "value"),
)
def update_treemap(year):
    df = ytd_units_by_manufacturer_region(int(year) if year else None)
    df = df.dropna(subset=["Region"])
    fig = px.treemap(
        df, path=["Region", "Manufacturer"], values="Units",
        color="Units", color_continuous_scale="Oranges",
        title=f"YTD {year}",
    )
    fig.update_traces(textinfo="label+value+percent parent")
    fig.update_layout(
        margin=dict(l=5, r=5, t=40, b=5),
        paper_bgcolor="white",
        coloraxis_showscale=False,
        height=420,
    )
    return fig


@callback(
    Output("ytd-line-chart", "figure"),
    Input("ytd-year-select", "value"),
)
def update_line(_):
    df = units_by_month_all_manufacturers()
    fig = px.line(
        df, x="YearMonth", y="Units", color="Manufacturer",
        color_discrete_map={"Nike": NIKE_ORANGE},
        color_discrete_sequence=PALETTE,
        line_group="Manufacturer",
    )
    fig.update_traces(selector=dict(name="Nike"), line=dict(width=3, color=NIKE_ORANGE))
    fig.update_layout(
        margin=dict(l=10, r=10, t=10, b=10),
        legend=dict(orientation="h", y=-0.25, font=dict(size=10)),
        hovermode="x unified",
        plot_bgcolor="white", paper_bgcolor="white",
        xaxis=dict(showgrid=False), yaxis=dict(gridcolor="#f0f0f0"),
        height=420,
    )
    return fig
