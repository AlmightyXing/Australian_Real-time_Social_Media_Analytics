from app.schemas.datasets import DatasetItem, DatasetListResponse


class DatasetService:
    """Temporary dataset catalog exposed to notebook users."""

    def list_datasets(self) -> DatasetListResponse:
        return DatasetListResponse(
            items=[
                DatasetItem(
                    id="australia-food-drink-posts",
                    platform="reddit",
                    description="Food and drink related social posts linked to Australia for analytics and sentiment comparison.",
                    update_mode="stream",
                    example_topics=["coffee", "bubble tea", "pizza"],
                ),
                DatasetItem(
                    id="cross-platform-food-drink",
                    platform="mastodon",
                    description="Cross-platform social posts from Reddit, Mastodon, and BlueSky for food/drink term analytics.",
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

