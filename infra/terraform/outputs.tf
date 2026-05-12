output "cloud_run_service_name" {
  description = "Deployed Cloud Run service name."
  value       = google_cloud_run_v2_service.app.name
}

output "cloud_run_url" {
  description = "Public Cloud Run URL."
  value       = google_cloud_run_v2_service.app.uri
}

output "runtime_service_account_email" {
  description = "Service account used by the Cloud Run service."
  value       = google_service_account.cloud_run.email
}

output "firestore_database_name" {
  description = "Firestore database created by Terraform."
  value       = google_firestore_database.default.name
}
