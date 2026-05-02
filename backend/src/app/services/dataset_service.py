from app.schemas.datasets import DatasetItem, DatasetListResponse


class DatasetService:
    """Temporary dataset catalog exposed to notebook users."""

    def list_datasets(self) -> DatasetListResponse:
        return DatasetListResponse(
            items=[
                DatasetItem(
                    id="reddit-australia",
                    platform="reddit",
                    description="Australian subreddit posts and comments for scenario analysis.",
                    update_mode="stream",
                    example_topics=["election", "cost-of-living", "sport"],
                ),
                DatasetItem(
                    id="mastodon-australia",
                    platform="mastodon",
                    description="Posts from Australia-related Mastodon communities and servers.",
                    update_mode="stream",
                    example_topics=["weather", "politics", "climate"],
                ),
                DatasetItem(
                    id="gdelt-australia",
                    platform="gdelt",
                    description="Australia-linked news/event records for comparison with social platforms.",
                    update_mode="batch",
                    example_topics=["trade", "energy", "international-conflict"],
                ),
            ]
        )

