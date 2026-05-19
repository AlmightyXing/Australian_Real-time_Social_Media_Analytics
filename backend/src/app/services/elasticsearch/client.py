"""
COMP90024 Assignment 2 - Team 18
Team members:
- Xingyu Chen - 1690300
- Junwei Huang - 1696246
- Zijun Xing - 1659029
- Chenbing Zhao - 1681927
- Xiaohan Deng - 1166088
"""

class ElasticSearchRepository:
    """Placeholder abstraction for search and aggregation queries."""

    def __init__(self, url: str, index_name: str) -> None:
        self.url = url
        self.index_name = index_name

    def summary_query_shape(
        self,
        *,
        platform: str | None = None,
        topic: str | None = None,
        days: int = 7,
    ) -> dict:
        """Return a placeholder query shape for future summary aggregations."""
        return {
            "index": self.index_name,
            "filters": {
                "platform": platform,
                "topic": topic,
                "days": days,
            },
            "aggregations": ["post_count", "average_sentiment", "unique_authors"],
        }

    def trend_query_shape(
        self,
        *,
        metric: str,
        platform: str | None = None,
        topic: str | None = None,
        days: int = 7,
    ) -> dict:
        """Return a placeholder query shape for future time-series analytics."""
        return {
            "index": self.index_name,
            "metric": metric,
            "filters": {
                "platform": platform,
                "topic": topic,
                "days": days,
            },
            "aggregation": "date_histogram",
        }

    def platform_comparison_query_shape(self, *, topic: str) -> dict:
        """Return a placeholder query shape for future platform comparison queries."""
        return {
            "index": self.index_name,
            "filters": {"topic": topic},
            "group_by": "platform",
            "aggregations": ["post_count", "average_sentiment"],
        }

    def top_terms_query_shape(self, *, platform: str | None = None, size: int = 10) -> dict:
        return {
            "index": self.index_name,
            "filters": {"platform": platform},
            "query_file": "database/queries/top_terms.json",
            "size": size,
        }

    def term_sentiment_query_shape(self, *, platform: str | None = None, size: int = 10) -> dict:
        return {
            "index": self.index_name,
            "filters": {"platform": platform},
            "query_file": "database/queries/term_sentiment_ranking.json",
            "size": size,
        }
