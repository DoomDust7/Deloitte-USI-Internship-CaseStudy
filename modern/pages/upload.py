import base64
import os
import uuid
from pathlib import Path

import dash
from dash import dcc, html, Input, Output, State, callback, no_update
import dash_bootstrap_components as dbc
from database import add_file

dash.register_page(__name__, path="/upload", title="Upload File")

UPLOAD_DIR = Path(__file__).parent.parent / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

layout = html.Div([
    dcc.Location(id="upload-redir"),
    html.Div(id="upload-content"),
])


@callback(
    Output("upload-content", "children"),
    Input("session-store", "data"),
)
def render(session):
    if not session or not session.get("user_id"):
        return dcc.Location(pathname="/login", id="redir-upload")

    return dbc.Row(
        dbc.Col([
            dbc.Card([
                dbc.CardHeader([html.I(className="bi bi-cloud-upload-fill me-1"), " Upload Document"],
                               className="bg-dark text-white fw-semibold"),
                dbc.CardBody([
                    html.Div(id="upload-success"),
                    dcc.Upload(
                        id="upload-input",
                        children=html.Div([
                            html.I(className="bi bi-cloud-arrow-up display-4 text-muted d-block mb-2"),
                            html.P("Click to browse or drag & drop", className="mb-1 fw-semibold text-muted"),
                            html.Small("Supports Excel, CSV, PDF and more", className="text-muted"),
                        ]),
                        className="upload-zone p-5 text-center rounded-3",
                        style={"cursor": "pointer", "border": "2px dashed #dee2e6"},
                        multiple=False,
                    ),
                    dbc.Button([html.I(className="bi bi-upload me-1"), " Upload"],
                               id="do-upload-btn", color="warning",
                               className="w-100 fw-bold py-2 mt-4"),
                ], className="p-4"),
            ], className="shadow-sm"),
        ], md=7),
        justify="center",
    )


@callback(
    Output("upload-success", "children"),
    Input("do-upload-btn", "n_clicks"),
    State("upload-input", "contents"),
    State("upload-input", "filename"),
    State("session-store", "data"),
    prevent_initial_call=True,
)
def handle_upload(n, contents, filename, session):
    if not n or not contents or not filename:
        return dbc.Alert("Please select a file first.", color="warning", className="py-2")
    if not session or not session.get("user_id"):
        return no_update

    content_type, content_string = contents.split(",", 1)
    data = base64.b64decode(content_string)
    unique_name = f"{uuid.uuid4()}_{filename}"
    save_path = UPLOAD_DIR / unique_name
    save_path.write_bytes(data)

    add_file(session["user_id"], filename, str(save_path))

    return dbc.Alert(
        [html.I(className="bi bi-check-circle-fill me-2"), f"'{filename}' uploaded successfully!"],
        color="success", className="d-flex align-items-center py-2"
    )
