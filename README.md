
# Movie API

## Project Overview
People often forget which movies they have watched or still want to watch.
This REST API stores a personal movie list so users can add, view, update
and remove movies.

## Architecture Diagram
```
Client (Browser / Swagger UI)
        |  HTTP request / JSON response
        v
API Server (FastAPI)
        |  SQL queries
        v
Database (SQLite: movies.db)
```

## Setup Instructions (Windows)
You need Python and Git installed.

```
git clone https://github.com/khenlestherb-max/movie-api-cicd.git
cd movie-api-cicd
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
fastapi dev main.py
```

Open http://127.0.0.1:8000/docs to view and try the API.

## Running the Tests
```
python -m pytest -v
```

## API Design Choices
- **Versioning:** `/api/v1` allows future versions without breaking old clients.
- **Plural resource name:** `/movies` represents the collection, and
  `/movies/{movie_id}` represents one movie.
- **HTTP methods:** POST creates, GET reads, PUT replaces, DELETE removes.
  URLs contain no action words.
- **Status codes:** 200 success, 201 created, 400 invalid input, 404 not found.
- **SQLite:** file-based, so no database server is needed.

## Project Structure
- `main.py` - endpoints, validation and error handling
- `database.py` - database connection and table setup
- `test_main.py` - unit tests
- `test_integration.py` - integration test against a running server
- `Dockerfile` - builds the deployable image
- `.github/workflows/ci-cd.yml` - CI/CD pipeline
- `requirements.txt` - dependencies
## CI/CD Pipeline
- **CI/CD platform:** GitHub Actions
- **Deployment target:** Render (runs the Docker image stored in GitHub Container Registry)

**Steps:** Push to `main` -> Build Docker image -> Run unit and integration tests
-> Push image -> Deploy to Render -> Health check

- Pushes to `feature/*` branches are built and tested, but not deployed.
- If the build or any test fails, the pipeline stops.
- Only the `main` branch is deployed.

**Trigger manually:** GitHub repository > Actions > CI/CD > Run workflow > choose
`main` > Run workflow.

**Settings needed** (Settings > Secrets and variables > Actions):
- Secret `RENDER_DEPLOY_HOOK`: the deploy hook URL from Render
- Variable `RENDER_URL`: the service address, such as `https://name.onrender.com`

**Note:** on Render's free plan the SQLite data is erased on each redeploy or restart.
