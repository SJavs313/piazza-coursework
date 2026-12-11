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
- Docker
- Kubernetes (planned)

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
- Milestone 4: Docker containerisation - Complete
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

- Test execution date: 11 December 2026.

- Test types: Unit tests and API integration tests.

- Testing included 13 unit tests and 16 API integration tests.

- A total of 29 tests passed with none failed or skipped.

### Testing evidence

[Automated testing matrix](test-matrix.xlsx)

[Pytest execution results](pytest-results.txt)


## Deployment

### Docker containerisation

The application is packaged using Docker and was deployed and tested on a Google Cloud VM.

### Configuration

Create the runtime configuration file from the example provided:

`cp -i .env.example .env`


Configure the following environment variables in the .env file:

- `DATABASE_URL=sqlite:////data/piazza.db`

- `JWT_SECRET=your-private-secret`

Replace th JWT secret placeholder with the acutal privata signing secret (must contain at least 32 characters).

The .env file and SQLite database files are excluded from Git and the Docker image.



### Building and running the image

Build the Docker image from the project root:

`docker build -t piazza-api:1 .`

Create a named volume for persistent database storage:

`docker volume create piazza-data`

Run the container:

`docker run -d --name piazza-api -p 80:8000 --env-file .env --mount type=volume,source=piazza-data,target=/data piazza-api:1`

Check the container status:

`docker ps -a`

Check the application logs:

`docker logs piazza-api`

Verify the health endpoint:

`curl -i http://127.0.0.1/health`

Access the API documentation through the VM's external IP address using http://YOUR_VM_EXTERNAL_IP/docs.

### Docker Hub

The application image is published to a public Docker Hub repository:

[Docker Hub - Piazza API](https://hub.docker.com/r/sjaved786/piazza-api)

Image reference: sjaved786/piazza-api:1

Image digest: sha256:44c160afa0dee6532ccbca7c109c524aa4ed302b052f9961359b1ae876085c95

Pull the published image:

`docker pull sjaved786/piazza-api:1`

Stop and remove the existing container:

`docker stop piazza-api`

`docker rm piazza-api`

Create a replacement container using the published image and the same named volume:

`docker run -d --name piazza-api -p 80:8000 --env-file .env --mount type=volume,source=piazza-data,target=/data sjaved786/piazza-api:1`

### Deployment verification

The Docker deployment was successfully verified on 11 December 2026 using the GCP VM lab-5.

- Successful image build, publication and retrieval from Docker Hub.

- Successful health checks and external API access.

- Authenticated post creation and retrieval.

- Successful container replacement using the published image.

- Retrieval of the same stored post after container replacement.

The SQLite database persists independently of the container through the piazza-data named volume mounted at /data.

### Google Kubernetes Engine

Kubernetes deployment instructions will be added during Milestone 5.