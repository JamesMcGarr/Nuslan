output "api_url" {
  description = "Cloud Run API URL"
  value       = google_cloud_run_v2_service.api.uri
}

output "photos_bucket" {
  description = "Profile photos storage bucket"
  value       = google_storage_bucket.profile_photos.name
}
