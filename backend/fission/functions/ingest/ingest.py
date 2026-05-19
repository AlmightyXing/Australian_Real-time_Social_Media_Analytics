"""
COMP90024 Assignment 2 - Team 18
Team members:
- Xingyu Chen - 1690300
- Junwei Huang - 1696246
- Zijun Xing - 1659029
- Chenbing Zhao - 1681927
- Xiaohan Deng - 1166088
"""

from flask import request
from functools import lru_cache
from elasticsearch import Elasticsearch
import datetime
import os
import json
import logging

ES_URL = "https://elasticsearch-es-http.elastic.svc.cluster.local:9200"
ES_PATH = "/secrets/default/es-secrets/password"

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%dT%H:%M:%S'
)
logger = logging.getLogger(__name__)

def format_date(raw_date):
    if not raw_date:
        return None
    
    raw_date = str(raw_date).strip()

    try:
        logger.debug(f" Start formatting date: {raw_date}")
        if "T" in raw_date:
            logger.debug(f" Start formatting date with 'T': {raw_date}")
            clean_text = raw_date.split("T")[0].replace("-", "/")
            return datetime.datetime.strptime(clean_text, "%Y/%m/%d").strftime("%Y-%m-%d")

        if "/" in raw_date or "-" in raw_date:
            logger.debug(f" Start formatting date with '/' or '-': {raw_date}")
            clean_text = raw_date.replace("-", "/")
            return datetime.datetime.strptime(clean_text, "%Y/%m/%d").strftime("%Y-%m-%d")
        
        if len(raw_date) >= 8 and raw_date.isdigit():
            logger.debug(f" Start formatting date in digit: {raw_date}")
            return f"{raw_date[0:4]}-{raw_date[4:6]}-{raw_date[6:8]}"
    except Exception as e:
        logger.error(f"Failed to parse date '{raw_date}': {e}")
        return None

@lru_cache
def search_weather(city, time, es_pasword):
    weather_info = {
                    "min_temperature": "N/A",
                    "max_temperature": "N/A",
                    "rainfall": "N/A"
                }
    
    try:
        es = Elasticsearch(
                [ES_URL], 
                basic_auth=("elastic", es_pasword), 
                verify_certs=False,
                request_timeout=30
            )
    except Exception as e:
        logger.error(f"Authentication failed: {str(e)}")
        return weather_info
    
    try:
        target_date = format_date(time)
    except Exception:
        target_date = None

    logger.debug(f" Trying searching date '{target_date}' and city '{city}' in ES...")
    if target_date and city != "Australia":
        try:
            query = {
                "query": {
                    "bool": {
                        "must": [
                            {"term": {"city.keyword": city}},
                            {"term": {"date": target_date}} 
                        ]
                    }
                },
                "size": 1
            }
            res = es.search(index="bom_weather", body=query)
            if res['hits']['total']['value'] > 0:
                bom_record = res['hits']['hits'][0]['_source']
                weather_info = {
                    "min_temperature": float(bom_record.get("min_temp")),
                    "max_temperature": float(bom_record.get("max_temp")),
                    "rainfall": float(bom_record.get("rain_mm"))
                }
                logger.info("[Ingest] Found weather record, sychronized successfully.")
            else:
                logger.info(f"[Ingest] Failed finding weather record for {city} in {target_date}.")
            
        except Exception as e:
            logger.error(f"Failed to search data in ES: {e}")

    return weather_info

def main():
    logger.info("---[DEBUG] Ingest Function Trigger---")
    try:
        if os.path.exists(ES_PATH):
            with open(ES_PATH, 'r') as f:
                ES_PASSWORD = f.read().strip()
        else:
            return "Password Doesn't Exist", 500
        
        es = Elasticsearch(
                [ES_URL], 
                basic_auth=("elastic", ES_PASSWORD), 
                verify_certs=False,
                request_timeout=30
            )
    except Exception as e:
        return f"Authentication failed: {str(e)}", 500
    
    try:
        # Get JSON data
        post_data = request.get_json()
        if not post_data:
            return "Error: No JSON data received", 400
        
        ses = None
        if isinstance(post_data, list):
            # Save data in weather repository
            logger.info("[Ingest] Start recording weather records...")
            for post in post_data:
                post_date = post.get("date")
                standard_date = format_date(post_date)
                post["date"] = standard_date
                post_loc = post.get("city")
                post_id = f"{post_loc}_{standard_date}".replace(" ", "_").lower()
                ses = es.index(index="bom_weather", id=post_id, document=post)
            logger.info("[Ingest] Weather info recorded successfully.")

        else: 
            # Synchronize weather information and insert into JSON content
            platform = post_data.get("platform", "Unkown")
            city = post_data.get("city", "Australia")
            time = post_data.get("created_at", "")
            logger.info(f"[Ingest] Start sychoronizing weather data from {platform} in {city} at {time}...")
            weather_info = search_weather(city, time, ES_PASSWORD)
            logger.debug(f" Get weather_info: {weather_info}")

            # Set timestamp
            post_data.update(weather_info)
            post_data['ingested_at'] = datetime.datetime.now().isoformat()
            post_id = post_data.get('post_id')

            # Save in ES
            if post_id:
                ses = es.index(index="social_food_posts", id=post_id, document=post_data)
            else:
                ses = es.index(index="social_food_posts", document=post_data)

        return {
            "status": "success",
            "es_result":ses['result'],
            "id": ses['_id']
        }, 201
    
    except Exception as e:
        # Print error info
        logger.error(f"[Ingest Error] Fail to ingest data: {str(e)}")
        return f"Internal Server Error: {str(e)}", 500