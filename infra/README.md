# Terraform Infrastructure — Nuslan

## Prerequisites
- [Terraform](https://developer.hashicorp.com/terraform/install) >= 1.5
- [gcloud CLI](https://cloud.google.com/sdk/docs/install) authenticated
- A GCP project created with billing enabled

## Usage

```bash
# Create a terraform.tfvars file
cat > terraform.tfvars <<EOF
gcp_project_id = "your-project-id"
gcp_region     = "europe-west1"
environment    = "dev"
EOF

# Initialize and apply
terraform init
terraform plan
terraform apply
```

## What this creates
- Firebase project link
- Firestore database (europe-west1 / Ireland)
- Cloud Storage bucket for profile photos
- Artifact Registry for Docker images
- Cloud Run service for the API backend

## Firebase Auth Providers
Auth providers (Google, Facebook, Apple, Twitter/X) must be configured
via the [Firebase Console](https://console.firebase.google.com/) or Firebase CLI,
as Terraform doesn't manage individual auth provider configuration.
