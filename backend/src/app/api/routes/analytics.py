from fastapi import APIRouter

from app.schemas.analytics import (
    PlatformComparisonResponse,
    SummaryResponse,
    TrendResponse,
)
from app.services.analytics_service import AnalyticsService


router = APIRouter()
analytics_service = AnalyticsService()


@router.get("/summary", response_model=SummaryResponse)
def get_summary(
    platform: str | None = None,
    topic: str | None = None,
    days: int | None = None,
) -> SummaryResponse:
    return analytics_service.get_summary(platform=platform, topic=topic, days=days)


@router.get("/trends/{metric_name}", response_model=TrendResponse)
def get_metric_trend(
    metric_name: str,
    platform: str | None = None,
    topic: str | None = None,
    days: int = 7,
) -> TrendResponse:
    return analytics_service.get_trend(
        metric=metric_name,
        platform=platform,
        topic=topic,
        days=days,
    )


@router.get("/platform-comparison", response_model=PlatformComparisonResponse)
def compare_platforms(topic: str = "cost-of-living") -> PlatformComparisonResponse:
    return analytics_service.compare_platforms(topic=topic)
