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
- Kubernetes
- Google Cloud Platform (GCP)

## Project setup

Create a Python virtual environment:

`python3 -m venv .venv`

Activate the environment on macOS:

`source .venv/bin/activate`

Install the project dependencies:

`python -m pip install -r requirements.txt`

Configure the JWT signing secret using the JWT_SECRET environment variable. The secret must contain at least 32 characters.

`export JWT_SECRET="$(openssl rand -hex 32)"`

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

The project was developed incrementally across five coursework milestones.

- Milestone 1: Project initialisation - Complete
- Milestone 2: Application functionality - Complete
- Milestone 3: Automated testing - Complete
- Milestone 4: Docker containerisation - Complete
- Milestone 5: Google Kubernetes Engine deployment - Complete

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

- Final regression testing: 12 December 2026.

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

Replace the JWT secret placeholder with the actual private signing secret (must contain at least 32 characters).

The .env file and SQLite database files are excluded from Git and the Docker image.



### Building and running the image

(To reproduce tthe original version1 Docker deployment - also see corresponding commit `git checkout d932468`)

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

#### version 1

The application image is published to a public Docker Hub repository:

[Docker Hub - Piazza API](https://hub.docker.com/r/sjaved786/piazza-api)

Image reference: sjaved786/piazza-api:1

Image digest: sha256:44c160afa0dee6532ccbca7c109c524aa4ed302b052f9961359b1ae876085c95

#### version 2

Image reference: `sjaved786/piazza-api:2`

Image digest: `sha256:0062fbf59d9c109e0dbc3ebd7a7e5c23e48280b02139d8e8039df68e57dfa9f4`

Version 1 was used for the initial Docker and Kubernetes deployments. Version 2 introduced a visible API version change and non-root execution.


#### Container replacement using version 1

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

Return to the latest project version:

`git checkout main`


### Google Kubernetes Engine

The app was deployed and tested on GKE on 12 Dec 2026.

#### Kubernetes configuration

The Kubernetes configuration files are located in the k8s directory:

- deployment.yaml - manages the app pod,
- service.yaml - provides external API access via a LoadBalancer.
- pcv,yaml - provides persistant storage for the SQLite database.

The Deployment uses one API replica and the Recreate strategy with persistent volume claim (PVC).

#### Cluster configuration

Create a GKE Standard cluster with one worker node using Google Cloud Console.

Connect to the cluster through Google Cloud Shell:

`gcloud container clusters get-credentials YOUR_CLUSTER_NAME --zone YOUR_ZONE --project YOUR_PROJECT_ID`

Verify the Kubernetes context:

`kubectl config current-context`

Clone the project repository:

`git clone https://github.com/SJavs313/piazza-coursework.git`

`cd piazza-coursework`


#### Application configuration

Create the Kubernetes Secret containing the JWT signing secret:

`kubectl create secret generic piazza-secret --from-literal=JWT_SECRET="$(openssl rand -hex 32)"`

Retain the same Secret during pod replacement and app updates.



#### Deploying the application

To reproduce the original version 1 deployment:

`git checkout d932468`

Apply the Kubernetes configuration:

`kubectl apply -f k8s/`

Check the Deployment rollout:

`kubectl rollout status deployment/piazza-api --timeout=10m`

Check the Pod:

`kubectl get pods -l app=piazza-api`

Check the persistent storage:

`kubectl get pvc`

Retrieve the external Service address:

`kubectl get service piazza-api`

Verify external API access:

`curl -i http://YOUR_EXTERNAL_IP/health`

Access the API using:

http://YOUR_EXTERNAL_IP/docs

Register and authenticate a user through Swagger UI.

Use the access token to authorize the user.

Create a new post and retreive it using the post ID.



#### Pod replacement

Identify the existing application Pod:

`kubectl get pods -l app=piazza-api -o wide`

Delete the application Pod:

`kubectl delete pod YOUR_POD_NAME --wait=false`

Observe the replacement Pod:

`kubectl get pods -l app=piazza-api --watch`

Press Ctrl+C once the replacement Pod is ready.

The Deployment automatically creates a replacement Pod while retaining the Service and persistent storage.

Retrieve the original post through Swagger UI to verify database persistence.



#### Version update

Return to laatest version (version 2):

`git checkout main`

`kubectl apply -f k8s/`

`kubectl rollout status deployment/piazza-api --timeout=10m`

`kubectl get pods -l app=piazza-api`

Verify API version 2.0.0 and retrieve the previously stored post through Swagger UI.


#### Cloud resource cleanup

`kubectl delete service piazza-api --wait=true --timeout=10m`

`kubectl delete deployment piazza-api`

`kubectl delete pvc piazza-pvc`

`kubectl delete secret piazza-secret`

Delete the GKE cluster through Google Cloud Console and stop the VM.