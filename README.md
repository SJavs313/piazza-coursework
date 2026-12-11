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

`python3 -m venv .venv`

Activate the environment on macOS:

`source .venv/bin/activate`

Install the project dependencies:

`python -m pip install -r requirements.txt`

Configure the JWT signing secret using the JWT_SECRET environment variable. The secret must contain at least 32 characters.

Initialise the database and populate the predefined topics:

`python -m app.seed`

## Running the application

Start the FastAPI development server:

`python -m uvicorn app.main:app --reload`

Open the API documentation:

http://127.0.0.1:8000/docs

Check the health endpoint:

http://127.0.0.1:8000/health

## Implemented functionality

- User registration and JWT authentication
- Authenticated post creation and topic browsing
- Posts associated with multiple topics
- Likes, dislikes and comments
- Post expiry and activity ranking
- Live and expired post filtering
- Persistent SQLite storage
- Automated unit and API integration tests

User registration requires a name, email address and password.

## Development

The project is being developed incrementally across five coursework milestones.

- Milestone 1: Project initialisation - Complete
- Milestone 2: Application functionality - Complete
- Milestone 3: Automated testing - Complete
- Milestone 4: Docker containerisation - Planned
- Milestone 5: Google Kubernetes Engine deployment - Planned

Development decisions and progress are recorded in [development-log.md](development-log.md).

## Automated testing

The application uses pytest for unit testing and API integration testing through FastAPI TestClient.

### Running the tests

Activate the virtual environment and run the following command from the project root:

`python -m pytest -v`

The tests run locally without requiring cloud access, cloud credentials or a deployed service.

### Test coverage

- Post expiry boundaries
- Reaction creation, repetition and switching
- Post ranking and tie-breaking rules
- Required Piazza scenarios TC01–TC20
- Authentication and input validation
- Missing resources
- Multiple-topic posts
- Empty ranking results
- Database persistence across application instances

### Test isolation and controlled time

Pytest fixtures provide an isolated temporary SQLite database for each API test. The monkeypatch fixture controls the application clock, allowing expiry behaviour to be tested without waiting for posts to expire.

### Test results

- Test execution date: 11 Decembner 2026.

- Test types: Unit tests and API integration tests.

- Testing included 13 unit tests and 16 API integration tests.

- A total of 29 tests passed with none failed or skipped.

### Testing evidence

[Automated testing matrix](test-matrix.xlsx)

[Pytest execution results](pytest-results.txt)


## Deployment

Docker and Google Kubernetes Engine deployment instructions will be added during Milestones 4 and 5.
