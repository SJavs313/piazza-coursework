# Piazza Development Log

## Milestone 1 — Initial Project Setup

**Date:** 16 November 2026

### Work completed
- Created the `piazza-coursework` project directory using VS Code.
- Initialised a Git repository with the `main` branch.
- Created a Python 3.14.8 virtual environment.
- Created `requirements.txt` with pinned dependencies.
- Installed dependencies and verified them using `pip check`.
- Created the initial FastAPI application.
- Implemented and successfully tested the `/health` endpoint.
- Created `.gitignore` to exclude virtual environments, generated files, local databases and secrets.
- Created the initial `README.md`.

### Design decisions
- Selected FastAPI to implement the REST API.
- Selected SQLAlchemy and SQLite for database persistence.
- Organised the application inside an `app` directory to separate application code from tests.
- Chose to develop the application incrementally across the five coursework milestones.

### Problems and solutions
- No significant setup problems encountered.
- Confirmed that the HTTP 404 response for `/` is expected because no root endpoint has been implemented.

### Sources and assistance
- Birkbeck Advanced Cloud Computing teaching materials and Piazza assignment specification.

### Related Git commit
To be added after the initial commit is created and pushed.
