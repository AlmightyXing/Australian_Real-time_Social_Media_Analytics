# Database

This folder contains ElasticSearch-related resources for the COMP90024 Assignment 2 project.

The ElasticSearch component is used for data management and analytics for the project topic:

"What foods/drinks are mentioned the most in social media and which ones do people like the most?"

## ElasticSearch index

The current test index name is:

~~~text
australia_food_drink_posts
~~~

This index stores social media posts related to food and drinks. Each document may include platform information, post text, extracted food/drink terms, sentiment score, and engagement counts.

## Folder structure

~~~text
database/
├── index-templates/
├── mappings/
│   └── social_food_posts_mapping.json
├── queries/
│   ├── top_terms.json
│   └── term_sentiment_ranking.json
├── scripts/
│   ├── create_index.py
│   └── insert_sample.py
└── README.md
~~~

Sample data is stored in:

~~~text
data/sample_posts.json
~~~

## Files

### Mapping

`database/mappings/social_food_posts_mapping.json`

This file defines the ElasticSearch mapping for the social media food/drink post index.

Main fields include:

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
- `temperature`
- `rainfall`
- `max_temperature`
- `rainfall`
- `url`

### Queries

`database/queries/top_terms.json`

This query returns the most frequently mentioned food/drink terms using a terms aggregation on `all_terms`.

`database/queries/term_sentiment_ranking.json`

This query ranks food/drink terms by their average sentiment score.

### Scripts

`database/scripts/create_index.py`

This script creates the ElasticSearch index using the mapping file.

`database/scripts/insert_sample.py`

This script inserts sample social media post data from `data/sample_posts.json` into the ElasticSearch index.

## Configuration

The scripts do not store ElasticSearch credentials directly in the code.

Before running the scripts, set the following environment variables:

~~~bash
export ES_URL="https://127.0.0.1:9200"
export ES_USER="your_elasticsearch_username"
export ES_PASSWORD="your_elasticsearch_password"
export ES_INDEX_NAME="australia_food_drink_posts"
~~~

For local testing through `kubectl port-forward`, `ES_URL` can usually stay as:

~~~bash
https://127.0.0.1:9200
~~~

Do not commit real passwords, tokens, or credentials into the repository.

## Tested workflow

The current ElasticSearch workflow has been tested through Kubernetes port-forwarding:

~~~bash
kubectl port-forward service/elasticsearch-es-http -n elastic 9200:9200
~~~

Then, after setting the required environment variables, the scripts can be run with:

~~~bash
python database/scripts/create_index.py
python database/scripts/insert_sample.py
~~~

The sample data was successfully inserted and queried using the provided ElasticSearch query files.

## Notes

The current sample data is only for testing the ElasticSearch mapping, insertion script, and analytics queries.

When the final cleaned social media dataset is ready, the same index structure and query logic can be reused or extended for the real dataset.

## Weather-related fields

To support the weather-aware food/drink analysis, each social media post may also include the following weather-related fields after matching the post with official weather data by `city` and `created_at`.

Required weather-related fields:

- `temperature`: numeric temperature value, stored as `float`.
- `rainfall`: numeric rainfall value, stored as `float`.
- `max_temperature`: maximum daily temperature, stored as `float`.
- `rainfall`: daily rainfall value in millimetres, stored as `float`.

These fields are currently included in `data/sample_posts.json` as sample values only. The sample weather values are not real BOM observations. In the final pipeline, these fields should be populated from the selected official weather data source.

## Additional weather-aware queries

`database/queries/top_terms_by_max_temperature.json`

This query groups social media posts by numeric `max_temperature` ranges, then returns the most frequently mentioned food/drink terms within each temperature range. It can support analysis such as whether cold drinks are discussed more often in warmer weather.

`database/queries/top_terms_by_rainfall.json`

This query groups social media posts by numeric `rainfall` ranges, then returns the most frequently mentioned food/drink terms within each rainfall range. It can support analysis such as whether comfort food or hot drinks are discussed more often during rainy conditions.

## Data format reminder

When cleaning or transforming raw data from different platforms, the final documents written into Elasticsearch should follow the structure shown in `data/sample_posts.json` and the field types defined in `database/mappings/social_food_posts_mapping.json`.

For weather-aware analysis, the final cleaned documents should include:

- `city`
- `created_at`
- `all_terms`
- `sentiment_score`
- `temperature`
- `rainfall`
- `max_temperature`
- `rainfall`

If `city` is only `Australia`, city-level and weather-aware analysis will be limited. For better results, `city` should be as specific as possible, such as `Melbourne`, `Sydney`, `Brisbane`, `Perth`, or `Hobart`.

## Additional platform and location queries

`database/queries/top_terms_by_platform.json`

This query groups social media posts by `platform`, then returns the most frequently mentioned food/drink terms within each platform. It supports platform difference analysis, such as comparing Mastodon, BlueSky, GDELT or other platforms.

`database/queries/sentiment_by_platform.json`

This query groups social media posts by `platform`, then calculates the average sentiment score and sentiment label distribution for each platform. It can help identify which platform contains more positive or negative food/drink discussions.

`database/queries/top_terms_by_location.json`

This query groups social media posts by `city`, then returns the most frequently mentioned food/drink terms within each location. It supports geographical preference analysis across Australian cities.

`database/queries/sentiment_by_location.json`

This query groups social media posts by `city`, then calculates the average sentiment score and sentiment label distribution for each location. It can support analysis of whether food/drink preferences are more positive or negative in different cities.

For city-level analysis, `city` should be as specific as possible, such as `Melbourne`, `Sydney`, `Brisbane`, `Perth`, or `Hobart`, instead of only `Australia`.

## Restaurant frequency before and after free public transport

`database/queries/restaurant_frequency_melbourne_before_after.json`

This query supports the event-based restaurant analysis for Melbourne. It filters social media posts to `city = Melbourne` and searches for restaurant-related mentions in `text` and `all_terms`.

The query compares two periods:

- Before free public transport: `2025-01-01` to `2026-03-30`
- After free public transport: `2026-04-01` to `2026-05-13`

The transition day `2026-03-31` is excluded.

Because the before and after periods have different lengths, the results should be compared using daily mention frequency rather than raw total counts:

- `before_frequency = before_free_transport.doc_count / 454`
- `after_frequency = after_free_transport.doc_count / 43`

This query can be used to examine whether restaurant-related discussion frequency increased after the introduction of free public transport in Melbourne.
