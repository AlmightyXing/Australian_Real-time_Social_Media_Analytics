<!--
COMP90024 Assignment 2 - Team 18
Team members:
- Xingyu Chen - 1690300
- Junwei Huang - 1696246
- Zijun Xing - 1659029
- Chenbing Zhao - 1681927
- Xiaohan Deng - 1166088
-->

# Fission Skeleton

Use this folder for:

- function source code
- environments
- packages
- HTTP / timer / message triggers
- specs for reproducible deployment

## Core Components
### **harvesters_medias.py**  
The "front-line" collector responsible for reaping unstructured data related to "Food" and "Cost of Living" in Australia.

- GDELT GKG 2.0: Implements a stream-parsing logic to process 15-minute GKG updates. It extracts key reports through V2THEMES and identifies regional relevance.

- BlueSky & Mastodon: Continuously polls APIs using a "Broad Search & Memory Filter" strategy to maximize recall while strictly adhering to API rate limits.

- Feature Engineering:

    - City Recognition: Automatically tags records with location_hint (e.g., Melbourne, Sydney) using regex boundary matching (\b).

    - Sentiment Analysis: Integrates the TextBlob engine to calculate real-time polarity scores for each post.

    - Keyword Extraction: Dynamically identifies food and beverage categories based on an external keywords.json configuration.

### **harvesters_bom.py**  
Fetches high-authority climate data from the Australian Bureau of Meteorology (BoM).

- **Data Source**: Connects to BoM's Daily Weather Observations (DWO) CSV service.

- **Backfill Capability**: Supports retroactively fetching up to 30 days of historical daily summaries, including maximum/minimum temperatures and total rainfall.

- **Station Coverage**: Specifically targets core observation stations in Melbourne, Sydney, Brisbane, Perth, and Hobart.

### **ingest.py**  
Acts as the centralized gateway for data standardization and persistence. Following a recent architectural update, it now hosts the Middleware logic.

- **Unified Mapping (Integrated Middleware)**: Standardizes inconsistent headers from various sources (e.g., mapping BoM's max_temp and Social Media's created_at into a unified schema) before indexing into Elasticsearch.

- **Physical Deduplication**: Utilizes post_id as the document ID in Elasticsearch to ensure that overlapping harvest cycles do not result in duplicate entries.

- **Dual-Index Strategy**:

    - *social_food_posts*: Stores enriched media content.

    - *bom_weather*: Stores official climate summaries for cross-reference.

## Deployment & Operations
### **Dependency Management (requirements.txt)**  
The system requires the following core libraries within the Fission environment:
    - requests
    - beautifulsoup4
    - textblob
    - elasticsearch>=8.0.0

### **Resource Configuration (specs/)**  
 - Function Specifications (function-harvester.yaml):

    - Timeout: Configured to 300s to prevent premature termination during GDELT ZIP decompression.

- Trigger Specifications (timetrigger-harvesters.yaml):

    - medias-timer: Triggers every 15 minutes (UTC cycle).

    - bom-timer: Triggers daily at UTC 23:05 and 05:05 (aligned with AEST 9 AM & 3 PM updates).

### Offline AI Model Deployment
To ensure stability in the NeCTAR cloud environment, NLTK models are pre-packaged:

- Models are downloaded locally into the functions/harvesters/nltk_data folder.

- The DataStanderdizer class explicitly points nltk.data.path to this local directory.

- This strategy eliminates external network dependencies and reduces cold-start specialization time by ~80%.

### Deployment Command
Apply all specifications and synchronize with the Fission cluster:

    - $ fission spec apply

    - $ fission fn list
    - $ fission tt list

## Key Features Recap
- Logic-Configuration Decoupling: All keywords and city filters are managed via keywords.json, allowing policy updates without modifying Python code.

- Resilient Streaming: Native CSV streaming replaces Pandas to maintain a low memory footprint during heavy GDELT processing.

- Data Enrichment: Automatically cross-references social posts with historical weather data based on timestamp and location during the ingestion phase.

**Note**: This architecture has been validated on the NeCTAR Kubernetes cluster.