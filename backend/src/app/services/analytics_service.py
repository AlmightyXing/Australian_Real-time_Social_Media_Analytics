from app.schemas.analytics import (
    AnalyticsFilter,
    ComparisonEntry,
    PlatformComparisonResponse,
    SummaryMetric,
    SummaryResponse,
    TimeSeriesPoint,
    TrendResponse,
)


class AnalyticsService:
    """Temporary notebook-facing analytics contract with mock data."""

    def get_summary(
        self,
        *,
        platform: str | None = None,
        topic: str | None = None,
        days: int | None = None,
    ) -> SummaryResponse:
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
        return PlatformComparisonResponse(
            topic=topic,
            items=[
                ComparisonEntry(platform="reddit", posts=540, average_sentiment=0.21),
                ComparisonEntry(platform="mastodon", posts=310, average_sentiment=0.38),
                ComparisonEntry(platform="bluesky", posts=430, average_sentiment=0.34),
            ],
        )

