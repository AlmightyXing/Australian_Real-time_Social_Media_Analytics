<!--
COMP90024 Assignment 2 - Team 18
Team members:
- Xingyu Chen - 1690300
- Junwei Huang - 1696246
- Zijun Xing - 1659029
- Chenbing Zhao - 1681927
- Xiaohan Deng - 1166088
-->

# Database

This folder contains Elasticsearch resources for the COMP90024 Team 18 food/drink analytics project.

## Active Index

The active social-media index used by the FastAPI notebook backend is:

```text
social_food_posts
```

The index stores processed food/drink social and news records from BlueSky, Mastodon, and GDELT. Documents include platform metadata, post text, extracted food/drink terms, sentiment scores, engagement counts, city labels, and weather fields where available.

## Folder Structure

```text
database/
|-- mappings/
|   `-- social_food_posts_mapping.json
|-- queries/
|   |-- top_terms.json
|   |-- term_sentiment_ranking.json
|   |-- sentiment_by_platform.json
|   |-- sentiment_by_location.json
|   |-- restaurant_frequency_melbourne_before_after.json
|   `-- ...
|-- scripts/
|   |-- create_index.py
|   `-- insert_sample.py
`-- README.md
```

## Mapping

`database/mappings/social_food_posts_mapping.json` defines the main social-food post fields, including:

- `platform`
- `source`
- `post_id`
- `text`
- `created_at`
- `city`
- `food_terms`
- `drink_terms`
- `all_terms`
- `sentiment_score`
- `sentiment_label`
- `like_count`
- `reply_count`
- `min_temperature`
- `max_temperature`
- `rainfall`
- `url`

## Queries

The query files support notebook and report analysis, including:

- top food/drink term frequency
- term sentiment ranking
- platform comparison
- city/location comparison
- weather-aware term analysis
- Melbourne restaurant/free-transport before/after comparison

## Configuration

Scripts use environment variables and do not store credentials:

```bash
export ES_URL="https://127.0.0.1:9200"
export ES_USER="elastic"
export ES_PASSWORD="<password>"
export ES_INDEX_NAME="social_food_posts"
```

For local testing through Kubernetes port-forwarding:

```bash
kubectl port-forward service/elasticsearch-es-http -n elastic 9200:9200
```

Then run:

```bash
python database/scripts/create_index.py
python database/scripts/insert_sample.py
```

## Melbourne Free-Transport Query

`database/queries/restaurant_frequency_melbourne_before_after.json` supports the event-based Melbourne restaurant/food analysis.

Comparison windows:

- Before free public transport: `2025-01-01` to `2026-03-30`
- After free public transport: `2026-04-01` to `2026-05-13`
- `2026-03-31` is treated as a transition day and excluded

Because the windows have different lengths, compare daily frequency rather than raw totals:

- `before_frequency = before_doc_count / 454`
- `after_frequency = after_doc_count / 43`

## Notes

Large harvested datasets should not be committed to the repository. Keep only mappings, queries, scripts, and small sample data needed to understand or test the system.
