# ----- Firebase -----

resource "google_firebase_project" "default" {
  provider = google-beta
  project  = var.gcp_project_id
}

# ----- Firestore -----

resource "google_firestore_database" "default" {
  provider    = google-beta
  project     = var.gcp_project_id
  name        = "(default)"
  location_id = var.gcp_region
  type        = "FIRESTORE_NATIVE"
}

# ----- Firebase Auth -----
# Auth providers are configured via Firebase Console or Firebase CLI.
# Terraform doesn't manage individual auth providers directly.

# ----- Cloud Storage (profile photos) -----

resource "google_storage_bucket" "profile_photos" {
  name          = "${var.gcp_project_id}-profile-photos"
  location      = var.gcp_region
  force_destroy = false

  uniform_bucket_level_access = true

  cors {
    origin          = ["*"]
    method          = ["GET", "PUT", "POST"]
    response_header = ["Content-Type"]
    max_age_seconds = 3600
  }

  lifecycle_rule {
    condition {
      age = 1 # days
    }
    action {
      type          = "SetStorageClass"
      storage_class = "NEARLINE"
    }
  }
}

# ----- Artifact Registry (Docker images) -----

resource "google_artifact_registry_repository" "api" {
  provider      = google-beta
  project       = var.gcp_project_id
  location      = var.gcp_region
  repository_id = "nuslan-api"
  format        = "DOCKER"
}

# ----- Cloud Run (API backend) -----

resource "google_cloud_run_v2_service" "api" {
  provider = google-beta
  name     = "nuslan-api-${var.environment}"
  location = var.gcp_region

  template {
    containers {
      image = "${var.gcp_region}-docker.pkg.dev/${var.gcp_project_id}/nuslan-api/api:latest"

      ports {
        container_port = 8000
      }

      env {
        name  = "NUSLAN_ENVIRONMENT"
        value = var.environment
      }

      env {
        name  = "NUSLAN_GCP_PROJECT_ID"
        value = var.gcp_project_id
      }

      env {
        name  = "NUSLAN_DEFAULT_REGION"
        value = "eu-west-1"
      }

      resources {
        limits = {
          cpu    = "1"
          memory = "512Mi"
        }
      }
    }

    scaling {
      min_instance_count = 0
      max_instance_count = 10
    }
  }

  traffic {
    type    = "TRAFFIC_TARGET_ALLOCATION_TYPE_LATEST"
    percent = 100
  }
}

# Allow unauthenticated access to the API (Firebase Auth handles app-level auth)
resource "google_cloud_run_v2_service_iam_member" "public" {
  provider = google-beta
  project  = var.gcp_project_id
  location = var.gcp_region
  name     = google_cloud_run_v2_service.api.name
  role     = "roles/run.invoker"
  member   = "allUsers"
}
