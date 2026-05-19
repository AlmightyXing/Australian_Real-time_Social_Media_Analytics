"""
COMP90024 Assignment 2 - Team 18
Team members:
- Xingyu Chen - 1690300
- Junwei Huang - 1696246
- Zijun Xing - 1659029
- Chenbing Zhao - 1681927
- Xiaohan Deng - 1166088
"""

from pydantic import BaseModel, Field


class AnalyticsFilter(BaseModel):
    platform: str | None = Field(default=None, description="Optional platform filter.")
    topic: str | None = Field(default=None, description="Optional topic or keyword filter.")
    days: int | None = Field(
        default=None,
        description="Optional lookback window in days.",
        ge=1,
    )


class SummaryMetric(BaseModel):
    name: str
    value: float
    unit: str
    description: str


class SummaryResponse(BaseModel):
    filters: AnalyticsFilter
    metrics: list[SummaryMetric]


class TimeSeriesPoint(BaseModel):
    timestamp: str
    value: float


class TrendResponse(BaseModel):
    metric: str
    filters: AnalyticsFilter
    points: list[TimeSeriesPoint]


class ComparisonEntry(BaseModel):
    platform: str
    posts: int
    average_sentiment: float


class PlatformComparisonResponse(BaseModel):
    topic: str
    items: list[ComparisonEntry]


class AnalyticsCapabilitiesResponse(BaseModel):
    supported_platforms: list[str]
    supported_metrics: list[str]
    default_lookback_days: int


class TermFrequencyEntry(BaseModel):
    term: str
    mentions: int


class TopTermsResponse(BaseModel):
    platform: str | None
    limit: int
    items: list[TermFrequencyEntry]


class TermSentimentEntry(BaseModel):
    term: str
    average_sentiment: float
    mentions: int


class TermSentimentRankingResponse(BaseModel):
    platform: str | None
    limit: int
    items: list[TermSentimentEntry]

