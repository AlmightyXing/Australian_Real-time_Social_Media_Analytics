from app.core.config import settings
from app.schemas.analytics import (
    AnalyticsCapabilitiesResponse,
    AnalyticsFilter,
    ComparisonEntry,
    PlatformComparisonResponse,
    SummaryMetric,
    SummaryResponse,
    TimeSeriesPoint,
    TrendResponse,
)
from app.services.elasticsearch.client import ElasticSearchRepository


class AnalyticsService:
    """Temporary notebook-facing analytics contract with mock data."""

    supported_metrics = {"post_count", "average_sentiment"}
    supported_platforms = {"reddit", "mastodon", "bluesky", "gdelt"}

    def __init__(self) -> None:
        self.repository = ElasticSearchRepository(
            url=settings.elasticsearch_url,
            index_name=settings.elasticsearch_index,
        )

    def get_capabilities(self) -> AnalyticsCapabilitiesResponse:
        return AnalyticsCapabilitiesResponse(
            supported_platforms=sorted(self.supported_platforms),
            supported_metrics=sorted(self.supported_metrics),
            default_lookback_days=7,
        )

    def get_summary(
        self,
        *,
        platform: str | None = None,
        topic: str | None = None,
        days: int | None = 7,
    ) -> SummaryResponse:
        _query_shape = self.repository.summary_query_shape(
            platform=platform,
            topic=topic,
            days=days or 7,
        )
        filters = AnalyticsFilter(platform=platform, topic=topic, days=days)
        return SummaryResponse(
            filters=filters,
            metrics=[
                SummaryMetric(
                    name="post_count",
                    value=1280,
                    unit="posts",
                    description="Number of matched posts in the selected window.",
                ),
                SummaryMetric(
                    name="average_sentiment",
                    value=0.31,
                    unit="score",
                    description="Average sentiment score across matched content.",
                ),
                SummaryMetric(
                    name="unique_authors",
                    value=412,
                    unit="accounts",
                    description="Approximate number of unique contributing accounts.",
                ),
            ],
        )

    def get_trend(
        self,
        *,
        metric: str,
        platform: str | None = None,
        topic: str | None = None,
        days: int = 7,
    ) -> TrendResponse:
        if metric not in self.supported_metrics:
            supported = ", ".join(sorted(self.supported_metrics))
            raise ValueError(f"Unsupported metric '{metric}'. Supported metrics: {supported}")

        _query_shape = self.repository.trend_query_shape(
            metric=metric,
            platform=platform,
            topic=topic,
            days=days,
        )
        filters = AnalyticsFilter(platform=platform, topic=topic, days=days)
        points = [
            TimeSeriesPoint(timestamp="2026-04-26", value=120.0),
            TimeSeriesPoint(timestamp="2026-04-27", value=154.0),
            TimeSeriesPoint(timestamp="2026-04-28", value=143.0),
            TimeSeriesPoint(timestamp="2026-04-29", value=188.0),
            TimeSeriesPoint(timestamp="2026-04-30", value=201.0),
            TimeSeriesPoint(timestamp="2026-05-01", value=176.0),
            TimeSeriesPoint(timestamp="2026-05-02", value=214.0),
        ]
        return TrendResponse(metric=metric, filters=filters, points=points[:days])

    def compare_platforms(self, *, topic: str) -> PlatformComparisonResponse:
        _query_shape = self.repository.platform_comparison_query_shape(topic=topic)
        return PlatformComparisonResponse(
            topic=topic,
            items=[
                ComparisonEntry(platform="reddit", posts=540, average_sentiment=0.21),
                ComparisonEntry(platform="mastodon", posts=310, average_sentiment=0.38),
                ComparisonEntry(platform="bluesky", posts=430, average_sentiment=0.34),
            ],
        )

