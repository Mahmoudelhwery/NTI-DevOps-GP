# NTI-DevOps-GP: Deploy a Python Web App on AWS EC2 Auto Scaling

## 🚦 Getting Started

Before you begin, **fork this repository** to your own GitHub account and work from your fork. All three tasks are done in the **same repository**; each task builds on the previous one. Submit your solution as a link to your forked repo, with one tag per task (`task-1`, `task-2`, `task-3`).

> ⚠️ **Cost warning:** some AWS resources are billed by the hour even when idle. Set up a budget alert before Task 2, and tear everything down when you finish a working session.

## 🎯 Overall Objective

Deploy a **Python (Flask) + PostgreSQL** application stack on AWS. The app runs in **Docker containers on EC2 instances managed by an Auto Scaling group**, behind a load balancer, with **NGINX** in the request path. The infrastructure is provisioned from the **AWS Management Console** (bonus: as code with **Terraform** or **CloudFormation**), and the servers are configured with **Ansible**.

How you design it is up to you. We care about **why** you made each choice as much as what you built.

| Task | Focus | You finish with |
| --- | --- | --- |
| 1 | Containerize and automate checks | The full stack running locally in Docker, checked by CI |
| 2 | Build the AWS infrastructure (console; bonus: Terraform) | A secure, highly available AWS environment, reachable over HTTPS |
| 3 | Configuration and operations with Ansible | The app running on AWS, self-configuring, and deployable with zero downtime |

---

## 🐍 The Provided App

A small **Python 3 / Flask** app that connects to PostgreSQL:

| File | Purpose |
| --- | --- |
| `app.py` | Flask app with `/`, `/healthz` and `/db-check` |
| `db.py` | PostgreSQL connection pool (psycopg 3), opened on first use |
| `requirements.txt` | Python dependencies, including Gunicorn |
| `.env.example` | The environment variables the app expects (no real secrets) |

**Configuration** (environment variables): `PORT` (default `3000`), `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`. A local `.env` file is loaded automatically if present; real environment variables take precedence.

