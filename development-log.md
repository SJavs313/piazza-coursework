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

### Supporting tools and materials
- Birkbeck Advanced Cloud Computing teaching materials and Piazza assignment specification.

### Related Git commit
 -  fffec54 Initialise Piazza FastAPI project structure and documentation
 - Pushed to GitHub.





## Milestone 2 — Data models, authentication and Piazza functionality

**Dates:** 1 December - 10 December 2026

### Work completed - Data models
- created `database.py` to configure `SQLite` database engine and `SQLAlchemy` session management.
- Successful database connection verification.
- Created conceptual ER Model for database design establishing entities and attributes.
- Identified entity relationships and established primary and foreign keys.
- Designed juntion tables.
- Created `models.py` to represent six models: `User`, `Topic`, `Post`, `PostTopic`, `Reaction`, `Comment`.
- Implemented primary keys, foriegn keys, composite keys, unique constraints and check constraints.
- Created `seed.py` to pre-populate topic table with 4 fields: `Politics, Health, Sport and Tech`.
- Prevented duplicate topic records and verified that repeated seeding was idempotent.
- Updated `database.py` to enable `SQLite` foreign key enforcement.
- Verified that invalid foreign references were rejected.
- Successfully committed and pushed to GitHub.
- Renamed the `message` attribute to `body` in the Post and Comment SQLAlchemy models.
- Created a backup of the existing SQLite database before modifying its structure.
- Renamed both database columns using ALTER TABLE within a single transaction.
- Updated the logical database schema design.


### Design decisions - Database

- Used a relational database design to maintain structured relationships between users, posts, topics, reactions and comments.
- Used integer primary keys to uniquely identify database records.
- Implemented a `PostTopic` junction table to allow posts to belong to multiple topics.
- Used a composite primary key in the `Reaction` model to restrict each user to one reaction per post.
- Used database constraints to maintain data integrity.
- Decided to derive post status from its expiry timestamp rather than store a separate status field.
- Decided to calculate like and dislike counts from reaction records rather than store redundant count fields.
- Used a separate `seed.py` script to initialise the database and populate predefined topics.
- Used explicit SQLAlchemy queries and foreign keys to manage database relationships.
- Renamed the attributes to align with the coursework API contract, which uses `body` for post and comment requests.
- Maintained consistent field names across the database models and planned API schemas to avoid unnecessary field mapping.

### Problems and solutions - Database

- SQLite does not enforce foreign key constraints by default. Resolved this by enabling `PRAGMA foreign_keys = ON` for database connections through SQLAlchemy.
- Prevented duplicate topic records by checking whether each topic already existed before inserting it.
- Verified database integrity by attempting to insert an invalid foreign key reference.

 ### Related Git commits - Database

- 0dfe866 - SQLite database configuration and SQLAlchemy session management.
- 919e474 - Implementation of six SQLAlchemy database models.
- 3fe6ed5 - Database initialisation, topic seeding and foreign key enforcement.



### Work completed - Authentication
- Created `schemas.py` to define Pydantic request and response schemas for user registration and login, including email, name and password validation.
- Created `security.py` to implement password hashing, password verification, JWT generation and bearer token authentication.
- Configured the JWT signing secret using an environment variable to prevent hardcoding sensitive information.
- Configured JWT tokens with a 30-minute expiry period.
- Conducted preliminary password hashing and JWT generation checks.
- Created the `routers` directory with `__init__.py` and `auth.py`.
- Implemented user registration and login endpoints.
- Implemented duplicate email and invalid credential rejection.
- Created `application.py` and implemented the `create_app()` application factory.
- Updated `main.py` to initialise the application using the application factory.
- Verified successful application startup and Swagger documentation.
- Conducted preliminary authentication testing using Postman.
- Successfully committed and pushed the authentication implementation to GitHub.
- Captured screenshot evidence of the preliminary authentication tests.

### Design decisions - Authentication

- Used Pydantic schemas to validate incoming requests and define API responses.
- Used Argon2 password hashing through `pwdlib` to prevent plaintext password storage.
- Used JWT bearer authentication to support authenticated access to Piazza endpoints.
- Configured a 30-minute JWT expiry period to limit token validity.
- Stored the JWT signing secret in an environment variable rather than hardcoding it in the source code.
- created `application.py` to support isolated automated testing.
- Separated authentication routes from the main application to improve modularity and maintainability.

### Problems and solutions - Authentication
- Encountered a module import error when restructuring the application. Resolved this by using the correct package import: `from app.application import create_app`.
- Implemented duplicate email handling to prevent multiple accounts from registering with the same email address.
- Implemented Pydantic validation to reject invalid email addresses and passwords that did not meet the minimum length requirement.


