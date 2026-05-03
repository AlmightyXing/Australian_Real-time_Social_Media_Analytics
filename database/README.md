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
- `location_hint`
- `food_terms`
- `drink_terms`
- `all_terms`
- `sentiment_score`
- `sentiment_label`
- `like_count`
- `reply_count`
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
