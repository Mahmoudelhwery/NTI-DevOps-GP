# Deployment Guide - NTI DevOps Graduation Project

## Task 1: Containerize the App and CI Automation

### 1. Architecture and Engineering Decisions
- Gunicorn workers: gunicorn --bind 0.0.0.0:3000 --workers 3 --threads 2 --timeout 30 app:app balances concurrent I/O requests with low memory usage on small instances.
- Health checks: ALB and container HEALTHCHECK use GET /healthz so a brief database hiccup does not mark all app instances unhealthy at once; monitoring uses GET /db-check to verify database connectivity.
- Docker best practices: Multi-stage build with python:3.12-slim, non-root user (appuser), dependency caching before copying app code, and runtime environment variables with no secrets in Git or the image.

### 2. Run Locally
- Copy .env.example to .env and configure DB variables.
- Run: docker compose up -d --build
- Verify: curl -i http://localhost:3000/healthz and curl -i http://localhost:3000/db-check

### 3. Verification Evidence
- /healthz returns 200 OK and /db-check returns 200 OK when PostgreSQL is running.
- Stopping the db container makes /db-check return 500 while /healthz stays 200; starting db again restores 200 on /db-check without restarting the app container.
- Data inserted into PostgreSQL persists across container restarts via the named volume.
