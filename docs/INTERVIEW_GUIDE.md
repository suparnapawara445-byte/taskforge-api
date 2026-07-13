# TaskForge Interview Guide

## One-minute explanation

"TaskForge is a REST API for managing personal projects and tasks. I
built it with FastAPI and SQLite. It supports user registration, JWT
authentication, authorization, project and task CRUD operations,
filtering, dashboard statistics, automated tests, Docker, and a GitHub
Actions pipeline."

## Architecture

- `main.py`: creates the FastAPI application and connects routers.
- `database.py`: creates SQLite connections and tables.
- `security.py`: hashes passwords and creates JWT access tokens.
- `dependencies.py`: supplies database connections and authenticated users.
- `schemas.py`: validates API request and response data.
- `routes/`: separates authentication, projects, tasks, and dashboard logic.
- `tests/`: checks the most important user workflows and security boundaries.

## Important decisions to explain

1. Passwords are never stored as plain text.
2. Every project and task has an owner.
3. Queries include the current user's ID to prevent data leakage.
4. Deleting a project also deletes its tasks using database foreign keys.
5. Tests use a temporary database, so they do not damage real data.
6. GitHub Actions runs quality checks and tests after every push.

## Questions an interviewer may ask

### Why FastAPI?

It provides type-based validation, automatic OpenAPI documentation, a
clean dependency system, and good performance.

### Why return 404 instead of 403 for another user's project?

Returning 404 avoids confirming that a private resource exists.

### What would you change for production?

Use PostgreSQL, a secrets manager, HTTPS, secure deployment settings,
migrations, rate limiting, structured logging, refresh tokens, and
monitoring.

### What was difficult?

Good answers include authentication, ownership rules, database
consistency, test isolation, or designing clean route boundaries.
Explain the exact bug you met and how you solved it.

## Do not say

Do not claim you wrote every line without help. Say you used AI and
documentation as development tools, then verified, tested, modified,
and learned the implementation yourself.