### Related Git commit - Authentication

- 9068087 - User registration, login, JWT authentication and application factory.


### Work completed - Piazza Functionality
- Implemented authenticated post creation using FastAPI and SQLAlchemy.
- Created Pydantic schemas for request validation and response formatting.
- Implemented JWT-based author identification, UTC timestamps and multiple topic associations.
- Successfully tested post creation, missing authentication, invalid topics and invalid expiry timestamps using Postman.
- Verified database storage and topic associations, confirming that rejected requests created no additional records.
- Implemented authenticated post retrieval by ID.
- Introduced a reusable function for constructing post responses.
- Implemented a controllable UTC clock and dynamic post status calculation.
- Implemented optional topic and status filtering using SQLAlchemy queries.
- Successfully tested post retrieval, combined filtering, empty results and invalid filter values using Postman.

- Implemented authenticated like and dislike reactions.
- Implemented idempotent reactions and switching between likes and dislikes.
- Added restrictions preventing users from reacting to their own posts and expired posts.
- Successfully completed seven manual reaction tests using Postman, including reaction switching, duplicate prevention and invalid request rejection.

- Implemented authenticated comment creation using FastAPI and SQLAlchemy.
- Implemented validation to reject empty and whitespace-only comments.
- Added restrictions preventing comments on expired and nonexistent posts.
- Successfully tested comment creation, multiple comments, commenting on own posts, comment retrieval and invalid request rejection using Postman.

- Implemented a separate topics router for topic-specific endpoints.
- Implemented authenticated retrieval of the most-active live post within a requested topic.
- Implemented ranking based on combined likes and dislikes, newest creation timestamp and lowest post identifier.
- Reused the existing post response function to avoid code duplication.
- Successfully completed four manual tests using Postman, including most-active post retrieval, empty results, invalid topic rejection and missing authentication rejection.

- Completed the implementation of all planned Piazza application endpoints.


### Design decisions - Piazza Functionality
- Created a separate topics router to maintain consistency between API resource prefixes and router responsibilities.
- Used Python's built-in max() function with a tuple-based ranking key to implement the required ranking criteria without engaging with complex SQL queries.



### Problems and solutions - Piazza Functionality
- Encountered an application startup error because the CommentCreate schema was unavailable during application reload. Resolved the issue by ensuring the updated schema was saved.



### Related Git commits - Piazza Functionality

- db746a6 - Refactored post and comment body fields.
- 249637c - Authenticated post creation with topics and input validation.
- 24ac9f5 - Post retrieval, UTC expiry calculation and topic and status filtering.
- d2303a7 - Authenticated reactions, validation and reaction switching.
- 10042ee - Authenticated comment creation, validation and expiry restrictions.
- 0280254 - Completed Milestone 2 - Piazza application functionality and most-active post ranking.




## Milestone 3 — Automated testing

**Dates:** 10 December - 11 December 2026

### Work completed

- Created the tests directory containing `conftest.py`, `test_rules.py` and `test_api.py`.
- Implemented pytest fixtures to provide isolated temporary SQLite databases.
- Implemented unit tests for post expiry boundaries, reaction transitions and post ranking.
- Implemented API integration tests using FastAPI TestClient.
- Implemented automated coverage of all 20 required Piazza scenarios (TC01–TC20).
- Implemented additional tests for duplicate registration, incorrect login credentials, invalid and expired tokens, invalid input and missing resources.
- Tested repeated and switched reactions, empty comments, multiple-topic posts and empty ranking results.
- Verified that expired posts reject new reactions and comments while remaining readable.
- Implemented a database persistence test to verify that stored data survives closing and reopening the application.
- Successfully executed 13 unit tests and 16 API integration tests.
- Successfully executed the complete test suite using `python -m pytest -v`.
- All 29 tests passed with no failures or skipped tests.
- Captured screenshot evidence of the automated testing results.
- Saved the complete pytest output in `pytest-results.txt`.
- Created `test-matrix.xlsx` to map testing requirements to individual test names and results.
- Updated `README.md` with test execution instructions, coverage and results.

### Design decisions

- Used pytest fixtures and temporary SQLite database files to prevent tests from modifying the development database.
- Used the existing application factory to create isolated application instances for testing.
- Used monkeypatch to control the application clock and test expiry without waiting for posts to expire.
- Used parameterised unit tests to cover expiry boundaries and reaction transitions.
- Used helper functions to register users, authenticate users and create posts to reduce code duplication.
- Grouped related Piazza scenarios within a single integration test to verify the required sequence of interactions.
- Used two application instances connected to the same temporary database to verify data persistence.
- Used Microsoft Excel to create the test matrix.

