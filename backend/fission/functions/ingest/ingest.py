from flask import request
from elasticsearch import Elasticsearch
import datetime
import os
import json

ES_URL = "https://elasticsearch-es-http.elastic.svc.cluster.local:9200"

def main():
    print("---[DEBUG] Ingest Function Trigger---")
    try:
        ES_PATH = "/secrets/default/es-secrets/password"
        if os.path.exists(ES_PATH):
            with open(ES_PATH, 'r') as f:
                ES_PASSWORD = f.read().strip()
        else:
            return "Password Doesn't Exist", 500
        
        es = Elasticsearch(
                [ES_URL], 
                basic_auth=("elastic", ES_PASSWORD), 
                verify_certs=False,
                request_timeout=5
            )
    except Exception as e:
        return f"Authentication failed: {str(e)}", 500
    
    try:
        # Get JSON data
        post_data = request.get_json()
        if not post_data:
            return "Error: No JSON data received", 400
        # Set timestamp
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
        print(f"[Ingest Error] Fail to ingest data: {str(e)}")
        return f"Internal Server Error: {str(e)}", 500
    
    # This is used for updating code information