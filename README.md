# Farmhouse Animal Manager (Streamlit + SQLite)

Simple, smooth CRUD app to manage farmhouse animals (cow, horse, buffalo, dogs, elephants, etc.).

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
```

## Run

```powershell
.\.venv\Scripts\streamlit run app.py
```

## Data
- Uses a local SQLite database file: `data.sqlite3`
- Auto-seeds a few animals on first run.

