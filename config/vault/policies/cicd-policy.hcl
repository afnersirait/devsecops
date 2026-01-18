path "secret/data/cicd/*" {
  capabilities = ["read", "list"]
}

path "secret/metadata/cicd/*" {
  capabilities = ["read", "list"]
}

path "secret/data/app/*" {
  capabilities = ["read", "list"]
}

path "pki/issue/cicd-role" {
  capabilities = ["create", "update"]
}

path "auth/token/create" {
  capabilities = ["create", "update"]
  allowed_policies = ["app-policy"]
}

path "auth/token/renew-self" {
  capabilities = ["update"]
}

path "auth/token/lookup-self" {
  capabilities = ["read"]
}
