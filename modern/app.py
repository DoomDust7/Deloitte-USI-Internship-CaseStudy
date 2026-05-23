import dash
from dash import dcc, html, Input, Output, State, callback, no_update, page_container
import dash_bootstrap_components as dbc
from database import init_db

init_db()

app = dash.Dash(
    __name__,
    use_pages=True,
    external_stylesheets=[
        dbc.themes.BOOTSTRAP,
        "https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.1/font/bootstrap-icons.css",
    ],
    suppress_callback_exceptions=True,
)
server = app.server

PUBLIC_ROUTES = {"/login", "/signup"}

NAV_ITEMS = [
    ("bi bi-house", "Home", "/"),
    ("bi bi-cloud-upload", "Upload", "/upload"),
    ("bi bi-person-gear", "My Profile", "/profile"),
]

DASHBOARD_ITEMS = [
    ("bi bi-bar-chart-line", "Market Share", "/dashboard/market-share"),
    ("bi bi-calendar3", "YTD Category", "/dashboard/ytd-category"),
    ("bi bi-graph-up-arrow", "Growth Opps", "/dashboard/growth-opportunities"),
]


def sidebar(session):
    name = (session or {}).get("name", "")

    def nav_link(icon, label, href):
        return dbc.NavLink(
            [html.I(className=f"{icon} me-2"), label],
            href=href, active="exact",
        )

    return html.Div([
        html.A([html.Span("NIKE"), " Analytics"], href="/", className="sidebar-brand"),
        html.Hr(style={"borderColor": "#333"}),
        html.Div("Menu", className="nav-section"),
        dbc.Nav([nav_link(*item) for item in NAV_ITEMS], vertical=True, pills=True),
        html.Div("Dashboards", className="nav-section"),
        dbc.Nav([nav_link(*item) for item in DASHBOARD_ITEMS], vertical=True, pills=True),
        html.Div(style={"flexGrow": 1}),
        html.Hr(style={"borderColor": "#333"}),
        dbc.Nav([
            dbc.NavLink(
                [html.I(className="bi bi-box-arrow-right me-2"), "Logout"],
                id="logout-btn", href="#", style={"color": "#adb5bd"},
            )
        ], vertical=True) if name else html.Div(),
        html.Small(name, className="text-muted ms-2") if name else html.Div(),
    ], className="sidebar")


app.layout = html.Div([
    dcc.Location(id="url"),
    dcc.Store(id="session-store", storage_type="session"),
    html.Div(id="page-wrapper"),
])


@callback(
    Output("page-wrapper", "children"),
    Input("url", "pathname"),
    State("session-store", "data"),
)
def route(pathname, session):
    if pathname in PUBLIC_ROUTES or pathname is None:
        return page_container

    if not session or not session.get("user_id"):
        return dcc.Location(pathname="/login", id="force-login")

    return html.Div([
        sidebar(session),
        html.Div(page_container, className="main-content"),
    ])


@callback(
    Output("session-store", "data", allow_duplicate=True),
    Output("url", "pathname", allow_duplicate=True),
    Input("logout-btn", "n_clicks"),
    prevent_initial_call=True,
)
def logout(n):
    if n:
        return None, "/login"
    return no_update, no_update


if __name__ == "__main__":
    app.run(debug=True, port=8050)
