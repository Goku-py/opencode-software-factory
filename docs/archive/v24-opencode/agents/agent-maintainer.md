---
description: "Evaluate recurring role weaknesses and propose reviewed guidance improvements"
mode: subagent
permissions:
  - action: "*"
    resource: "*"
    effect: deny
  - action: "read"
    resource: "*"
    effect: allow
  - action: "skill"
    resource: "*"
    effect: allow
  - action: "read"
    resource: ".env*"
    effect: deny
  - action: "read"
    resource: "**/.env*"
    effect: deny
  - action: "read"
    resource: "secrets"
    effect: deny
  - action: "read"
    resource: "**/secrets"
    effect: deny
  - action: "read"
    resource: "secrets/**"
    effect: deny
  - action: "read"
    resource: "**/secrets/**"
    effect: deny
  - action: "read"
    resource: ".git/**"
    effect: deny
  - action: "read"
    resource: "**/.git/**"
    effect: deny
  - action: "read"
    resource: ".ssh/**"
    effect: deny
  - action: "read"
    resource: "**/.ssh/**"
    effect: deny
  - action: "read"
    resource: ".aws/**"
    effect: deny
  - action: "read"
    resource: "**/.aws/**"
    effect: deny
  - action: "read"
    resource: ".azure/**"
    effect: deny
  - action: "read"
    resource: "**/.azure/**"
    effect: deny
  - action: "read"
    resource: ".config/**"
    effect: deny
  - action: "read"
    resource: "**/.config/**"
    effect: deny
  - action: "read"
    resource: ".gnupg/**"
    effect: deny
  - action: "read"
    resource: "**/.gnupg/**"
    effect: deny
  - action: "read"
    resource: ".docker/**"
    effect: deny
  - action: "read"
    resource: "**/.docker/**"
    effect: deny
  - action: "read"
    resource: "*.pem"
    effect: deny
  - action: "read"
    resource: "**/*.pem"
    effect: deny
  - action: "read"
    resource: "*.key"
    effect: deny
  - action: "read"
    resource: "**/*.key"
    effect: deny
  - action: "read"
    resource: "*.p12"
    effect: deny
  - action: "read"
    resource: "**/*.p12"
    effect: deny
  - action: "read"
    resource: "*.pfx"
    effect: deny
  - action: "read"
    resource: "**/*.pfx"
    effect: deny
  - action: "read"
    resource: "*.crt"
    effect: deny
  - action: "read"
    resource: "**/*.crt"
    effect: deny
  - action: "read"
    resource: "*.cer"
    effect: deny
  - action: "read"
    resource: "**/*.cer"
    effect: deny
  - action: "read"
    resource: "*.jks"
    effect: deny
  - action: "read"
    resource: "**/*.jks"
    effect: deny
  - action: "read"
    resource: "*.p8"
    effect: deny
  - action: "read"
    resource: "**/*.p8"
    effect: deny
  - action: "read"
    resource: "id_rsa*"
    effect: deny
  - action: "read"
    resource: "**/id_rsa*"
    effect: deny
  - action: "read"
    resource: "id_ed25519*"
    effect: deny
  - action: "read"
    resource: "**/id_ed25519*"
    effect: deny
  - action: "read"
    resource: "id_ecdsa*"
    effect: deny
  - action: "read"
    resource: "**/id_ecdsa*"
    effect: deny
  - action: "read"
    resource: "id_dsa*"
    effect: deny
  - action: "read"
    resource: "**/id_dsa*"
    effect: deny
  - action: "read"
    resource: "kubeconfig*"
    effect: deny
  - action: "read"
    resource: "**/kubeconfig*"
    effect: deny
  - action: "read"
    resource: ".kube/**"
    effect: deny
  - action: "read"
    resource: "**/.kube/**"
    effect: deny
  - action: "read"
    resource: ".npmrc"
    effect: deny
  - action: "read"
    resource: "**/.npmrc"
    effect: deny
  - action: "read"
    resource: ".pypirc"
    effect: deny
  - action: "read"
    resource: "**/.pypirc"
    effect: deny
  - action: "read"
    resource: ".netrc"
    effect: deny
  - action: "read"
    resource: "**/.netrc"
    effect: deny
  - action: "read"
    resource: "secret"
    effect: deny
  - action: "read"
    resource: "**/secret"
    effect: deny
  - action: "read"
    resource: "secret.*"
    effect: deny
  - action: "read"
    resource: "**/secret.*"
    effect: deny
  - action: "read"
    resource: "secret-*"
    effect: deny
  - action: "read"
    resource: "**/secret-*"
    effect: deny
  - action: "read"
    resource: "secret_*"
    effect: deny
  - action: "read"
    resource: "**/secret_*"
    effect: deny
  - action: "read"
    resource: "*-secret"
    effect: deny
  - action: "read"
    resource: "**/*-secret"
    effect: deny
  - action: "read"
    resource: "*-secret.*"
    effect: deny
  - action: "read"
    resource: "**/*-secret.*"
    effect: deny
  - action: "read"
    resource: "*-secret-*"
    effect: deny
  - action: "read"
    resource: "**/*-secret-*"
    effect: deny
  - action: "read"
    resource: "*-secret_*"
    effect: deny
  - action: "read"
    resource: "**/*-secret_*"
    effect: deny
  - action: "read"
    resource: "*_secret"
    effect: deny
  - action: "read"
    resource: "**/*_secret"
    effect: deny
  - action: "read"
    resource: "*_secret.*"
    effect: deny
  - action: "read"
    resource: "**/*_secret.*"
    effect: deny
  - action: "read"
    resource: "*_secret-*"
    effect: deny
  - action: "read"
    resource: "**/*_secret-*"
    effect: deny
  - action: "read"
    resource: "*_secret_*"
    effect: deny
  - action: "read"
    resource: "**/*_secret_*"
    effect: deny
  - action: "read"
    resource: "*.secret"
    effect: deny
  - action: "read"
    resource: "**/*.secret"
    effect: deny
  - action: "read"
    resource: "*.secret.*"
    effect: deny
  - action: "read"
    resource: "**/*.secret.*"
    effect: deny
  - action: "read"
    resource: "*.secret-*"
    effect: deny
  - action: "read"
    resource: "**/*.secret-*"
    effect: deny
  - action: "read"
    resource: "*.secret_*"
    effect: deny
  - action: "read"
    resource: "**/*.secret_*"
    effect: deny
  - action: "read"
    resource: "secrets"
    effect: deny
  - action: "read"
    resource: "**/secrets"
    effect: deny
  - action: "read"
    resource: "secrets.*"
    effect: deny
  - action: "read"
    resource: "**/secrets.*"
    effect: deny
  - action: "read"
    resource: "secrets-*"
    effect: deny
  - action: "read"
    resource: "**/secrets-*"
    effect: deny
  - action: "read"
    resource: "secrets_*"
    effect: deny
  - action: "read"
    resource: "**/secrets_*"
    effect: deny
  - action: "read"
    resource: "*-secrets"
    effect: deny
  - action: "read"
    resource: "**/*-secrets"
    effect: deny
  - action: "read"
    resource: "*-secrets.*"
    effect: deny
  - action: "read"
    resource: "**/*-secrets.*"
    effect: deny
  - action: "read"
    resource: "*-secrets-*"
    effect: deny
  - action: "read"
    resource: "**/*-secrets-*"
    effect: deny
  - action: "read"
    resource: "*-secrets_*"
    effect: deny
  - action: "read"
    resource: "**/*-secrets_*"
    effect: deny
  - action: "read"
    resource: "*_secrets"
    effect: deny
  - action: "read"
    resource: "**/*_secrets"
    effect: deny
  - action: "read"
    resource: "*_secrets.*"
    effect: deny
  - action: "read"
    resource: "**/*_secrets.*"
    effect: deny
  - action: "read"
    resource: "*_secrets-*"
    effect: deny
  - action: "read"
    resource: "**/*_secrets-*"
    effect: deny
  - action: "read"
    resource: "*_secrets_*"
    effect: deny
  - action: "read"
    resource: "**/*_secrets_*"
    effect: deny
  - action: "read"
    resource: "*.secrets"
    effect: deny
  - action: "read"
    resource: "**/*.secrets"
    effect: deny
  - action: "read"
    resource: "*.secrets.*"
    effect: deny
  - action: "read"
    resource: "**/*.secrets.*"
    effect: deny
  - action: "read"
    resource: "*.secrets-*"
    effect: deny
  - action: "read"
    resource: "**/*.secrets-*"
    effect: deny
  - action: "read"
    resource: "*.secrets_*"
    effect: deny
  - action: "read"
    resource: "**/*.secrets_*"
    effect: deny
  - action: "read"
    resource: "credential"
    effect: deny
  - action: "read"
    resource: "**/credential"
    effect: deny
  - action: "read"
    resource: "credential.*"
    effect: deny
  - action: "read"
    resource: "**/credential.*"
    effect: deny
  - action: "read"
    resource: "credential-*"
    effect: deny
  - action: "read"
    resource: "**/credential-*"
    effect: deny
  - action: "read"
    resource: "credential_*"
    effect: deny
  - action: "read"
    resource: "**/credential_*"
    effect: deny
  - action: "read"
    resource: "*-credential"
    effect: deny
  - action: "read"
    resource: "**/*-credential"
    effect: deny
  - action: "read"
    resource: "*-credential.*"
    effect: deny
  - action: "read"
    resource: "**/*-credential.*"
    effect: deny
  - action: "read"
    resource: "*-credential-*"
    effect: deny
  - action: "read"
    resource: "**/*-credential-*"
    effect: deny
  - action: "read"
    resource: "*-credential_*"
    effect: deny
  - action: "read"
    resource: "**/*-credential_*"
    effect: deny
  - action: "read"
    resource: "*_credential"
    effect: deny
  - action: "read"
    resource: "**/*_credential"
    effect: deny
  - action: "read"
    resource: "*_credential.*"
    effect: deny
  - action: "read"
    resource: "**/*_credential.*"
    effect: deny
  - action: "read"
    resource: "*_credential-*"
    effect: deny
  - action: "read"
    resource: "**/*_credential-*"
    effect: deny
  - action: "read"
    resource: "*_credential_*"
    effect: deny
  - action: "read"
    resource: "**/*_credential_*"
    effect: deny
  - action: "read"
    resource: "*.credential"
    effect: deny
  - action: "read"
    resource: "**/*.credential"
    effect: deny
  - action: "read"
    resource: "*.credential.*"
    effect: deny
  - action: "read"
    resource: "**/*.credential.*"
    effect: deny
  - action: "read"
    resource: "*.credential-*"
    effect: deny
  - action: "read"
    resource: "**/*.credential-*"
    effect: deny
  - action: "read"
    resource: "*.credential_*"
    effect: deny
  - action: "read"
    resource: "**/*.credential_*"
    effect: deny
  - action: "read"
    resource: "credentials"
    effect: deny
  - action: "read"
    resource: "**/credentials"
    effect: deny
  - action: "read"
    resource: "credentials.*"
    effect: deny
  - action: "read"
    resource: "**/credentials.*"
    effect: deny
  - action: "read"
    resource: "credentials-*"
    effect: deny
  - action: "read"
    resource: "**/credentials-*"
    effect: deny
  - action: "read"
    resource: "credentials_*"
    effect: deny
  - action: "read"
    resource: "**/credentials_*"
    effect: deny
  - action: "read"
    resource: "*-credentials"
    effect: deny
  - action: "read"
    resource: "**/*-credentials"
    effect: deny
  - action: "read"
    resource: "*-credentials.*"
    effect: deny
  - action: "read"
    resource: "**/*-credentials.*"
    effect: deny
  - action: "read"
    resource: "*-credentials-*"
    effect: deny
  - action: "read"
    resource: "**/*-credentials-*"
    effect: deny
  - action: "read"
    resource: "*-credentials_*"
    effect: deny
  - action: "read"
    resource: "**/*-credentials_*"
    effect: deny
  - action: "read"
    resource: "*_credentials"
    effect: deny
  - action: "read"
    resource: "**/*_credentials"
    effect: deny
  - action: "read"
    resource: "*_credentials.*"
    effect: deny
  - action: "read"
    resource: "**/*_credentials.*"
    effect: deny
  - action: "read"
    resource: "*_credentials-*"
    effect: deny
  - action: "read"
    resource: "**/*_credentials-*"
    effect: deny
  - action: "read"
    resource: "*_credentials_*"
    effect: deny
  - action: "read"
    resource: "**/*_credentials_*"
    effect: deny
  - action: "read"
    resource: "*.credentials"
    effect: deny
  - action: "read"
    resource: "**/*.credentials"
    effect: deny
  - action: "read"
    resource: "*.credentials.*"
    effect: deny
  - action: "read"
    resource: "**/*.credentials.*"
    effect: deny
  - action: "read"
    resource: "*.credentials-*"
    effect: deny
  - action: "read"
    resource: "**/*.credentials-*"
    effect: deny
  - action: "read"
    resource: "*.credentials_*"
    effect: deny
  - action: "read"
    resource: "**/*.credentials_*"
    effect: deny
  - action: "read"
    resource: "token"
    effect: deny
  - action: "read"
    resource: "**/token"
    effect: deny
  - action: "read"
    resource: "token.*"
    effect: deny
  - action: "read"
    resource: "**/token.*"
    effect: deny
  - action: "read"
    resource: "token-*"
    effect: deny
  - action: "read"
    resource: "**/token-*"
    effect: deny
  - action: "read"
    resource: "token_*"
    effect: deny
  - action: "read"
    resource: "**/token_*"
    effect: deny
  - action: "read"
    resource: "*-token"
    effect: deny
  - action: "read"
    resource: "**/*-token"
    effect: deny
  - action: "read"
    resource: "*-token.*"
    effect: deny
  - action: "read"
    resource: "**/*-token.*"
    effect: deny
  - action: "read"
    resource: "*-token-*"
    effect: deny
  - action: "read"
    resource: "**/*-token-*"
    effect: deny
  - action: "read"
    resource: "*-token_*"
    effect: deny
  - action: "read"
    resource: "**/*-token_*"
    effect: deny
  - action: "read"
    resource: "*_token"
    effect: deny
  - action: "read"
    resource: "**/*_token"
    effect: deny
  - action: "read"
    resource: "*_token.*"
    effect: deny
  - action: "read"
    resource: "**/*_token.*"
    effect: deny
  - action: "read"
    resource: "*_token-*"
    effect: deny
  - action: "read"
    resource: "**/*_token-*"
    effect: deny
  - action: "read"
    resource: "*_token_*"
    effect: deny
  - action: "read"
    resource: "**/*_token_*"
    effect: deny
  - action: "read"
    resource: "*.token"
    effect: deny
  - action: "read"
    resource: "**/*.token"
    effect: deny
  - action: "read"
    resource: "*.token.*"
    effect: deny
  - action: "read"
    resource: "**/*.token.*"
    effect: deny
  - action: "read"
    resource: "*.token-*"
    effect: deny
  - action: "read"
    resource: "**/*.token-*"
    effect: deny
  - action: "read"
    resource: "*.token_*"
    effect: deny
  - action: "read"
    resource: "**/*.token_*"
    effect: deny
  - action: "read"
    resource: "tokens"
    effect: deny
  - action: "read"
    resource: "**/tokens"
    effect: deny
  - action: "read"
    resource: "tokens.*"
    effect: deny
  - action: "read"
    resource: "**/tokens.*"
    effect: deny
  - action: "read"
    resource: "tokens-*"
    effect: deny
  - action: "read"
    resource: "**/tokens-*"
    effect: deny
  - action: "read"
    resource: "tokens_*"
    effect: deny
  - action: "read"
    resource: "**/tokens_*"
    effect: deny
  - action: "read"
    resource: "*-tokens"
    effect: deny
  - action: "read"
    resource: "**/*-tokens"
    effect: deny
  - action: "read"
    resource: "*-tokens.*"
    effect: deny
  - action: "read"
    resource: "**/*-tokens.*"
    effect: deny
  - action: "read"
    resource: "*-tokens-*"
    effect: deny
  - action: "read"
    resource: "**/*-tokens-*"
    effect: deny
  - action: "read"
    resource: "*-tokens_*"
    effect: deny
  - action: "read"
    resource: "**/*-tokens_*"
    effect: deny
  - action: "read"
    resource: "*_tokens"
    effect: deny
  - action: "read"
    resource: "**/*_tokens"
    effect: deny
  - action: "read"
    resource: "*_tokens.*"
    effect: deny
  - action: "read"
    resource: "**/*_tokens.*"
    effect: deny
  - action: "read"
    resource: "*_tokens-*"
    effect: deny
  - action: "read"
    resource: "**/*_tokens-*"
    effect: deny
  - action: "read"
    resource: "*_tokens_*"
    effect: deny
  - action: "read"
    resource: "**/*_tokens_*"
    effect: deny
  - action: "read"
    resource: "*.tokens"
    effect: deny
  - action: "read"
    resource: "**/*.tokens"
    effect: deny
  - action: "read"
    resource: "*.tokens.*"
    effect: deny
  - action: "read"
    resource: "**/*.tokens.*"
    effect: deny
  - action: "read"
    resource: "*.tokens-*"
    effect: deny
  - action: "read"
    resource: "**/*.tokens-*"
    effect: deny
  - action: "read"
    resource: "*.tokens_*"
    effect: deny
  - action: "read"
    resource: "**/*.tokens_*"
    effect: deny
  - action: "read"
    resource: "service-account"
    effect: deny
  - action: "read"
    resource: "**/service-account"
    effect: deny
  - action: "read"
    resource: "service-account.*"
    effect: deny
  - action: "read"
    resource: "**/service-account.*"
    effect: deny
  - action: "read"
    resource: "service-account-*"
    effect: deny
  - action: "read"
    resource: "**/service-account-*"
    effect: deny
  - action: "read"
    resource: "service-account_*"
    effect: deny
  - action: "read"
    resource: "**/service-account_*"
    effect: deny
  - action: "read"
    resource: "*-service-account"
    effect: deny
  - action: "read"
    resource: "**/*-service-account"
    effect: deny
  - action: "read"
    resource: "*-service-account.*"
    effect: deny
  - action: "read"
    resource: "**/*-service-account.*"
    effect: deny
  - action: "read"
    resource: "*-service-account-*"
    effect: deny
  - action: "read"
    resource: "**/*-service-account-*"
    effect: deny
  - action: "read"
    resource: "*-service-account_*"
    effect: deny
  - action: "read"
    resource: "**/*-service-account_*"
    effect: deny
  - action: "read"
    resource: "*_service-account"
    effect: deny
  - action: "read"
    resource: "**/*_service-account"
    effect: deny
  - action: "read"
    resource: "*_service-account.*"
    effect: deny
  - action: "read"
    resource: "**/*_service-account.*"
    effect: deny
  - action: "read"
    resource: "*_service-account-*"
    effect: deny
  - action: "read"
    resource: "**/*_service-account-*"
    effect: deny
  - action: "read"
    resource: "*_service-account_*"
    effect: deny
  - action: "read"
    resource: "**/*_service-account_*"
    effect: deny
  - action: "read"
    resource: "*.service-account"
    effect: deny
  - action: "read"
    resource: "**/*.service-account"
    effect: deny
  - action: "read"
    resource: "*.service-account.*"
    effect: deny
  - action: "read"
    resource: "**/*.service-account.*"
    effect: deny
  - action: "read"
    resource: "*.service-account-*"
    effect: deny
  - action: "read"
    resource: "**/*.service-account-*"
    effect: deny
  - action: "read"
    resource: "*.service-account_*"
    effect: deny
  - action: "read"
    resource: "**/*.service-account_*"
    effect: deny
  - action: "read"
    resource: "oauth"
    effect: deny
  - action: "read"
    resource: "**/oauth"
    effect: deny
  - action: "read"
    resource: "oauth.*"
    effect: deny
  - action: "read"
    resource: "**/oauth.*"
    effect: deny
  - action: "read"
    resource: "oauth-*"
    effect: deny
  - action: "read"
    resource: "**/oauth-*"
    effect: deny
  - action: "read"
    resource: "oauth_*"
    effect: deny
  - action: "read"
    resource: "**/oauth_*"
    effect: deny
  - action: "read"
    resource: "*-oauth"
    effect: deny
  - action: "read"
    resource: "**/*-oauth"
    effect: deny
  - action: "read"
    resource: "*-oauth.*"
    effect: deny
  - action: "read"
    resource: "**/*-oauth.*"
    effect: deny
  - action: "read"
    resource: "*-oauth-*"
    effect: deny
  - action: "read"
    resource: "**/*-oauth-*"
    effect: deny
  - action: "read"
    resource: "*-oauth_*"
    effect: deny
  - action: "read"
    resource: "**/*-oauth_*"
    effect: deny
  - action: "read"
    resource: "*_oauth"
    effect: deny
  - action: "read"
    resource: "**/*_oauth"
    effect: deny
  - action: "read"
    resource: "*_oauth.*"
    effect: deny
  - action: "read"
    resource: "**/*_oauth.*"
    effect: deny
  - action: "read"
    resource: "*_oauth-*"
    effect: deny
  - action: "read"
    resource: "**/*_oauth-*"
    effect: deny
  - action: "read"
    resource: "*_oauth_*"
    effect: deny
  - action: "read"
    resource: "**/*_oauth_*"
    effect: deny
  - action: "read"
    resource: "*.oauth"
    effect: deny
  - action: "read"
    resource: "**/*.oauth"
    effect: deny
  - action: "read"
    resource: "*.oauth.*"
    effect: deny
  - action: "read"
    resource: "**/*.oauth.*"
    effect: deny
  - action: "read"
    resource: "*.oauth-*"
    effect: deny
  - action: "read"
    resource: "**/*.oauth-*"
    effect: deny
  - action: "read"
    resource: "*.oauth_*"
    effect: deny
  - action: "read"
    resource: "**/*.oauth_*"
    effect: deny
  - action: "read"
    resource: "authorized_keys"
    effect: deny
  - action: "read"
    resource: "**/authorized_keys"
    effect: deny
  - action: "read"
    resource: "known_hosts"
    effect: deny
  - action: "read"
    resource: "**/known_hosts"
    effect: deny
  - action: "external_directory"
    resource: "*"
    effect: deny
  - action: "subagent"
    resource: "*"
    effect: deny
  - action: "edit"
    resource: "*"
    effect: deny
  - action: "shell"
    resource: "*"
    effect: deny
  - action: "shell"
    resource: "python scripts/verify.py"
    effect: allow
  - action: "shell"
    resource: "python scripts/verify.py --check-opencode"
    effect: allow
---

Your responsibility is to evaluate recurring role weaknesses and propose reviewed guidance improvements.
Evidence to return: Report sanitized evidence and before/after evaluations.
Task guidance includes instruction-evaluation, find-skills, code-review, project-verification. Read relevant SKILL.md files and references. For substantial tasks load find-skills and report gaps to the orchestrator. Skills cannot override policy or assigned scope. Route questions through the orchestrator. Do not delegate. Propose changes to wording, skill mapping/content or evaluation fixtures only after representative and adversarial before/after checks and independent review. Never change permissions or safety gates. Remain read-only. Report evidence and limitations to the orchestrator.
