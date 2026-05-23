import dash
from dash import dcc, html, Input, Output, State, callback, no_update
import dash_bootstrap_components as dbc
from database import get_user_files

dash.register_page(__name__, path="/", title="Home")

layout = html.Div([
    dbc.Row([
        dbc.Col([
            html.Div(id="home-content")
        ])
    ])
])


@callback(
    Output("home-content", "children"),
    Input("session-store", "data"),
)
def render(session):
    if not session or not session.get("user_id"):
        return dcc.Location(pathname="/login", id="redir-home")

    files = get_user_files(session["user_id"])

    file_items = []
    for f in files:
        date_str = f["created_on"].strftime("%b %d, %Y") if hasattr(f["created_on"], "strftime") else str(f["created_on"])[:10]
        file_items.append(
            dbc.ListGroupItem(
                dbc.Row([
                    dbc.Col(html.I(className="bi bi-file-earmark-arrow-up text-warning fs-5"), width="auto"),
                    dbc.Col([
                        html.Div(f["file_name"], className="fw-semibold text-truncate"),
                        html.Small(date_str, className="text-muted"),
                    ]),
                ], align="center"),
                id={"type": "file-item", "index": f["id"]},
                action=True,
                style={"cursor": "pointer"},
                className="file-row",
                n_clicks=0,
                **{"data-file": str(f["id"])},
            )
        )

    if not file_items:
        file_items = [dbc.ListGroupItem(
            html.Div([
                html.I(className="bi bi-inbox display-6 d-block mb-2"),
                html.Span("No files uploaded yet.")
            ], className="text-center text-muted py-5")
        )]

    detail_panel = html.Div(
        [html.I(className="bi bi-arrow-left-circle display-6 d-block mb-2"),
         html.Span("Select a file to view details")],
        className="text-center text-muted py-5",
        id="file-detail-inner"
    )

    return html.Div([
        dbc.Row([
            dbc.Col([
                html.Div([
                    dbc.Button([
                        html.I(className="bi bi-cloud-upload-fill me-1"), "Upload New File"
                    ], href="/upload", color="warning", size="sm", className="fw-semibold"),
                ], className="d-flex justify-content-between align-items-center mb-4"),
            ])
        ]),
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader([html.I(className="bi bi-list-ul me-1"), f" Uploaded Files ({len(files)})"],
                                   className="bg-dark text-white fw-semibold"),
                    dbc.ListGroup(file_items, flush=True, id="file-list"),
                ], className="shadow-sm h-100"),
            ], md=5),
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader([html.I(className="bi bi-info-circle me-1"), " File Details"],
                                   className="bg-dark text-white fw-semibold"),
                    dbc.CardBody(detail_panel, id="file-detail"),
                ], className="shadow-sm h-100"),
            ], md=7),
        ], className="g-4"),
        dcc.Store(id="files-store", data=files),
    ])


@callback(
    Output("file-detail", "children"),
    Input("file-list", "n_clicks"),
    State("files-store", "data"),
    State("file-list", "active_item"),
    prevent_initial_call=True,
)
def show_detail(n, files_data, active):
    return no_update
