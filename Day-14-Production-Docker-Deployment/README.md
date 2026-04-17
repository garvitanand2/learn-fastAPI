# Day 14: Production, Docker, Deployment, And CI/CD

## What You Will Learn

- How to shape a FastAPI service for production
- How to containerize the application with Docker
- How to separate liveness and readiness health checks
- How to think about deployment targets such as AWS, GCP, and Azure

## Concepts

- Environment-based settings
- Startup and shutdown lifecycle
- Dockerfile basics
- Docker Compose for local environments
- CI/CD verification

## Why This Matters In GenAI

An AI app is only useful if it can be deployed, monitored, and maintained. Production readiness means health checks, configuration discipline, repeatable builds, and a safe deployment path.

## Run It Locally

```bash
cd Day-14-Production-Docker-Deployment
uvicorn main:app --reload
```

## Build The Container

Run this command from the repository root:

```bash
docker build -f Day-14-Production-Docker-Deployment/Dockerfile .
```

## Deployment Notes

- AWS: ECS/Fargate, App Runner, or EKS
- GCP: Cloud Run or GKE
- Azure: Container Apps or AKS

For GenAI workloads, pick a deployment target that handles autoscaling, environment secrets, and outbound network access to model providers or vector stores.

## Files

- `main.py`: production-minded FastAPI app
- `Dockerfile`: container build recipe
- `docker-compose.yml`: local container run
- `.env.example`: example environment variables
- `assignment.md`: practice tasks

