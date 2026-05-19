"""
COMP90024 Assignment 2 - Team 18
Team members:
- Xingyu Chen - 1690300
- Junwei Huang - 1696246
- Zijun Xing - 1659029
- Chenbing Zhao - 1681927
- Xiaohan Deng - 1166088
"""

from app.schemas.datasets import DatasetItem, DatasetListResponse


class DatasetService:
    """Temporary dataset catalog exposed to notebook users."""

    def list_datasets(self) -> DatasetListResponse:
        return DatasetListResponse(
            items=[
                DatasetItem(
                    id="australia-food-drink-posts",
                    platform="bluesky",
                    description="Food and drink related social posts linked to Australia for analytics and sentiment comparison.",
                    update_mode="stream",
                    example_topics=["coffee", "bubble tea", "pizza"],
                ),
                DatasetItem(
                    id="cross-platform-food-drink",
                    platform="mastodon",
                    description="Cross-platform records from BlueSky, Mastodon, and GDELT for food/drink term analytics.",
                    update_mode="stream",
                    example_topics=["burger", "chips", "iced coffee"],
                ),
                DatasetItem(
                    id="gdelt-lifestyle-reference",
                    platform="gdelt",
                    description="Reference news/event data that may later be joined with social discussion trends.",
                    update_mode="batch",
                    example_topics=["food trend", "consumer sentiment", "lifestyle"],
                ),
            ]
        )

