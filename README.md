# Piazza API

A RESTful discussion platform backend developed using FastAPI for the Advanced Cloud Computing MSc coursework.

## Technologies

- Python 3.14
- FastAPI
- Pydantic
- SQLAlchemy
- SQLite
- JWT authentication
- pytest
- Docker and Kubernetes (planned)

## Project setup

Create a Python virtual environment:

```bash
python3 -m venv .venv
```

Activate the environment on macOS:

```bash
source .venv/bin/activate
```

Install the project dependencies:

```bash
python -m pip install -r requirements.txt
```

## Running the application

Start the FastAPI development server:

```bash
python -m uvicorn app.main:app --reload
```

Open the API documentation:

http://127.0.0.1:8000/docs

Check the health endpoint:

http://127.0.0.1:8000/health

## Planned functionality

- User registration and JWT authentication
- Post creation and topic browsing
- Likes, dislikes and comments
- Post expiry and activity ranking
- Persistent SQLite storage
- Automated unit and API tests
- Docker containerisation
- Google Kubernetes Engine deployment

## Development

The project is being developed incrementally across five coursework milestones.

Development decisions and progress are recorded in `development-log.md`.

## Testing

Automated tests will be implemented during Milestone 3 and run using:

```bash
python -m pytest
```

## Deployment

Docker and Google Kubernetes Engine deployment instructions will be added during Milestones 4 and 5.

