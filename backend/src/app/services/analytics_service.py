"""
COMP90024 Assignment 2 - Team 18
Team members:
- Xingyu Chen - 1690300
- Junwei Huang - 1696246
- Zijun Xing - 1659029
- Chenbing Zhao - 1681927
- Xiaohan Deng - 1166088
"""

from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone

from app.core.config import settings
from app.schemas.analytics import (
    AnalyticsCapabilitiesResponse,
    AnalyticsFilter,
    ComparisonEntry,
    PlatformComparisonResponse,
    SummaryMetric,
    SummaryResponse,
    TermFrequencyEntry,
    TermSentimentEntry,
    TermSentimentRankingResponse,
    TimeSeriesPoint,
    TopTermsResponse,
    TrendResponse,
)
from app.services.elasticsearch.client import ElasticSearchRepository
from app.services.sample_data_repository import SampleDataRepository


class AnalyticsService:
    """Temporary notebook-facing analytics contract with mock data."""

    supported_metrics = {"post_count", "average_sentiment"}
    supported_platforms = {"reddit", "mastodon", "bluesky", "gdelt"}

    def __init__(self) -> None:
        self.repository = ElasticSearchRepository(
            url=settings.elasticsearch_url,
            index_name=settings.elasticsearch_index,
        )
        self.sample_data = SampleDataRepository()

    def get_capabilities(self) -> AnalyticsCapabilitiesResponse:
        return AnalyticsCapabilitiesResponse(
            supported_platforms=sorted(self.supported_platforms),
            supported_metrics=sorted(self.supported_metrics | {"top_terms", "term_sentiment_ranking"}),
            default_lookback_days=7,
        )

    def _filter_posts(
        self,
        *,
        platform: str | None = None,
        topic: str | None = None,
        days: int = 7,
    ) -> list[dict]:
        posts = self.sample_data.load_posts()
        timestamps = [
            datetime.fromisoformat(post["created_at"].replace("Z", "+00:00"))
            for post in posts
        ]
        latest = max(timestamps)
        cutoff = latest - timedelta(days=days)

        results = []
        for post in posts:
            created = datetime.fromisoformat(post["created_at"].replace("Z", "+00:00"))
            if created < cutoff:
                continue
            if platform and post["platform"] != platform:
                continue
            if topic:
                haystacks = [post.get("text", ""), *post.get("all_terms", [])]
                if not any(topic.lower() in str(value).lower() for value in haystacks):
                    continue
            results.append(post)
        return results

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
        posts = self._filter_posts(platform=platform, topic=topic, days=days or 7)
        if posts:
            average_sentiment = sum(post["sentiment_score"] for post in posts) / len(posts)
            unique_authors = len({post["source"] for post in posts})
        else:
            average_sentiment = 0.0
            unique_authors = 0
        filters = AnalyticsFilter(platform=platform, topic=topic, days=days)
        return SummaryResponse(
            filters=filters,
            metrics=[
                SummaryMetric(
                    name="post_count",
                    value=float(len(posts)),
                    unit="posts",
                    description="Number of matched posts in the selected window.",
                ),
                SummaryMetric(
                    name="average_sentiment",
                    value=round(average_sentiment, 3),
                    unit="score",
                    description="Average sentiment score across matched content.",
                ),
                SummaryMetric(
                    name="unique_authors",
                    value=float(unique_authors),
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
        posts = self._filter_posts(platform=platform, topic=topic, days=days)
        buckets: dict[str, list[dict]] = defaultdict(list)
        for post in posts:
            day = post["created_at"][:10]
            buckets[day].append(post)

        points = []
        for day in sorted(buckets):
            day_posts = buckets[day]
            if metric == "post_count":
                value = float(len(day_posts))
            else:
                value = sum(post["sentiment_score"] for post in day_posts) / len(day_posts)
            points.append(TimeSeriesPoint(timestamp=day, value=round(value, 3)))
        filters = AnalyticsFilter(platform=platform, topic=topic, days=days)
        return TrendResponse(metric=metric, filters=filters, points=points)

    def compare_platforms(self, *, topic: str) -> PlatformComparisonResponse:
        _query_shape = self.repository.platform_comparison_query_shape(topic=topic)
        posts = self._filter_posts(topic=topic, days=30)
        grouped: dict[str, list[dict]] = defaultdict(list)
        for post in posts:
            grouped[post["platform"]].append(post)

        items = []
        for platform_name in sorted(grouped):
            group_posts = grouped[platform_name]
            avg = sum(post["sentiment_score"] for post in group_posts) / len(group_posts)
            items.append(
                ComparisonEntry(
                    platform=platform_name,
                    posts=len(group_posts),
                    average_sentiment=round(avg, 3),
                )
            )
        return PlatformComparisonResponse(
            topic=topic,
            items=items,
        )

    def get_top_terms(self, *, platform: str | None = None, limit: int = 10) -> TopTermsResponse:
        _query_shape = self.repository.top_terms_query_shape(platform=platform, size=limit)
        posts = self._filter_posts(platform=platform, days=30)
        counts = Counter(term for post in posts for term in post.get("all_terms", []))
        items = [
            TermFrequencyEntry(term=term, mentions=count)
            for term, count in counts.most_common(limit)
        ]
        return TopTermsResponse(platform=platform, limit=limit, items=items)

    def get_term_sentiment_ranking(
        self,
        *,
        platform: str | None = None,
        limit: int = 10,
    ) -> TermSentimentRankingResponse:
        _query_shape = self.repository.term_sentiment_query_shape(platform=platform, size=limit)
        posts = self._filter_posts(platform=platform, days=30)
        term_buckets: dict[str, list[float]] = defaultdict(list)
        for post in posts:
            for term in post.get("all_terms", []):
                term_buckets[term].append(post["sentiment_score"])

        ranked = sorted(
            (
                (
                    term,
                    sum(scores) / len(scores),
                    len(scores),
                )
                for term, scores in term_buckets.items()
            ),
            key=lambda item: item[1],
            reverse=True,
        )
        items = [
            TermSentimentEntry(
                term=term,
                average_sentiment=round(avg, 3),
                mentions=mentions,
            )
            for term, avg, mentions in ranked[:limit]
        ]
        return TermSentimentRankingResponse(
            platform=platform,
            limit=limit,
            items=items,
        )

