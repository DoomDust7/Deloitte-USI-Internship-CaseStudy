# Nike Sales Analytics Platform

Deloitte USI Tax Technology — FY23 Power BI Internship Case Study

Two implementations of the same project:

| Folder | Stack | Purpose |
|--------|-------|---------|
| `classic/` | ASP.NET Core 8 MVC + EF Core + SQLite | Original tech stack from the case study |
| `modern/` | Python Dash + Plotly + Pandas + SQLite | Modernised, fully runnable on macOS |

---

## Data

The source Excel file lives at `data/salesfact.xlsx` — a 6-sheet star schema:

- **Salesfact** — ~1M sales transactions (ProductID, Date, Zip, Units, Revenue)
- **Product** — 2,412 products across 14 manufacturers (Nike + 13 competitors)
- **Date** — Time dimension with rolling periods and YTD helpers
- **Geo** — 39,948 ZIP codes mapped to State, Region, District
- **Manufacturer** — 14 manufacturer records
- **Sentiment** — Brand sentiment scores by date, state, and manufacturer

---

## classic/ — ASP.NET Core 8 MVC

### Requirements

- [.NET 8 SDK](https://dotnet.microsoft.com/download/dotnet/8)

### Run

```bash
cd classic/NikeAnalytics
dotnet restore
dotnet run
# → http://localhost:5000
```

### Features

| Screen | Route |
|--------|-------|
| Login | `/Account/Login` |
| Sign Up | `/Account/Signup` |
| Home (file list + metadata) | `/` |
| Upload | `/Upload` |
| User Management | `/User/Manage` |

Database is created automatically at `classic/NikeAnalytics/nike_analytics.db` on first run.

---

## modern/ — Python Dash Analytics Platform

### Requirements

- Python 3.11+

### Run

```bash
cd modern
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
# → http://127.0.0.1:8050
```

### Features

**Web App (matches case study spec)**

| Screen | Route |
|--------|-------|
| Login | `/login` |
| Sign Up | `/signup` |
| Home (file list + metadata) | `/` |
| Upload | `/upload` |
| User Management | `/profile` |

**Analytics Dashboards (Power BI equivalent)**

| Dashboard Page | Route | Visualizations |
|----------------|-------|----------------|
| Market Share | `/dashboard/market-share` | Line chart (MS % vs Rolling 12M), stacked bar (units by month), horizontal bar (segment volume), YoY bar (cross-filter trigger) |
| YTD Category | `/dashboard/ytd-category` | Treemap (units by mfr + region), line chart (units by month per mfr) |
| Growth Opportunities | `/dashboard/growth-opportunities` | Pie chart (segments), grouped bar (revenue by year), grouped bar (units by year) |

### Cross-filtering

On the Market Share page, clicking any bar in the "YoY Change" chart highlights the selected rolling period across all other charts on that page.

### Production

```bash
gunicorn app:server -b 0.0.0.0:8050 -w 2
```

---

## Architecture

```
NikeSalesAnalytics/
├── data/salesfact.xlsx          ← source data (read-only)
├── classic/                     ← ASP.NET Core 8 MVC
│   └── NikeAnalytics/
│       ├── Models/              ← ApplicationUser, UploadedFile, ViewModels
│       ├── Data/                ← EF Core DbContext (SQLite)
│       ├── Controllers/         ← Account, Home, Upload, User
│       └── Views/               ← Razor views per screen
└── modern/                      ← Python Dash
    ├── app.py                   ← Dash entry point + routing + sidebar
    ├── data_loader.py           ← Excel → pandas, all dashboard metrics
    ├── database.py              ← SQLite ORM (users, uploaded_files)
    └── pages/                   ← One file per page/dashboard
        ├── login.py + signup
        ├── home.py
        ├── upload.py
        ├── user_management.py
        ├── market_share.py
        ├── ytd_category.py
        └── growth_opp.py
```
