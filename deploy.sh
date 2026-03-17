#!/bin/bash
set -e

# --- Configuration Paths ---
CONFIG_FILE="./config.env"
ENV_FILE="./.env" 

# Load configuration
if [ -f "$CONFIG_FILE" ]; then
  set -a
  source "$CONFIG_FILE"
  set +a
  echo "Loaded config from: $CONFIG_FILE"
else
  echo "Error: Config file $CONFIG_FILE not found."
  exit 1
fi

echo "--- 1. Configuring GCP Environment ---"
AR_REPO_HOST="${REGION}-docker.pkg.dev"
IMAGE_PATH="${PROJECT_ID}/${AR_REPO_NAME}/${SERVICE_NAME}:${IMAGE_TAG}"
FULL_IMAGE_URL="${AR_REPO_HOST}/${IMAGE_PATH}"

gcloud config set project "${PROJECT_ID}"
gcloud auth configure-docker "${AR_REPO_HOST}" --quiet

echo "--- 2. Building Docker Image ---"
if [ ! -f "Dockerfile" ]; then
    echo "Error: Dockerfile not found."
    exit 1
fi
docker build -t "${FULL_IMAGE_URL}" .

echo "--- 3. Pushing Docker Image ---"
docker push "${FULL_IMAGE_URL}"

echo "--- 4. Preparing Environment Variables (Excluding Secrets) ---"
# LIST OF VARIABLES TO EXCLUDE FROM PLAIN TEXT DEPLOYMENT
# We exclude these so we don't overwrite the Secret Manager references existing in Cloud Run.
EXCLUDED_VARS="DB_USER|DB_PASSWORD|DB_PORT"

if [ -f "$ENV_FILE" ]; then
    # logic: read file -> remove comments -> remove empty lines -> remove sensitive vars -> format as comma-list
    ENV_VARS_STRING=$(grep -v '^#' "$ENV_FILE" | grep -v '^\s*$' | grep -vE "^($EXCLUDED_VARS)=" | tr '\n' ',' | sed 's/,$//')
    echo "Sensitive variables ($EXCLUDED_VARS) have been filtered out of this update."
else
    echo "Error: $ENV_FILE not found."
    exit 1
fi

echo "--- 5. Deploying to Cloud Run (Preserving Secrets) ---"
gcloud run deploy "${SERVICE_NAME}" \
  --image "${FULL_IMAGE_URL}" \
  --region "${REGION}" \
  --project "${PROJECT_ID}" \
  --platform "managed" \
  --allow-unauthenticated \
  --service-account="${SERVICE_ACCOUNT}" \
  --ingress "all" \
  --timeout "300s" \
  --set-env-vars "${ENV_VARS_STRING}" \
  --execution-environment "gen2" \
  --cpu-boost \
  --session-affinity \
  --min-instances "1" \
  --max-instances "100" \
  --concurrency "80" \
  --memory "8Gi" \
  --cpu "2"

echo ""
echo "Deployment of ${SERVICE_NAME} completed successfully."
echo "Existing Secret Manager references were preserved."