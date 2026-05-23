import dash
from dash import dcc, html, Input, Output, State, callback, no_update
import dash_bootstrap_components as dbc
from database import verify_login, create_user

dash.register_page(__name__, path="/login", title="Login")


def _card(title: str, form_id: str, fields: list, submit_label: str,
          footer: html.Div, error_id: str) -> html.Div:
    return html.Div(
        dbc.Card([
            dbc.CardBody([
                html.Div([
                    html.Div("✔", className="swoosh"),
                    html.H4("Nike Analytics", className="fw-bold mt-1"),
                    html.P("Deloitte USI Tax Technology", className="text-muted small"),
                ], className="text-center mb-4"),
                html.Div(id=error_id),
                html.Div(fields),
                dbc.Button(submit_label, id=f"{form_id}-btn", color="warning",
                           className="w-100 fw-bold mt-3"),
                html.Hr(),
                footer,
            ])
        ], className="shadow-lg p-3"),
        className="auth-wrapper"
    )


login_layout = _card(
    "Sign In", "login",
    [
        dbc.Label("Email"),
        dbc.Input(id="login-email", type="email", placeholder="you@example.com", className="mb-3"),
        dbc.Label("Password"),
        dbc.Input(id="login-password", type="password", placeholder="••••••••"),
    ],
    "Sign In",
    html.P([
        "Don't have an account? ",
        dcc.Link("Sign up", href="/signup", className="fw-semibold text-warning")
    ], className="text-center small text-muted"),
    "login-error"
)

signup_layout = _card(
    "Create Account", "signup",
    [
        dbc.Row([
            dbc.Col([dbc.Label("First Name"), dbc.Input(id="su-first", placeholder="Jane")]),
            dbc.Col([dbc.Label("Last Name"), dbc.Input(id="su-last", placeholder="Doe")]),
        ], className="mb-3"),
        dbc.Label("Email"),
        dbc.Input(id="su-email", type="email", placeholder="you@example.com", className="mb-3"),
        dbc.Label("Mobile"),
        dbc.Input(id="su-mobile", placeholder="+1 555 000 0000", className="mb-3"),
        dbc.Label("Password"),
        dbc.Input(id="su-password", type="password", placeholder="Min. 6 characters", className="mb-3"),
        dbc.Label("Confirm Password"),
        dbc.Input(id="su-confirm", type="password", placeholder="Repeat password"),
    ],
    "Create Account",
    html.P([
        "Already have an account? ",
        dcc.Link("Sign in", href="/login", className="fw-semibold text-warning")
    ], className="text-center small text-muted"),
    "signup-error"
)


layout = login_layout


@callback(
    Output("session-store", "data", allow_duplicate=True),
    Output("login-error", "children"),
    Output("url", "pathname", allow_duplicate=True),
    Input("login-btn", "n_clicks"),
    State("login-email", "value"),
    State("login-password", "value"),
    prevent_initial_call=True,
)
def do_login(n, email, password):
    if not n:
        return no_update, no_update, no_update
    user = verify_login(email or "", password or "")
    if user is None:
        return no_update, dbc.Alert("Invalid email or password.", color="danger", className="py-2"), no_update
    return {"user_id": user.id, "name": f"{user.first_name} {user.last_name}"}, no_update, "/"


dash.register_page("signup", path="/signup", title="Sign Up", layout=signup_layout)


@callback(
    Output("session-store", "data", allow_duplicate=True),
    Output("signup-error", "children"),
    Output("url", "pathname", allow_duplicate=True),
    Input("signup-btn", "n_clicks"),
    State("su-first", "value"),
    State("su-last", "value"),
    State("su-email", "value"),
    State("su-mobile", "value"),
    State("su-password", "value"),
    State("su-confirm", "value"),
    prevent_initial_call=True,
)
def do_signup(n, first, last, email, mobile, pwd, confirm):
    if not n:
        return no_update, no_update, no_update
    if not all([first, last, email, pwd]):
        return no_update, dbc.Alert("All fields are required.", color="danger", className="py-2"), no_update
    if pwd != confirm:
        return no_update, dbc.Alert("Passwords do not match.", color="danger", className="py-2"), no_update
    if len(pwd) < 6:
        return no_update, dbc.Alert("Password must be at least 6 characters.", color="danger", className="py-2"), no_update
    user = create_user(first, last, email, pwd, mobile or "")
    if user is None:
        return no_update, dbc.Alert("An account with this email already exists.", color="danger", className="py-2"), no_update
    return {"user_id": user.id, "name": f"{user.first_name} {user.last_name}"}, no_update, "/"
