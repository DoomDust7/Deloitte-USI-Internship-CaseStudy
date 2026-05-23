import dash
from dash import dcc, html, Input, Output, State, callback, no_update
import dash_bootstrap_components as dbc
import plotly.express as px
import plotly.graph_objects as go
from data_loader import (
    market_share_over_time, units_by_month_manufacturer,
    category_volume_by_segment, market_share_yoy_change,
)

dash.register_page(__name__, path="/dashboard/market-share", title="Market Share")

NIKE_ORANGE = "#f96302"
PALETTE = px.colors.qualitative.Set2


def layout():
    return html.Div([
        html.H5("Market Share Dashboard", className="fw-bold mb-4"),
        dbc.Row([
            # Chart 1: MS over time
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("% Units Market Share vs. Rolling 12M", className="fw-semibold small"),
                    dbc.CardBody(dcc.Graph(id="ms-line-chart", config={"displayModeBar": False})),
                ], className="shadow-sm h-100"),
            ], md=6),
            # Chart 2: Units by Month
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Total Units by Month (Top Manufacturers)", className="fw-semibold small"),
                    dbc.CardBody(dcc.Graph(id="units-month-chart", config={"displayModeBar": False})),
                ], className="shadow-sm h-100"),
            ], md=6),
        ], className="g-3 mb-3"),
        dbc.Row([
            # Chart 3: Category volume
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Total Category Volume by Segment", className="fw-semibold small"),
                    dbc.CardBody(dcc.Graph(id="segment-chart", config={"displayModeBar": False})),
                ], className="shadow-sm h-100"),
            ], md=5),
            # Chart 4: YoY Change (cross-filter trigger)
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader([
                        "Market Share YoY Change by Rolling Period ",
                        html.Span("(click bar to filter)", className="text-muted fw-normal"),
                    ], className="fw-semibold small"),
                    dbc.CardBody(dcc.Graph(id="yoy-chart", config={"displayModeBar": False})),
                ], className="shadow-sm h-100"),
            ], md=7),
        ], className="g-3"),
        dcc.Store(id="ms-filter-store"),
    ])


@callback(Output("ms-line-chart", "figure"), Input("ms-filter-store", "data"))
def update_ms_line(_):
    df = market_share_over_time()
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["YearMonth"], y=df["ms_pct"],
        name="% Market Share", line=dict(color=NIKE_ORANGE, width=2.5),
        mode="lines",
    ))
    fig.add_trace(go.Scatter(
        x=df["YearMonth"], y=df["ms_rolling12"],
        name="Rolling 12M", line=dict(color="#1f77b4", width=2, dash="dash"),
        mode="lines",
    ))
    fig.update_layout(
        margin=dict(l=10, r=10, t=10, b=10),
        yaxis_title="% Market Share",
        legend=dict(orientation="h", y=-0.25),
        hovermode="x unified",
        plot_bgcolor="white",
        paper_bgcolor="white",
        xaxis=dict(showgrid=False),
        yaxis=dict(gridcolor="#f0f0f0"),
        height=280,
    )
    return fig


@callback(Output("units-month-chart", "figure"), Input("ms-filter-store", "data"))
def update_units_month(_):
    df = units_by_month_manufacturer()
    fig = px.bar(
        df, x="YearMonth", y="Units", color="Manufacturer",
        color_discrete_map={"Nike": NIKE_ORANGE},
        color_discrete_sequence=PALETTE,
    )
    fig.update_layout(
        margin=dict(l=10, r=10, t=10, b=10),
        legend=dict(orientation="h", y=-0.3, font=dict(size=10)),
        plot_bgcolor="white", paper_bgcolor="white",
        xaxis=dict(showgrid=False), yaxis=dict(gridcolor="#f0f0f0"),
        height=280, barmode="stack",
    )
    return fig


@callback(Output("segment-chart", "figure"), Input("ms-filter-store", "data"))
def update_segment(_):
    df = category_volume_by_segment()
    fig = px.bar(df, y="Segment", x="Units", orientation="h",
                 color="Units", color_continuous_scale="Oranges")
    fig.update_layout(
        margin=dict(l=10, r=10, t=10, b=10),
        coloraxis_showscale=False,
        plot_bgcolor="white", paper_bgcolor="white",
        yaxis=dict(categoryorder="total ascending"),
        xaxis=dict(gridcolor="#f0f0f0"),
        height=280,
    )
    return fig


@callback(Output("yoy-chart", "figure"), Input("ms-filter-store", "data"))
def update_yoy(_):
    df = market_share_yoy_change()
    colors = [NIKE_ORANGE if v >= 0 else "#636efa" for v in df["yoy_change"]]
    fig = go.Figure(go.Bar(
        x=df["yoy_change"], y=df["Rolling Period"], orientation="h",
        marker_color=colors, hovertemplate="%{y}: %{x:.1f}pp<extra></extra>",
    ))
    fig.update_layout(
        margin=dict(l=10, r=10, t=10, b=10),
        plot_bgcolor="white", paper_bgcolor="white",
        xaxis_title="YoY Change (pp)", xaxis=dict(gridcolor="#f0f0f0"),
        yaxis=dict(showgrid=False),
        height=280,
    )
    return fig


@callback(
    Output("ms-filter-store", "data"),
    Input("yoy-chart", "clickData"),
    State("ms-filter-store", "data"),
    prevent_initial_call=True,
)
def cross_filter(click_data, current):
    if click_data is None:
        return no_update
    period = click_data["points"][0]["y"]
    if current and current.get("period") == period:
        return {}
    return {"period": period}
