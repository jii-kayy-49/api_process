# Cancer Registry API

A starter FastAPI project for cancer registry data and validation workflows.

## Project layout

```text
cancer_registry_api/
├── app/
│   ├── __init__.py
│   ├── main.py
│   │
│   ├── api/
│   ├── validation/
│   │   ├── __init__.py
│   │   └── engine.py
│   ├── schemas/
│   │   └── __init__.py
│   └── database/
│       ├── __init__.py
│       └── connection.py
├── rules/
│   └── patient.yaml
├── tests/
│   └── __init__.py
├── .env
├── requirements.txt
└── README.md
```

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Run

```powershell
uvicorn app.main:app --reload
```

The API is available at `http://127.0.0.1:8000`. Interactive documentation is available at `/docs`.

## Test

```powershell
pytest
```

The initial health check is available at `GET /health`.
