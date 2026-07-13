# TaskForge API

A production-style REST API for managing projects and tasks. This
repository is designed as a serious software-engineering portfolio
project rather than a basic tutorial application.

## Features

- User registration and secure password hashing
- JWT bearer authentication
- User-owned projects and tasks
- CRUD operations with validation
- Filtering, pagination, and dashboard statistics
- Authorization tests preventing cross-user data access
- Interactive OpenAPI documentation
- Docker and Docker Compose
- Ruff code-quality checks
- Pytest test suite
- GitHub Actions continuous integration

## Technology

- Python 3.12
- FastAPI
- Pydantic
- SQLite
- PyJWT
- Pytest
- Docker
- GitHub Actions

## Project structure

```text
taskforge-api/
├── .github/workflows/tests.yml
├── app/
│   ├── routes/
│   ├── config.py
│   ├── database.py
│   ├── dependencies.py
│   ├── main.py
│   ├── schemas.py
│   └── security.py
├── docs/INTERVIEW_GUIDE.md
├── tests/
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── ROADMAP.md
```

## Run on Windows

Open PowerShell inside the project folder:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
fastapi dev app/main.py
```

Open:

- API documentation: `http://127.0.0.1:8000/docs`
- Health check: `http://127.0.0.1:8000/health`

You can also run:

```powershell
.\run.ps1
```

## Run tests

```powershell
pytest -q
ruff check .
```

## Run with Docker

```bash
docker compose up --build
```

## Try the API

1. Open `/docs`.
2. Use `POST /auth/register`.
3. Click **Authorize** and log in using your username and password.
4. Create a project.
5. Add tasks to the project.
6. Open `/dashboard/stats`.

## Security notes

The project uses PBKDF2-HMAC-SHA256 with a unique random salt for each
password and signed JWT access tokens. The included secret is for local
development only. Set a strong `SECRET_KEY` before deployment.

## Current limitations

SQLite is excellent for local development but PostgreSQL is a better
choice for a multi-server production deployment. Team collaboration,
refresh tokens, migrations, and a frontend are planned in the roadmap.

## Author

**Suparna Pawara**

HND Computing student and aspiring software engineer building practical
Python applications and automation systems.

## License

MIT
