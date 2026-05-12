variable "project_id" {
  description = "Google Cloud project ID that will host Cloud Run and Firestore resources."
  type        = string
}

variable "region" {
  description = "Region for the Cloud Run service."
  type        = string
}

variable "service_name" {
  description = "Name of the Cloud Run service."
  type        = string
  default     = "fastapi-gcp-firestore"
}

variable "container_image" {
  description = "Fully qualified container image URL to deploy to Cloud Run."
  type        = string
}

variable "firestore_database" {
  description = "Firestore database name for this service."
  type        = string
  default     = "fastapi-uuid-db"
}

variable "firestore_collection" {
  description = "Firestore collection used by the application."
  type        = string
  default     = "records"
}

variable "max_instance_count" {
  description = "Upper bound on Cloud Run instances."
  type        = number
  default     = 10
}

variable "min_instance_count" {
  description = "Lower bound on Cloud Run instances."
  type        = number
  default     = 0
}

variable "container_concurrency" {
  description = "Requests per container before Cloud Run scales out."
  type        = number
  default     = 40
}
