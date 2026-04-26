class ElasticSearchRepository:
    """Placeholder abstraction for search and aggregation queries."""

    def __init__(self, url: str, index_name: str) -> None:
        self.url = url
        self.index_name = index_name
