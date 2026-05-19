"""
COMP90024 Assignment 2 - Team 18
Team members:
- Xingyu Chen - 1690300
- Junwei Huang - 1696246
- Zijun Xing - 1659029
- Chenbing Zhao - 1681927
- Xiaohan Deng - 1166088
"""

from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException, Path, Query

from app.schemas.analytics import (
    AnalyticsCapabilitiesResponse,
    PlatformComparisonResponse,
    SummaryResponse,
    TermSentimentRankingResponse,
    TopTermsResponse,
    TrendResponse,
)
from app.schemas.common import ErrorResponse
from app.services.analytics_service import AnalyticsService


router = APIRouter()
analytics_service = AnalyticsService()
PlatformName = Literal["reddit", "mastodon", "bluesky", "gdelt"]


@router.get("/capabilities", response_model=AnalyticsCapabilitiesResponse)
def get_capabilities() -> AnalyticsCapabilitiesResponse:
    return analytics_service.get_capabilities()


@router.get(
    "/summary",
    response_model=SummaryResponse,
    responses={422: {"model": ErrorResponse}},
)
def get_summary(
    platform: PlatformName | None = None,
    topic: Annotated[str | None, Query(min_length=2, max_length=100)] = None,
    days: Annotated[int, Query(ge=1)] = 7,
) -> SummaryResponse:
    return analytics_service.get_summary(platform=platform, topic=topic, days=days)


@router.get(
    "/trends/{metric_name}",
    response_model=TrendResponse,
    responses={400: {"model": ErrorResponse}, 422: {"model": ErrorResponse}},
)
def get_metric_trend(
    metric_name: Annotated[str, Path(min_length=3, max_length=50)],
    platform: PlatformName | None = None,
    topic: Annotated[str | None, Query(min_length=2, max_length=100)] = None,
    days: Annotated[int, Query(ge=1)] = 7,
) -> TrendResponse:
    try:
        return analytics_service.get_trend(
            metric=metric_name,
            platform=platform,
            topic=topic,
            days=days,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get(
    "/platform-comparison",
    response_model=PlatformComparisonResponse,
    responses={422: {"model": ErrorResponse}},
)
def compare_platforms(
    topic: Annotated[str, Query(min_length=2, max_length=100)] = "cost-of-living",
) -> PlatformComparisonResponse:
    return analytics_service.compare_platforms(topic=topic)


@router.get("/top-terms", response_model=TopTermsResponse)
def get_top_terms(
    platform: PlatformName | None = None,
    limit: Annotated[int, Query(ge=1, le=20)] = 10,
) -> TopTermsResponse:
    return analytics_service.get_top_terms(platform=platform, limit=limit)


@router.get("/term-sentiment-ranking", response_model=TermSentimentRankingResponse)
def get_term_sentiment_ranking(
    platform: PlatformName | None = None,
    limit: Annotated[int, Query(ge=1, le=20)] = 10,
) -> TermSentimentRankingResponse:
    return analytics_service.get_term_sentiment_ranking(platform=platform, limit=limit)