**Run it locally without Docker** (to understand it before containerizing it):

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # then edit the DB values
gunicorn --bind 0.0.0.0:3000 app:app
curl localhost:3000/healthz     # OK
curl localhost:3000/db-check    # DB connection successful: <timestamp>
```

---

## 🐳 Task 1: Containerize the App

### 🎯 Goal

Package the app so it runs the same way on any machine, and set up automated checks for your repository.

### ✅ Requirements

- Dockerize the provided Python (Flask) app and expose it on **port 3000**.
- The app ships with Flask's development server for local debugging only. In the container, run it with a **production WSGI server** (the app includes Gunicorn: `gunicorn --bind 0.0.0.0:3000 app:app`). Choose a sensible number of workers and explain why.
- The app must take its configuration from environment variables (`.env`). No secrets in the image or in Git.
- The app already provides two endpoints you can use for health checks:
  - `GET /healthz` returns `200` while the app process is up.
  - `GET /db-check` returns `200` when the database is reachable, and `500` when it isn't.

  Decide which one the load balancer, the container health check and your monitoring should each use, and explain why. (Hint: think about what happens to every instance at once if the database has a short outage.)
- Run the **full stack (app + PostgreSQL) locally** with one command. Database data must survive a container restart.
- Follow image best practices you consider important (size, security, build speed), and be ready to explain them.

### ⚙️ CI *(Bonus)*

- A CI pipeline in **GitHub Actions or Jenkins** (your choice) that lints the Python code (for example `ruff` or `flake8`) and the Dockerfile, and builds the image on every push. If you use Jenkins, keep the pipeline as code (a `Jenkinsfile` in the repo) and explain how to run Jenkins.

### 🧪 Prove It Works

- [ ] The stack starts locally with one command, and the app responds on port 3000.
- [ ] `/db-check` returns `500` when the database is stopped, and `200` again when it's back, without restarting the app.
- [ ] Data written through the app survives restarting the containers.
- [ ] No secrets are committed anywhere in the repository.

### 📦 Deliverables

- Application source and Docker setup
- CI configuration, `.github/workflows/` or a `Jenkinsfile` (if implemented)
- A `DEPLOYMENT_GUIDE.md` section: how to run the stack locally, and the evidence above

---

## 🏗️ Task 2: Build the AWS Infrastructure

### 🎯 Goal

Create the AWS environment the app will run in, using the **AWS Management Console**. In this task, the app servers only need to answer health checks behind the load balancer (for example, with a basic NGINX page). The real app is deployed in Task 3.

### ✅ Requirements

Your infrastructure must be:

- **Highly available:** traffic keeps flowing if one instance or one Availability Zone fails.
- **Self-healing:** unhealthy instances in the Auto Scaling group are replaced automatically.
- **Minimally exposed:** only what must be public is public. App servers and the database aren't directly reachable from the internet.
- **Least privilege:** instances and users get only the permissions they need.
- **Documented and repeatable:** someone else could rebuild the same environment by following your guide, and tear it all down again.

It must also provide:

- **A place for PostgreSQL** where data survives restarts and instance failures. Choose self-managed on EC2 or a managed service, and justify the choice.
- **A secrets store:** a secure way to hold the DB credentials and deliver them to servers at runtime.
- **A container registry** for your app image.
- **HTTPS** at the entry point (self-signed certificates are fine). Plain HTTP must not be served as-is.
- A way for you to reach the servers for troubleshooting without opening them to the internet.

> 📝 **Note:** provision the infrastructure **from the AWS Management Console**. Building it by hand first helps you understand what each resource does and how the pieces connect. Record every resource you create, with its key settings, so you can rebuild it and tear it down.

### 🌟 Bonus: Infrastructure as Code

Provision the **same environment** with **Terraform** (preferred) or **CloudFormation** instead of the console:

- The whole environment can be created and destroyed from code.
- State is stored remotely and handled safely (for example, an S3 backend with locking).
- The code is organized so it can be reused (modules or nested stacks) and parameterized (no hard-coded IDs).
- Explain how the code version differs from your console build, and what you would never go back to doing by hand.

### ⚙️ CI *(Bonus)*

- If you did the Infrastructure as Code bonus, extend the pipeline to format-check and validate it (and optionally run `terraform plan` on pull requests).

### 🧪 Prove It Works

- [ ] HTTPS through the load balancer returns a healthy response from the app servers.
- [ ] Instances are spread across at least two Availability Zones.
- [ ] Terminating an instance results in an automatic replacement that becomes healthy.
- [ ] App servers and the database have no direct route from the internet.
- [ ] All resources can be found from your guide and deleted cleanly.
- [ ] (Bonus) Destroying and re-creating the environment from code works cleanly.

### 📦 Deliverables

- A `DEPLOYMENT_GUIDE.md` section with:
  - the console steps to build the environment, with screenshots of the key settings
  - a list of every resource you created (type, name, purpose)
  - how to tear it all down, and the evidence above
- An **architecture diagram** of what you built
- (Bonus) Terraform or CloudFormation code

---

## 🛠️ Task 3: Configure, Deploy and Operate with Ansible

### 🎯 Goal

Use **Ansible** to take fresh instances to a running app, and prove the platform can run itself.

### ✅ Requirements

#### General

- Use Ansible to take a **fresh instance to a fully working server**: no manual steps, and nothing configured by hand in the console.
- Organize the project into **reusable roles**, with variables separated per environment and per server group (app or database). Use **templates** for configuration files, not static copies.
- Playbooks must be **idempotent**: a second run reports no changes.
- Services are only **restarted or reloaded when their configuration actually changes**.
- Secrets come from the store you built in Task 2 at runtime. They never appear in plain text in your Ansible code, in task output, or in logs.

#### 🔒 TLS / HTTPS on NGINX

- NGINX serves the app over **HTTPS**, so traffic is encrypted all the way from the load balancer to the instance, not only up to the load balancer.
- Ansible **provisions the certificate and private key** on each instance (a self-signed certificate generated by Ansible, or one delivered from your secrets store).
  - The private key is readable only by the processes that need it.
  - A newly launched instance gets its certificate automatically.
  - Re-running the playbook doesn't regenerate a valid certificate.
- Plain **HTTP is redirected to HTTPS**.
- TLS is configured to a sensible modern standard: no outdated protocol versions or weak ciphers, plus **HSTS**. Explain your choices.
- (Bonus) Handle certificate **renewal or rotation** without downtime.

#### 🌐 NGINX as a Reverse Proxy

- Proxies requests to the Python app (Gunicorn) and passes the **original client information** (client IP, protocol, host) to the app.
- Sets sensible **timeouts, request size limits** and **security headers**.
- Exposes the **health check** the load balancer uses.
- (Bonus) Response compression, and **rate limiting** to protect the app.

#### 🛡️ Server Hardening

- Packages are up to date, and **security updates** are applied automatically or on a schedule you define.
- Remote access is locked down: **no password logins, no root login**, and only the access path you chose in Task 2.
- A **host firewall** allows only the ports each server role needs, in addition to the AWS security controls.
- Time synchronization is configured.
- (Bonus) Apply a recognized baseline (for example, selected CIS controls) and show which ones.

#### 🐳 Docker and the App

- Docker is installed and configured with **log rotation**, so container logs can't fill the disk.
- The app container is pulled from your registry and runs as a managed service that **restarts on failure and on reboot**.
- The app's `.env` file is generated from your secrets store with **restrictive permissions**.
- (Bonus) Container **resource limits** and a container **health check**.

#### 🐘 PostgreSQL

- Data lives on **persistent storage** that survives container and instance restarts.
- The database **only accepts connections from the app servers**, with password authentication.
- The application database and user are created by Ansible, with **only the privileges the app needs**.
- **Automated backups** run on a schedule and are stored away from the database server. Show a successful **restore**.
- (Bonus) Encrypt the connection between the app and the database with TLS.

#### 📜 Logs and Monitoring

- NGINX, app and system logs are **rotated** and kept for a defined period.
- (Bonus) Ship logs and metrics to a central place (for example, CloudWatch) and create at least one meaningful alarm.

#### 🔁 Auto Scaling and Deployments

- **The key challenge:** instances in an Auto Scaling group come and go. A new instance launched by the ASG must end up **fully configured**, including its TLS certificate, and serving traffic **without anyone running anything by hand**. Design for this and explain your approach.
- Provide a way to **deploy a new version of the app with zero downtime**.
- Support running only part of the configuration (for example, "only NGINX" or "only deploy the app") without running everything.

#### ✅ Quality

- Your playbooks pass a linter with no errors.
- Running in **check mode with diff** shows what would change before you apply it.
- (Bonus) Automated tests for at least one role (for example, with Molecule).

### ⚙️ CI/CD *(Bonus)*

- Lint your Ansible code in the pipeline.
- Deploy to AWS from the pipeline using short-lived credentials, then verify the deployment automatically.

### 🧪 Prove It Works

- [ ] The app is reachable over HTTPS through the load balancer and can read and write data.
- [ ] The connection from the load balancer to NGINX is also HTTPS. Show the certificate on the instance and the NGINX TLS settings in effect.
- [ ] `http://` requests are redirected to `https://`, and the HSTS and security headers are present in the responses.
- [ ] A TLS scan (for example, `nmap --script ssl-enum-ciphers` or `testssl.sh`) shows no outdated protocols or weak ciphers.
- [ ] Terminating an app instance causes no outage, and the replacement configures itself, certificate included.
- [ ] Deploying a new app version causes no failed requests while it rolls out.
- [ ] Re-running your playbooks reports **no changes**.
- [ ] The database rejects connections from anything except the app servers.
- [ ] A backup can be restored, and data survives a restart of the database.
- [ ] Password and root logins are refused, and the host firewall blocks unexpected ports.
- [ ] No secrets exist anywhere in your repository or in the Ansible output.

### 📦 Deliverables

- Ansible project
- A `DEPLOYMENT_GUIDE.md` section: how to configure servers, how to deploy a new version, and the evidence above
- A **Design Decisions** section covering all three tasks: the main choices, the alternatives you considered, and why you chose what you did (for example: database hosting, how you built the infrastructure, secrets, how new instances get configured, certificate management, zero-downtime deploys, hardening, backups, network layout)
- Evidence that all AWS resources were destroyed at the end

---

## 💡 Bonus Features (any task)

- Provision the Task 2 infrastructure with **Terraform** (or CloudFormation) instead of the console.
- Scale the app automatically based on load, and demonstrate it.
- Centralized logs, metrics and at least one meaningful alarm.
- Container health checks and resource limits.
- Database backups or snapshots.
- A trusted TLS certificate on a real domain.
- A full CI/CD pipeline that deploys and verifies without manual steps.

---

## 🧰 Technologies to Use

- Docker
- Python 3 (Flask + Gunicorn)
- PostgreSQL
- NGINX
- AWS (EC2, Auto Scaling, a load balancer, and any other services you justify)
- AWS Management Console
- Terraform *or* CloudFormation *(bonus)*
- Ansible
- GitHub Actions *or* Jenkins *(optional)*
