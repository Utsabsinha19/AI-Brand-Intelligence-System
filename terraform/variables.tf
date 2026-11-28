variable "aws_region" {
  description = "AWS Deployment Region"
  type        = str
  default     = "us-east-1"
}

variable "environment" {
  description = "Deployment Environment (e.g. Production, Staging)"
  type        = str
  default     = "Production"
}

variable "vpc_cidr" {
  description = "VPC CIDR Block"
  type        = str
  default     = "10.0.0.0/16"
}

variable "eks_cluster_name" {
  description = "Name of the EKS Cluster"
  type        = str
  default     = "brandsynapse-prod-eks"
}

variable "msk_cluster_name" {
  description = "Name of the Amazon MSK Kafka Cluster"
  type        = str
  default     = "brandsynapse-prod-msk"
}

variable "redis_node_type" {
  description = "ElastiCache Redis node instance type"
  type        = str
  default     = "cache.r6g.xlarge"
}
