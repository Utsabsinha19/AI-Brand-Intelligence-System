output "eks_cluster_endpoint" {
  description = "Kubernetes API server endpoint for EKS cluster"
  value       = module.eks.cluster_endpoint
}

output "eks_cluster_name" {
  description = "EKS Cluster Name"
  value       = module.eks.cluster_name
}

output "msk_bootstrap_brokers_tls" {
  description = "TLS connection host:port pairs for MSK Kafka brokers"
  value       = aws_msk_cluster.kafka_stream.bootstrap_brokers_tls
  sensitive   = true
}

output "redis_primary_endpoint_address" {
  description = "Primary endpoint address for ElastiCache Redis cluster"
  value       = aws_elasticache_replication_group.redis_cluster.primary_endpoint_address
}

output "kms_key_arn" {
  description = "Customer Managed Key ARN used for encryption at rest"
  value       = aws_kms_key.brandsynapse_cmk.arn
}
