# fastapi-gcp-firestore Implementation Plan

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Build a greenfield sample service that showcases FastAPI + Python + Google Cloud Firestore + Cloud Run, with simple Terraform-based deployment infrastructure and an API that generates random UUIDs, stores them in Firestore, and reads them back.

**Architecture:** Use a small FastAPI service with explicit dependency boundaries: settings, Firestore repository, and API router. Keep Cloud Run deployment simple with one container and one Firestore database in native mode. Use Terraform for reproducible infra and a Dockerfile for Cloud Run packaging. Design the app for 50 RPS by using stateless handlers, async-friendly request flow, Firestore client reuse, health endpoint, and Cloud Run concurrency tuning.

**Tech Stack:** Python 3.12, FastAPI, Uvicorn, google-cloud-firestore, Pydantic settings, pytest, Terraform, Docker, Cloud Run, Firestore.

---

### Task 1: Create project manifest and Python service skeleton

**Objective:** Establish a runnable Python project with dependencies, package layout, and local startup entrypoint.

**Files:**
- Create: `pyproject.toml`
- Create: `README.md`
- Create: `.gitignore`
- Create: `.dockerignore`
- Create: `.env.example`
- Create: `app/__init__.py`
- Create: `app/main.py`
- Create: `app/api/__init__.py`
- Create: `app/api/routes.py`
- Create: `app/core/__init__.py`
- Create: `app/core/config.py`
- Create: `app/models/__init__.py`
- Create: `app/models/record.py`

**Step 1:** Add uv/pyproject metadata and dependencies for FastAPI, Uvicorn, Firestore, Pydantic settings, pytest, ruff.
**Step 2:** Create package structure and a `GET /healthz` endpoint.
**Step 3:** Create app settings sourced from env vars.
**Step 4:** Add README setup steps and environment variable documentation.

### Task 2: Implement Firestore-backed UUID API

**Objective:** Add endpoints that create UUID documents in Firestore and fetch them back.

**Files:**
- Create: `app/services/__init__.py`
- Create: `app/services/firestore_repository.py`
- Modify: `app/api/routes.py`
- Modify: `app/models/record.py`

**Step 1:** Create request/response models for record creation and lookup.
**Step 2:** Implement a Firestore repository that reuses a client instance and writes/reads documents from a configurable collection.
**Step 3:** Add `POST /v1/records` to generate a UUID, persist it, and return the stored document.
**Step 4:** Add `GET /v1/records/{record_id}` to fetch a document by id.
**Step 5:** Add error handling for missing documents and backend failures.

### Task 3: Add tests and local verification path

**Objective:** Make the service verifiable without real GCP credentials.

**Files:**
- Create: `tests/conftest.py`
- Create: `tests/test_health.py`
- Create: `tests/test_records_api.py`

**Step 1:** Add FastAPI TestClient-based tests.
**Step 2:** Mock the repository boundary so tests do not require Firestore.
**Step 3:** Verify health, create-record, and get-record behavior.

### Task 4: Add production containerization for Cloud Run

**Objective:** Package the service for Cloud Run with simple, production-appropriate defaults.

**Files:**
- Create: `Dockerfile`
- Create: `scripts/run_local.sh`

**Step 1:** Use a slim Python base image.
**Step 2:** Install runtime dependencies only.
**Step 3:** Run Uvicorn bound to `$PORT`.
**Step 4:** Document local container run flow in README.

### Task 5: Add simple Terraform infrastructure for Firestore + Cloud Run

**Objective:** Provide a minimal Terraform deployment path with clearly documented variables.

**Files:**
- Create: `infra/terraform/providers.tf`
- Create: `infra/terraform/variables.tf`
- Create: `infra/terraform/main.tf`
- Create: `infra/terraform/outputs.tf`
- Create: `infra/terraform/terraform.tfvars.example`

**Step 1:** Configure Google provider and required APIs.
**Step 2:** Create a Firestore database in native mode.
**Step 3:** Create a service account for Cloud Run.
**Step 4:** Create a Cloud Run v2 service using a container image variable.
**Step 5:** Set environment variables, autoscaling, and concurrency settings appropriate for 50 RPS.

### Task 6: Final docs and deployment instructions

**Objective:** Make the sample easy to understand and deploy once credentials are available.

**Files:**
- Modify: `README.md`

**Step 1:** Document local setup with uv.
**Step 2:** Document required GCP inputs: project ID, region, service account permissions, container registry/image path, and credentials strategy.
**Step 3:** Document Terraform apply flow and example curl commands.
**Step 4:** Explain why the design should comfortably support 50 RPS on Cloud Run.
