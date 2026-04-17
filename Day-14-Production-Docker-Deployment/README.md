# Day 14: Production, Docker, And Deployment

## What You Will Learn

- How to shape a FastAPI service for production
- How to containerize the application with Docker
- How to separate liveness and readiness health checks
- How to think about deployment targets (AWS, GCP, Azure)

## Concepts

- Environment-based settings
- Startup and shutdown lifecycle with `lifespan` context manager
- Dockerfile best practices
- Docker Compose for local environments
- Health check patterns for Kubernetes/orchestrators
- CI/CD verification

## Why This Matters In GenAI

An AI app is only useful if it can be deployed, monitored, and maintained. Production readiness means health checks, configuration discipline, repeatable builds, and a safe deployment path.

## Code Walkthrough

### `main.py` — Production Patterns

```python
class Settings(BaseSettings):
    app_env: str = "development"
    app_version: str = "1.0.0"
    service_name: str = "genai-production-api"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
state = {"ready": False}

@asynccontextmanager
async def lifespan(_: FastAPI):
    # Startup checks — verify DB, cache, and provider connectivity
    state["ready"] = True
    yield
    state["ready"] = False

app = FastAPI(title="Day 14 - Production and Deployment", lifespan=lifespan)
```

The `lifespan` context manager handles startup and shutdown:
- On startup: set `state["ready"] = True` after any initialization
- On shutdown: set `state["ready"] = False` for a graceful stop

### Health Check Endpoints

```python
@app.get("/health/liveness")
async def liveness() -> dict[str, str]:
    return {"status": "alive"}

@app.get("/health/readiness")
async def readiness() -> dict[str, bool]:
    return {"ready": state["ready"]}

@app.get("/version", response_model=VersionResponse)
async def version() -> VersionResponse:
    return VersionResponse(
        service_name=settings.service_name,
        environment=settings.app_env,
        version=settings.app_version,
    )
```

- **Liveness** (`/health/liveness`) — "Is the process running?" Called frequently; return 200 if alive, else the pod is restarted
- **Readiness** (`/health/readiness`) — "Is the service ready to serve traffic?" Returns 503 if initializing or failing dependencies
- **Version** — diagnostic endpoint so ops can confirm which version is deployed

---

## API Endpoints

### `GET /health/liveness`

**What it does:** Simple liveness check. Always returns 200 if the process is running.

**Response:**
```json
{ "status": "alive" }
```

**Use case:** Kubernetes liveness probes restart the container if this returns non-200 repeatedly.

---

### `GET /health/readiness`

**What it does:** Returns whether the service is ready to handle requests. Returns 503 if startup is not complete.

**Response (ready):**
```json
{ "ready": true }
```

**Response (not ready):**
```json
{ "ready": false }
```

HTTP status: 503 if `false`, 200 if `true`

**Use case:** Kubernetes readiness probes remove the pod from load balancing if this returns false.

---

### `GET /version`

**What it does:** Returns deployment metadata (service name, environment, version).

**Response:**
```json
{
  "service_name": "genai-production-api",
  "environment": "production",
  "version": "1.0.0"
}
```

---

## Files

- `main.py` — production-ready FastAPI app
- `Dockerfile` — container build recipe
- `docker-compose.yml` — local multi-container setup
- `.env.example` — template for environment variables

## Run It Locally

```bash
cd Day-14-Production-Docker-Deployment
uvicorn main:app --reload
```

## Build The Container

From the repository root:

```bash
docker build -f Day-14-Production-Docker-Deployment/Dockerfile .
```

## Run With Docker Compose

```bash
cd Day-14-Production-Docker-Deployment
docker-compose up
```

## Deployment Targets

### AWS

- **ECS/Fargate** — managed containers, easy secrets integration
- **App Runner** — simplified one-click deployment
- **EKS** — Kubernetes if you need multi-region or complex orchestration

### GCP

- **Cloud Run** — serverless containers, auto-scaling, pay-per-use
- **GKE** — Kubernetes with Google infrastructure

### Azure

- **Container Apps** — serverless containers
- **AKS** — Kubernetes on Azure

### General Principles

For GenAI workloads, pick a deployment target that:
- Handles autoscaling (traffic spikes are common)
- Manages secrets securely (API keys for model providers)
- Allows outbound network access (to LLM APIs, vector stores)
- Supports health checks and graceful shutdown
- Integrates with your monitoring and logging (CloudWatch, Datadog, etc.)

## Environment Variables

Set these at deployment time:

```bash
APP_ENV=production
APP_VERSION=1.0.0
SERVICE_NAME=genai-api-prod
```

## Testing in Production

```bash
# Check health
curl https://your-deployed-service/health/liveness
curl https://your-deployed-service/health/readiness

# Check version
curl https://your-deployed-service/version
```

## Bonus

Add a `/metrics` endpoint that exports Prometheus metrics for CPU, memory, and request latency.
