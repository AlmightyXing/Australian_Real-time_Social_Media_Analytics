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

def main():
    logger.info("---[Ingest] Ingest Function Trigger---")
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
        # Save data in weather repository
        logger.info("[Ingest] Start recording weather records...")
        for post in post_data:
            post_date = post.get("date")
            standard_date = format_date(post_date)
            post["date"] = standard_date
            post_loc = post.get("city")
            post_id = f"{post_loc}_{standard_date}".replace(" ", "_").lower()
            ses = es.index(index="bom_weather", id=post_id, document=post)
        logger.info(f"[Ingest] Weather info {post_id} recorded successfully.")

        return {
            "status": "success",
            "es_result":ses['result'],
            "id": ses['_id']
        }, 201
    
    except Exception as e:
        # Print error info
        logger.error(f"[Ingest Error] Fail to ingest data: {str(e)}")
        return f"Internal Server Error: {str(e)}", 500