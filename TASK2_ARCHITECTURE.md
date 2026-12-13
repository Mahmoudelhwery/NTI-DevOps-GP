# Task 2: AWS Cloud Architecture & Runtime Secrets

> **Status:** Implemented and validated prior to AWS account closure on November 30, 2026.

## Overview
Task 2 moves the containerized application (**Python + Gunicorn** with **PostgreSQL**) from a single/local environment to an **AWS** architecture designed for network isolation, traffic distribution, auto scaling, and runtime secret retrieval.

## Architecture Components & Why They Were Used
- **VPC & Subnet Segmentation (`Public` & `Private Subnets`):** Separates internet-facing ingress (`ALB`) from application compute and database layers (`Private Subnets`) to reduce direct exposure, paired with least-privilege Security Groups and IAM roles.
- **Load Balancing & Auto Scaling (`ALB` + `Auto Scaling`):** Distributes incoming requests across healthy compute instances and scales capacity dynamically with load.
- **Container Registry:** Stores built application container images centrally so instances pull a consistent version.
- **AWS Secrets Manager:** Fetches database credentials and application secrets dynamically at runtime instead of hardcoding sensitive values in code or repository files.
- **Persistent Database Storage (`PostgreSQL`):** Keeps database state outside ephemeral container lifecycles so data persists across restarts or replacements.
