import dash
from dash import dcc, html, Input, Output, callback
import dash_bootstrap_components as dbc
import plotly.express as px
from data_loader import (
    category_segment_breakdown,
    top4_revenue_by_year,
    top4_units_by_year,
)

dash.register_page(__name__, path="/dashboard/growth-opportunities", title="Growth Opportunities")

NIKE_ORANGE = "#f96302"
PALETTE = ["#f96302", "#1f77b4", "#2ca02c", "#9467bd"]


def layout():
    return html.Div([
        html.H5("Growth Opportunities — Competitive Analysis", className="fw-bold mb-4"),
        dbc.Row([
            # Pie chart
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("All Category Segments", className="fw-semibold small"),
                    dbc.CardBody(dcc.Graph(id="growth-pie", config={"displayModeBar": False})),
                ], className="shadow-sm h-100"),
            ], md=4),
            # Revenue bar
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Top 4 Manufacturers — Revenue by Year", className="fw-semibold small"),
                    dbc.CardBody(dcc.Graph(id="growth-revenue-bar", config={"displayModeBar": False})),
                ], className="shadow-sm h-100"),
            ], md=8),
        ], className="g-3 mb-3"),
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Top 4 Manufacturers — Units Sold by Year", className="fw-semibold small"),
                    dbc.CardBody(dcc.Graph(id="growth-units-bar", config={"displayModeBar": False})),
                ], className="shadow-sm h-100"),
            ], md=12),
        ], className="g-3"),
    ])


@callback(Output("growth-pie", "figure"), Input("url", "pathname"))
def update_pie(_):
    df = category_segment_breakdown()
    fig = px.pie(df, names="Segment", values="Units",
                 color_discrete_sequence=px.colors.qualitative.Set2)
    fig.update_traces(textposition="inside", textinfo="percent+label",
                      hovertemplate="%{label}: %{value:,} units (%{percent})")
    fig.update_layout(
        margin=dict(l=5, r=5, t=5, b=5),
        showlegend=False, paper_bgcolor="white",
        height=360,
    )
    return fig


@callback(Output("growth-revenue-bar", "figure"), Input("url", "pathname"))
def update_revenue(_):
    df = top4_revenue_by_year().copy()
    df["Year"] = df["Year"].astype(str)
    fig = px.bar(
        df, x="Year", y="Revenue", color="Manufacturer",
        color_discrete_map={"Nike": NIKE_ORANGE},
        color_discrete_sequence=PALETTE,
        barmode="group",
    )
    fig.update_layout(
        margin=dict(l=10, r=10, t=10, b=10),
        legend=dict(orientation="h", y=-0.3, font=dict(size=11)),
        plot_bgcolor="white", paper_bgcolor="white",
        xaxis=dict(showgrid=False), yaxis=dict(gridcolor="#f0f0f0", tickprefix="$"),
        height=320,
    )
    return fig


@callback(Output("growth-units-bar", "figure"), Input("url", "pathname"))
def update_units(_):
    df = top4_units_by_year().copy()
    df["Year"] = df["Year"].astype(str)
    fig = px.bar(
        df, x="Year", y="Units", color="Manufacturer",
        color_discrete_map={"Nike": NIKE_ORANGE},
        color_discrete_sequence=PALETTE,
        barmode="group",
    )
    fig.update_layout(
        margin=dict(l=10, r=10, t=10, b=10),
        legend=dict(orientation="h", y=-0.25, font=dict(size=11)),
        plot_bgcolor="white", paper_bgcolor="white",
        xaxis=dict(showgrid=False), yaxis=dict(gridcolor="#f0f0f0"),
        height=300,
    )
    return fig
