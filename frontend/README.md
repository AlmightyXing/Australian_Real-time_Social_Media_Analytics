<!--
COMP90024 Assignment 2 - Team 18
Team members:
- Xingyu Chen - 1690300
- Junwei Huang - 1696246
- Zijun Xing - 1659029
- Chenbing Zhao - 1681927
- Xiaohan Deng - 1166088
-->

# Frontend

The frontend for the assignment is a Jupyter Notebook interface. It consumes FastAPI REST endpoints and does not connect directly to Elasticsearch.

## Notebook

- `frontend_starter.ipynb` - final integrated presentation notebook. It includes the main food/drink, sentiment, weather, city, platform, time trend, and Melbourne free-transport analyses.

Older individual/starter notebooks have been removed to keep the final frontend folder focused.

## Run

Start or port-forward the FastAPI backend so it is available at:

```text
http://127.0.0.1:8000
```

Then open:

```powershell
jupyter notebook frontend
```

The notebooks expect:

```python
API_BASE_URL = "http://127.0.0.1:8000"
```

Do not set `API_BASE_URL` to the Elasticsearch port `9200`; notebooks should call FastAPI endpoints such as `/api/dataframe`.

## Report Charts

Some notebook cells save local chart images such as `chart10a_transport_volume.png`. These files are for report writing only and are ignored by Git via:

```text
frontend/chart*.png
```

Do not commit generated chart images unless the team intentionally decides to include report assets.
