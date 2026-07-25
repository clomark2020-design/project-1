from celery import Celery

from app.core.config import get_settings

settings = get_settings()
celery_app = Celery("vcp_sepa", broker=settings.redis_url, backend=settings.redis_url)


@celery_app.task(name="scan.run_daily")
def run_daily_scan(as_of: str) -> dict[str, str]:
    return {"status": "queued", "as_of": as_of}


@celery_app.task(name="data.ingest_daily")
def ingest_daily_market_data(as_of: str) -> dict[str, str]:
    return {"status": "queued", "as_of": as_of}
