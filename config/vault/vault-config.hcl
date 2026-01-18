ui = true
disable_mlock = true

storage "file" {
  path = "/vault/data"
}

listener "tcp" {
  address     = "0.0.0.0:8200"
  tls_disable = 0
  tls_cert_file = "/vault/config/tls/vault.crt"
  tls_key_file  = "/vault/config/tls/vault.key"
}

api_addr = "https://vault.example.com:8200"
cluster_addr = "https://vault.example.com:8201"

telemetry {
  prometheus_retention_time = "30s"
  disable_hostname = true
}

max_lease_ttl = "768h"
default_lease_ttl = "768h"

log_level = "Info"
log_format = "json"
