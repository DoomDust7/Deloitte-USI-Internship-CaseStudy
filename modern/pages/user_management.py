import dash
from dash import dcc, html, Input, Output, State, callback, no_update
import dash_bootstrap_components as dbc
import bcrypt
from database import get_user, update_user, get_session

dash.register_page(__name__, path="/profile", title="My Profile")

layout = html.Div([
    html.Div(id="profile-content"),
])


@callback(
    Output("profile-content", "children"),
    Input("session-store", "data"),
)
def render(session):
    if not session or not session.get("user_id"):
        return dcc.Location(pathname="/login", id="redir-profile")

    user = get_user(session["user_id"])
    if not user:
        return dcc.Location(pathname="/login", id="redir-profile2")

    return dbc.Row(
        dbc.Col([
            dbc.Card([
                dbc.CardHeader([html.I(className="bi bi-person-gear me-1"), " Manage Profile"],
                               className="bg-dark text-white fw-semibold"),
                dbc.CardBody([
                    html.Div(id="profile-success"),
                    html.H6("Personal Info", className="text-muted fw-semibold text-uppercase mb-3",
                            style={"fontSize": ".75rem", "letterSpacing": ".08em"}),
                    dbc.Row([
                        dbc.Col([dbc.Label("First Name"), dbc.Input(id="p-first", value=user.first_name)]),
                        dbc.Col([dbc.Label("Last Name"), dbc.Input(id="p-last", value=user.last_name)]),
                    ], className="mb-3"),
                    dbc.Label("Email"),
                    dbc.Input(id="p-email", type="email", value=user.email, className="mb-3"),
                    dbc.Label("Mobile Number"),
                    dbc.Input(id="p-mobile", value=user.mobile_number, className="mb-4"),

                    html.H6("Change Password (optional)",
                            className="text-muted fw-semibold text-uppercase mb-3",
                            style={"fontSize": ".75rem", "letterSpacing": ".08em"}),
                    dbc.Label("New Password"),
                    dbc.Input(id="p-newpwd", type="password", placeholder="Leave blank to keep current",
                              className="mb-3"),
                    dbc.Label("Confirm New Password"),
                    dbc.Input(id="p-confirmpwd", type="password", className="mb-4"),

                    html.Hr(),
                    dbc.Label(["Current Password ", html.Span("*", className="text-danger")]),
                    dbc.Input(id="p-curpwd", type="password",
                              placeholder="Required to save any changes", className="mb-4"),

                    dbc.Button([html.I(className="bi bi-save me-1"), " Save Changes"],
                               id="save-profile-btn", color="warning",
                               className="w-100 fw-bold py-2"),
                ], className="p-4"),
            ], className="shadow-sm"),
        ], md=7),
        justify="center",
    )


@callback(
    Output("profile-success", "children"),
    Output("session-store", "data", allow_duplicate=True),
    Input("save-profile-btn", "n_clicks"),
    State("p-first", "value"),
    State("p-last", "value"),
    State("p-email", "value"),
    State("p-mobile", "value"),
    State("p-newpwd", "value"),
    State("p-confirmpwd", "value"),
    State("p-curpwd", "value"),
    State("session-store", "data"),
    prevent_initial_call=True,
)
def save_profile(n, first, last, email, mobile, new_pwd, confirm_pwd, cur_pwd, session):
    if not n:
        return no_update, no_update
    if not session or not session.get("user_id"):
        return no_update, no_update

    user = get_user(session["user_id"])
    if not user:
        return dbc.Alert("User not found.", color="danger"), no_update

    if not bcrypt.checkpw((cur_pwd or "").encode(), user.password_hash.encode()):
        return dbc.Alert("Current password is incorrect.", color="danger", className="py-2"), no_update

    if new_pwd and new_pwd != confirm_pwd:
        return dbc.Alert("New passwords do not match.", color="danger", className="py-2"), no_update

    update_user(session["user_id"], first or "", last or "", email or "",
                mobile or "", new_pwd if new_pwd else None)

    new_session = {**session, "name": f"{first} {last}"}
    return (
        dbc.Alert([html.I(className="bi bi-check-circle-fill me-2"), "Profile updated successfully!"],
                  color="success", className="d-flex align-items-center py-2"),
        new_session,
    )
