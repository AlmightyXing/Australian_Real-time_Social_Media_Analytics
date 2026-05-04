from flask import request
from elasticsearch import Elasticsearch
import datetime
import os
import json

ES_URL = "http://elasticsearch-es-http.elastic.svc.cluster.local:9200"
ES_PASSWORD = os.getenv("ES_PASSWORD")
es = Elasticsearch([ES_URL], 
                   basic_auth=("elastic", ES_PASSWORD), 
                   verify_certs=False)


def main():
    try:
        # Get JSON data
        post_data = request.get_json()
        if not post_data:
            return "Error: No JSON data received", 400
        # Set timestamp
        post_data['ingested_at'] = datetime.datetime.now().isoformat()

        # Save in ES
        ses = es.index(index="social_food_posts", document=post_data)

        return {
            "status": "success",
            "es_result":ses['result'],
            "id": ses['_id']
        }, 201
    
    except Exception as e:
        # Print error info
        print(f"[Ingest Error] Fail to ingest data: {str(e)}")
        return f"Internal Server Error: {str(e)}", 500