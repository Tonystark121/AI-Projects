# File Format Changer

A FastAPI service for converting files from one format to another. Early stage: only the basic endpoints exist so far.

## Requirements

- Python 3.12+
- [uv](https://docs.astral.sh/uv/)

## Setup

```bash
uv sync
```

## Run the server

```bash
uv run fastapi dev src/file_format_changer/main.py
```

The API runs at http://127.0.0.1:8000. Interactive docs are at http://127.0.0.1:8000/docs.

## Endpoints

| Method | Path | Description |
| --- | --- | --- |
| GET | `/` | Home page |
| GET | `/health` | Health check, returns `"status": "healthy"` |
| GET | `/api/v1/info` | Information about the app |

## Development

```bash
uv run pytest     # tests
uv run ruff check # lint
uv run mypy src   # type check
```

## Project structure

```
File_Format_Changer/
├── pyproject.toml
├── src/file_format_changer/
│   ├── __init__.py
│   └── main.py        # FastAPI app and routes
└── test/
    └── test_main.py   # endpoint tests
```
