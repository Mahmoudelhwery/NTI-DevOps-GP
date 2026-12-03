## Task 3: Ansible Configuration & Hardening

- **Playbook & Roles (`site.yml`):** Organizes configuration across `common` (`hardening`), `docker`, `nginx`, and `app` (`deploy`) with group variables in `inventory/group_vars/all.yml` and `inventory/group_vars/app.yml`.
- **NGINX & TLS:** Configures HTTP (`80`) to HTTPS (`443`) redirection (`301`), `Strict-Transport-Security`, security headers, client body/proxy timeouts, and reverse proxy forwarding (`Host`, `X-Real-IP`, `X-Forwarded-For`, `X-Forwarded-Proto`) to the application port.
- **Secrets & Idempotency:** Fetches secrets at runtime with `no_log: true`, renders environment files with restricted permissions (`0600`), avoids storing plaintext secrets in code, and supports `--check --diff` and `--tags` execution.
- **Environment Note:** Task 2 infrastructure on AWS was completed prior to AWS account closure on November 30, 2026; local playbook runs on RHEL handle offline package/service constraints gracefully while keeping AWS Secrets Manager and container deployment tasks ready for cloud execution.

## Design Decisions

- **Docker + Gunicorn + Compose (Task 1):** Chosen for reproducible container builds, process management, and local persistence with PostgreSQL compared to manual host setup.
- **AWS Architecture & Secrets Management (Task 2):** Completed on AWS before account closure on November 30, 2026, separating networking, load balancing, compute scaling, persistent database storage, container registry, and runtime secret retrieval.
- **Ansible Role Separation & Runtime Secrets (Task 3):** Split into focused roles (`common`, `docker`, `nginx`, `app`) and tags so individual stages can be verified or re-run safely without hardcoding credentials in repositories.
