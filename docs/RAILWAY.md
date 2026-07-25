# Railway Deployment

Railway should deploy this repository as multiple services. Do not deploy the repository root as a single app.

## Services

Create these services from the same GitHub repository:

- PostgreSQL database.
- Redis database.
- Backend service with root directory `backend`.
- Frontend service with root directory `frontend`.

## Backend Service

1. Railway -> New -> GitHub Repo -> `s47625323-lab/vcp-sepa-screener`.
2. Set **Root Directory** to:

```text
backend
```

3. Add environment variables:

```text
APP_NAME=Production VCP SEPA Screener
ENVIRONMENT=production
DATABASE_URL=${{Postgres.DATABASE_URL}}
REDIS_URL=${{Redis.REDIS_URL}}
API_CORS_ORIGINS=https://YOUR-FRONTEND-DOMAIN
SCORING_RS_WEIGHT=0.35
SCORING_TREND_WEIGHT=0.25
SCORING_VCP_WEIGHT=0.25
SCORING_FUNDAMENTAL_WEIGHT=0.15
ALERT_EMAIL_FROM=alerts@example.com
ALERT_WEBHOOK_SECRET=change-me
```

4. Deploy.
5. Open the generated backend domain and check:

```text
https://YOUR-BACKEND-DOMAIN/api/health
```

## Frontend Service

1. Railway -> New -> GitHub Repo -> `s47625323-lab/vcp-sepa-screener`.
2. Set **Root Directory** to:

```text
frontend
```

3. Add environment variable:

```text
API_BASE_URL=https://YOUR-BACKEND-DOMAIN
```

Note: this reads `API_BASE_URL` (no `NEXT_PUBLIC_` prefix) since it is only
ever used server-side, inside Server Components and Server Actions -- it is
never sent to the browser, so it does not need the `NEXT_PUBLIC_` prefix, and
using that prefix would incorrectly bake the value in at build time instead
of reading it at request time.

4. Deploy.

## Common Failure

If Railway logs show:

```text
Railpack could not determine how to build the app
Script start.sh not found
```

It means Railway is deploying the repository root. Change the service root directory to either `backend` or `frontend`.
