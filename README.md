# AI-Projects

A collection of small, self-contained projects. Each project lives in its own folder with its own dependencies, README, and tests.

## Projects

| Project | Description | Stack |
| --- | --- | --- |
| [File_Format_Changer](File_Format_Changer/) | API for converting files between formats | Python 3.12, FastAPI, uv |

More projects will be added over time.

## Repository layout

```
.
├── README.md                 # this file
└── File_Format_Changer/      # one folder per project
    ├── README.md             # project-specific docs
    ├── pyproject.toml
    ├── src/
    └── test/
```

## Working on a project

Go into the project folder and follow its README. For the Python projects that use [uv](https://docs.astral.sh/uv/):

```bash
cd File_Format_Changer
uv sync          # install dependencies
uv run pytest    # run tests
```

## Adding a new project

1. Create a new folder at the repo root, e.g. `My_New_Project/`.
2. Give it its own `README.md`, dependency file, and tests.
3. Add a row for it to the **Projects** table above.
