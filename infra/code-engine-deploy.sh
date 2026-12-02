# ──────────────────────────────────────────────────────────────
# ScoutIQ — IBM Code Engine Deployment Manifest
# ──────────────────────────────────────────────────────────────
# Prerequisites:
#   ibmcloud login --apikey $WATSONX_APIKEY -r us-south
#   ibmcloud plugin install code-engine
#   ibmcloud cr login
#   ibmcloud ce project create --name scoutiq-project
#   ibmcloud ce project select --name scoutiq-project
#
# 1. Build & push container image
#    ibmcloud cr namespace-add scoutiq-ns
#    docker build -t us.icr.io/scoutiq-ns/scoutiq-api:latest .
#    docker push us.icr.io/scoutiq-ns/scoutiq-api:latest
#
# 2. Create secrets from .env
#    ibmcloud ce secret create --name scoutiq-secrets \
#      --from-env-file .env
#
# 3. Deploy application
#    ibmcloud ce app create \
#      --name scoutiq-api \
#      --image us.icr.io/scoutiq-ns/scoutiq-api:latest \
#      --env-from-secret scoutiq-secrets \
#      --min-scale 1 \
#      --max-scale 5 \
#      --cpu 0.5 \
#      --memory 2G \
#      --port 8080
#
# 4. Get public URL
#    ibmcloud ce app get --name scoutiq-api --output url
