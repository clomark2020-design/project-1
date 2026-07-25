# Deployment Runbook

## Docker Compose

```powershell
Copy-Item .env.example .env
docker compose up --build
```

## AWS ECS/EC2 Outline

1. Build and push backend and frontend images to ECR.
2. Provision RDS PostgreSQL with automated backups and point-in-time recovery.
3. Provision ElastiCache Redis for Celery broker and result backend.
4. Run API, worker, and frontend as separate ECS services.
5. Terminate TLS at an Application Load Balancer.
6. Store secrets in AWS Secrets Manager.
7. Ship application logs to CloudWatch.
8. Configure CPU, memory, latency, queue-depth, and failed-task alarms.

## Backups

- RDS automated backups: 7-35 days depending on environment.
- Nightly logical dump for scan, signal, alert, and audit tables.
- Quarterly restore drills.

## Monitoring

Minimum dashboards:

- API latency and error rate.
- Data ingestion freshness.
- Celery queue depth and task failures.
- Scan duration and candidate counts.
- Alert delivery failures.
- Database storage, locks, and slow queries.

## CI/CD

Recommended pipeline:

1. Run backend unit tests.
2. Run frontend type check and build.
3. Build Docker images.
4. Apply database migrations.
5. Deploy API and worker.
6. Deploy frontend.
7. Run smoke checks against `/api/health` and `/api/rankings`.
