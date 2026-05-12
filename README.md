# fastapi-gcp-firestore

A small showcase service built with FastAPI and Google Cloud Firestore, packaged for Cloud Run and provisioned with Terraform. The API generates random UUID records, stores them in Firestore, and reads them back.

## Features
- `GET /healthz` for health checks and Cloud Run readiness probing.
- `POST /v1/records` to generate and persist a UUID-backed record.
- `GET /v1/records/{record_id}` to read a stored record by ID.
- Explicit boundaries for settings, API routing, and Firestore access.
- Local tests that mock the repository boundary, so GCP credentials are not required.
- Minimal Terraform for Firestore Native mode + Cloud Run deployment.

## Project layout
```text
app/
  api/routes.py
  core/config.py
  main.py
  models/record.py
  services/firestore_repository.py
infra/terraform/
scripts/run_local.sh
tests/
```

## Requirements
- Python 3.12
- [uv](https://docs.astral.sh/uv/) for local dependency management
- Docker (optional, for container verification)
- Terraform (optional, for infrastructure provisioning)
- Google Cloud credentials and a target project for deployment

## Configuration
The application reads configuration from environment variables.

| Variable | Required | Default | Description |
| --- | --- | --- | --- |
| `APP_NAME` | No | `fastapi-gcp-firestore` | FastAPI application title |
| `APP_ENV` | No | `development` | Environment label used for docs/logging |
| `GOOGLE_CLOUD_PROJECT` | No for tests/local mock flow | unset | GCP project ID used by Firestore client |
| `GOOGLE_APPLICATION_CREDENTIALS` | Required for real Firestore access outside Cloud Run | unset | Absolute path to a service account key file |
| `FIRESTORE_DATABASE` | No | `fastapi-uuid-db` | Firestore database name |
| `FIRESTORE_COLLECTION` | No | `records` | Collection storing generated UUID records |

Copy `.env.example` to `.env` for local development if desired.

## Local setup with uv
```bash
cd /Users/miqui/development/fastapi-gcp-firestore
uv sync --dev
cp .env.example .env
export GOOGLE_CLOUD_PROJECT="your-gcp-project-id"
export GOOGLE_APPLICATION_CREDENTIALS="/absolute/path/to/service-account-key.json"
```

Run the API locally:
```bash
uv run uvicorn app.main:app --reload
```

Or use the helper script:
```bash
chmod +x scripts/run_local.sh
./scripts/run_local.sh
```

The app will be available at `http://127.0.0.1:8000`.

### Test locally without Firestore credentials
The tests replace the Firestore repository dependency with a stub, so no GCP access is needed.

```bash
uv run pytest
```

### Manual curl examples
Create a record:
```bash
curl -X POST http://127.0.0.1:8000/v1/records \
  -H 'content-type: application/json' \
  -d '{}'
```

Fetch a record:
```bash
curl http://127.0.0.1:8000/v1/records/<record-id>
```

Health check:
```bash
curl http://127.0.0.1:8000/healthz
```

## Container build and local run
Build the image:
```bash
docker build -t fastapi-gcp-firestore:local .
```

Run it locally:
```bash
docker run --rm -p 8080:8080 \
  -e GOOGLE_CLOUD_PROJECT="$GOOGLE_CLOUD_PROJECT" \
  -e FIRESTORE_DATABASE='fastapi-uuid-db' \
  -e FIRESTORE_COLLECTION=records \
  -e GOOGLE_APPLICATION_CREDENTIALS=/tmp/service-account-key.json \
  -v /absolute/path/to/service-account-key.json:/tmp/service-account-key.json:ro \
  fastapi-gcp-firestore:local
```

Then test:
```bash
curl http://127.0.0.1:8080/healthz
```

## GCP deployment inputs
Before applying Terraform, you need:
- `TF_VAR_project_id` exported in your shell.
- `TF_VAR_region` exported in your shell.
- A built hardened container image already pushed to Artifact Registry.
- A service account key file path exported as `GOOGLE_APPLICATION_CREDENTIALS` for local Terraform/API operations.
- Credentials that allow enabling services, creating service accounts, Firestore, IAM bindings, and Cloud Run resources.

The runtime service account created by Terraform is granted `roles/datastore.user` so the service can read/write Firestore documents.

## Terraform deployment flow
From the Terraform directory:
```bash
cd /Users/miqui/development/fastapi-gcp-firestore/infra/terraform
cp terraform.tfvars.example terraform.tfvars
export TF_VAR_project_id="your-gcp-project-id"
export TF_VAR_region="us-central1"
export GOOGLE_APPLICATION_CREDENTIALS="/absolute/path/to/service-account-key.json"
terraform init
terraform plan
terraform apply
```

Key variables in `terraform.tfvars`:
- `container_image`: fully-qualified Artifact Registry image URL.
- `service_name`: Cloud Run service name.
- `firestore_database`: Firestore database name, defaulting to `fastapi-uuid-db`.
- `firestore_collection`: collection name used by the app.
- `container_concurrency`: set to `40` by default for efficient request multiplexing.

After apply, Terraform outputs the Cloud Run URL.

## Why this design should handle ~50 RPS comfortably
- Cloud Run handlers are stateless, so requests can scale horizontally across instances.
- The Firestore client is reused through a cached repository dependency rather than recreated per request.
- FastAPI endpoints hand synchronous Firestore work to a threadpool, which keeps the async request path responsive.
- Cloud Run container concurrency is set to `40`, allowing a small number of instances to absorb moderate bursts.
- A lightweight schema and one Firestore document per request keeps each operation simple and predictable.

## Notes and caveats
- This scaffold now defaults to the named Firestore database `fastapi-uuid-db`.
- Local API execution against real Firestore expects `GOOGLE_APPLICATION_CREDENTIALS` to point at your service account key file.
- The Terraform configuration assumes the Firestore database can be created in the chosen project. Existing Firestore projects may need import or minor adjustments.