### Problems and solutions

- Encountered incorrect expected status codes when testing invalid login credentials. Corrected the assertions to expect HTTP 401.
- Corrected an import error relating to the security module.
- Identified and corrected duplicate test function names to ensure that pytest discovered both tests.
- Encountered a Starlette deprecation warning relating to httpx. All tests passed despite the warning, and the existing pinned dependencies were retained.

### Supporting tools and materials

- Birkbeck Advanced Cloud Computing Week 3 testing activity.
- Week 4 authentication teaching materials.


### Related Git commits

- ecf4bbc - Isolated test fixtures and unit tests for expiry, reaction transitions and post ranking.
- da464c0 - Completed Milestone 3 - Automated testing, test matrix and testing documentation.



## Milestone 4 — Docker containerisation and GCP VM deployment

**Date:** 11 December 2026

### Work completed

- Updated `database.py` to support a configurable database location.
- Created the Dockerfile, `.dockerignore` and `.env.example`.
- Re-executed the automated test suite with all 29 tests passing.
- Built and deployed the Piazza Docker image on the existing GCP VM lab-5.
- Published and pulled version 1 of the image using Docker Hub.
- Verified application health and external API access.
- Successfully replaced the container and retrieved the original stored post.
- Captured deployment evidence and updated `README.md`.
- Logged out of Docker Hub and stopped the container.

### Design decisions

- Used Python 3.14 slim to maintain consistency with the development environment.
- Used environment variables to configure the database location and JWT secret.
- Used a named volume mounted at `/data` for persistent SQLite storage.
- Configured database initialisation and topic seeding before application startup.
- Used explicit image version tags to identify deployed versions.

### Problems and solutions

- Encountered non-blocking Docker build and credential storage warnings. The deployment completed successfully, and Docker Hub credentials were removed through logout.


### Deployment results

- Docker Hub image: `sjaved786/piazza-api:1`
- Digest: `sha256:44c160afa0dee6532ccbca7c109c524aa4ed302b052f9961359b1ae876085c95`
- Original container ID: `349c5df96c9b`
- Replacement container ID: `ea73a2a3e3f8`
- Named volume: `piazza-data`
- Database location: `/data/piazza.db`

Successfully retrieved post ID 1 with identical response body values before and after container replacement, confirming database persistence.

### Supporting tools and materials

- Birkbeck Advanced Cloud Computing Week 6 Docker teaching materials.

### Related Git commits

- bfb2a82 - Docker packaging, database location and runtime environment configuration.
- 0fe5759 - Completed Milestone 4 - Docker containerisation, GCP VM deployment and persistence verification.




## Milestone 5 - Google Kubernetes Engine (GKE) deployment

**Date** 12 December 2026

### Work Completed

- Created the relevant k8 configuration files (Deployment.yaml, service.yaml and pvc.yaml).
- Created GKE cluster with one worker node.
- Configured the JWT signing secret using a Kubernetes Secret.
- Deployed version 1 and verified external API access.
- Verified automatic Pod replacement and database persistence.
- Successfully deployed version 2 and verified existing data retrieval and new database writes.
- Removed GKE resources after collecting deployment evidence.
- Completed regression testing and updated the README.

### Design decisions

- Used exisiting lab-5 VM.
- Used one API replica and the Recreate strategy for SQLite compatibility.
- Used a LoadBalancer Service for external API access.
- Configured non-root execution and fsGroup permissions for version 2.

### Problems encountered and solutions

- Version 1 was incompatible with the initial non-root security configuration. Non-root enforcement was temporarily removed.
- Version 2 introduced a non-root user and fsGroup permissions to enable persistent database access.
- Runtime inspection confirmed a non-root user ID.

### Results

- Successful external API access and authenticated post creation.
- Original post retained after Pod replacement and version update.
- Successful database writes using version 2.
- All 29 automated tests passed.
- GKE cluster and associated resources successfully removed.

### Supporting tools and materials

- Week 5 Linux and security teaching material.
- Week 6 Docker and persistent storage practicals.
- Week 7 Kubernetes practicals.
- ChatGPT technical explanations of issues and debugging support.

### Related commits

- 9ca89dc - Kubernetes configuration.
- d932468 - Version 1 container compatibility.
- 20ed2d8 - Version 2 non-root execution and persistent volume permissions.
