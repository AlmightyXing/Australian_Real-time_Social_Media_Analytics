"""
COMP90024 Assignment 2 - Team 18
Team members:
- Xingyu Chen - 1690300
- Junwei Huang - 1696246
- Zijun Xing - 1659029
- Chenbing Zhao - 1681927
- Xiaohan Deng - 1166088
"""

import logging
import requests
import json
import nltk
import os
import re
import time
from datetime import datetime, timedelta
from textblob import TextBlob
from bs4 import BeautifulSoup

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%dT%H:%M:%S'
)
logger = logging.getLogger(__name__)

logger.info(">>> [System] Media Harvester Loading...")

FISSION_ROUTER_URL = os.getenv("FISSION_ROUTER", "http://router.fission.svc.cluster.local")
INGEST_FUNCTION_PATH = "http://router.fission.svc.cluster.local/ingest-backfill" # THIS SHOULD BE THE SAME AS THE URL IN YAML FILE
STOP_DATE = datetime.now() - timedelta(days=400)

FOOD_KEYWORD = ['meat', 'pie', 'vegemite', 'brunch', 'parma', 'seafood']
DRINK_KEYWORD = ['beer','wine', 'coffee', 'shiraz']
CITIES = ['Melbourne', 'Sydney', 'Brisbane', 'Perth', 'Hobart']
TARGET_TAGS = [
    "food", "restaurant", "eats", "dining", "BBQ", "costofliving",
    "Melbourne food", "Melbourne restaurant", "Melbourne eats", "Melbourne dining", "Melbourne BBQ", "Melbourne costofliving",
    "Sydney food", "Sydney restaurant", "Sydney eats", "Sydney dining", "Sydney BBQ", "Sydney cost of living",
    "Brisbane food", "Brisbane restaurant", "Brisbane eats", "Brisbane dining", "Brisbane BBQ", "Brisbane costofliving",
    "Perth food", "Perth restaurant", "Perth eats", "Perth dining", "Perth BBQ", "Perth costofliving",
    "Hobart food", "Hobart restaurant", "Hobart eats", "Hobart dining", "Hobart BBQ", "Hobart costofliving"
]

def read_secret(name, key):
    path = f"/secrets/default/{name}/{key}"
    if os.path.exists(path):
        with open(path, 'r') as f:
            return f.read().strip()
    return None

class DataStanderdizer:
    def __init__(self):
        keyword_dir = os.path.dirname(os.path.abspath(__file__))
        logger.info(f"[Init] Find function path: {keyword_dir}")
        json_path = os.path.join(keyword_dir, "keywords.json")
        nltk_path = os.path.join(keyword_dir, "nltk_data")
        # Loading local nltk data
        nltk.data.path.append(nltk_path)

        # Mapping keywords dictionary
        try:
            with open(json_path, 'r', encoding='utf-8') as file:
                data = json.load(file)
                self.food_list = data.get('food', [])
                self.drink_list = data.get('drink', [])
        except Exception as e:
            logger.error(f" Failed to load \'keywords.json\': {e}")
            self.food_list, self.drink_list = FOOD_KEYWORD, DRINK_KEYWORD

        if self.food_list:
            self.food_pattern = re.compile(r'\b(' + '|'.join(map(re.escape, self.food_list)) + r')', re.IGNORECASE) 
        if self.food_list:
            self.drink_pattern = re.compile(r'\b(' + '|'.join(map(re.escape, self.drink_list)) + r')', re.IGNORECASE)

    @staticmethod
    def analyze_sentiment(text):
        try:
            analysis = TextBlob(text)
            score = analysis.sentiment.polarity
            label = 'positive' if score > 0 else 'negative' if score < 0 else 'neutral'
            return score, label
        except Exception as e:
            logger.error(f" Sentiment Analysis Failed: {e}")
            return 0.0, 'neutral'
    
    def extract_keywords(self, text):
        food_found = list(set(self.food_pattern.findall(text)))
        drink_found = list(set(self.drink_pattern.findall(text)))
        return food_found, drink_found
    
    def format_standerdization(self, platform, source, post_id, text, created_at, city, url="", extra_counts={}):
        
        sentiment_scr, sentiment_lab = self.analyze_sentiment(text)
        food_terms, drink_terms = self.extract_keywords(text) 

        return {
            "platform": platform,
            "source": source,
            "post_id": str(post_id),
            "text": text,
            "created_at": created_at,
            "city": city,

            "food_terms": food_terms,
            "drink_terms": drink_terms,
            "all_terms": food_terms + drink_terms,

            "sentiment_score": float(sentiment_scr),
            "sentiment_label": sentiment_lab,

            "like_count": extra_counts.get('likes', 0),
            "reply_count": extra_counts.get('replies', 0),

            "url": url,
        }
    
class BackfillHarvester:
    def __init__(self):
        self.standerdizer = DataStanderdizer()

        # ========== Mastodon ==========
        # Get token from env
        MASTODON_INSTANCE = [
            "https://aus.social",
            "https://mastodon.au",
            "https://me.dm"
        ]
        self.mastodon_token = read_secret("mastodon-secrets", "token")
        if not self.mastodon_token:
            logger.warning(" Mastodon's Token doesn't exist.")
        # Select local instance
        self.mastodon_instance = os.getenv("MASTODON_INSTANCE", MASTODON_INSTANCE)

        # ========== BlueSky ==========
        self.bsky_handle = read_secret("bsky-secrets", "handle")
        self.bsky_password = read_secret("bsky-secrets", "password")
        if not self.bsky_handle or not self.bsky_password:
            logger.warning(" BlueSky's Handle doesn't exist.")

    def fetch_mastodon(self, max_id=None):
        logger.info(f"[Mastodon] Fetching Backfill Data...")
        headers = {"Authorization": f"Bearer {self.mastodon_token}"}
        params = {
                        "local": False,
                        "limit": 40,
                    }
        if max_id:
            params["max_id"] = max_id
        MASTODON_QUIRES = ["food", "restaurant", "eats", "dining", "BBQ", "cost of living"]

        results = []
        new_max_id = {}
        for instance in self.mastodon_instance:
            try:
                logger.info(f"[Mastodon] Start fetching data from {instance}")
                if instance not in new_max_id:
                    new_max_id[instance] = {}
                
                for q in TARGET_TAGS:
                    # Implementation for fetching Mastodon data would go here
                    response = requests.get(
                        f"{instance}/api/v1/timelines/tag/{q}",
                        headers=headers,
                        params=params,
                        timeout=40
                    )
                    response.raise_for_status()
                    posts = response.json()
        
                    for post in posts:
                        new_max_id[instance][q] = post['id']
                        p_date = datetime.strptime(post['created_at'], '%Y-%m-%dT%H:%M:%S.%fZ')
                        if p_date < STOP_DATE:
                            logger.info(f"[Mastodon] Find post created at {p_date} before {STOP_DATE}")
                            break
                        logger.info(f"[Mastodon] Find post created at {p_date} after {STOP_DATE}")

                        # 1. Clean the post into pure text
                        matched_city = "Australia"
                        soup = BeautifulSoup(post['content'], 'html.parser')
                        clean_text = soup.get_text()
                        for city in CITIES:
                            if city.lower() in clean_text.lower():
                                matched_city = city
                                break
                        if matched_city == "Australia":
                            continue

                        # 2. Standardize the output
                        standardized_entry = self.standerdizer.format_standerdization(
                            platform = 'Mastodon',
                            source = self.mastodon_instance,
                            post_id = post['id'],
                            text = clean_text,
                            created_at = post['created_at'],
                            city = matched_city,
                            url = post['url'],
                            extra_counts={
                                "likes": post.get('favourites_count', 0),
                                "replies": post.get('replies_count', 0)
                            }
                        )
                        results.append(standardized_entry)
            except Exception as e:
                logger.error(f"[Error] Failed fetching data from {instance}: {e}")
                continue

        logger.info(f"[Mastodon] Totally Fetched {len(results)} posts. ")
        return results, new_max_id
        
    def get_bs_token(self):
        # Get handle from BlueSky
        logger.info(f"[BlueSky] Authenticating for {self.bsky_handle}...")
        url = "https://bsky.social/xrpc/com.atproto.server.createSession"
        try:
            resp = requests.post(
                url,
                json={"identifier": self.bsky_handle, "password": self.bsky_password},
                timeout=10
            )
            resp.raise_for_status()
            token = resp.json().get("accessJwt")
            return token
        except Exception as e:
            logger.error(f" Bluesky Auth failed: {e}")
            return []

    def fetch_bluesky(self, token, cursor=None):
        # Start Fetching
        logger.info(f"[BlueSky] Authorization successful, now start fetching...")
        headers = {"Authorization": f"Bearer {token}"}
        search_url = "https://bsky.social/xrpc/app.bsky.feed.searchPosts"

        results = []
        next_cursor = {}
        

        for q in TARGET_TAGS:
            try:
                logger.info(f"[BlueSky] Start fetching tags: {q}")
                params = {"q":q, "limit": 20}
                if cursor:
                    params["cursor"] = cursor[q]
                res = requests.get(search_url, headers=headers, params=params, timeout=30)
                res.raise_for_status()
                data = res.json()
                posts = data.get("posts", []) 
                next_cursor[q] = data.get("cursor")

                for post in posts:
                    # 1. Clean the post into pure text
                    record = post.get("record", {})
                    clean_text = record.get('text', '')
                    raw_time = record.get('createdAt', STOP_DATE.isoformat())
                    p_date = datetime.strptime(raw_time[:19], '%Y-%m-%dT%H:%M:%S')
                    logger.info(f"[BlueSky] Find post created at {p_date}")
                    if p_date < STOP_DATE:
                        logger.info(f"[BlueSky] Find post created at {p_date} before {STOP_DATE}")
                        break

                    # 2. Match cities and topics
                    matched_city = "Australia"
                    for city in CITIES:
                        if city.lower() in clean_text.lower():
                            matched_city = city
                            break
                    logger.info(f"[BlueSky] Find post created at {p_date} after {STOP_DATE} from {matched_city}")
                    if matched_city == "Australia":
                        continue
                    
                    # 3. Standardize the output
                    standardized_entry = self.standerdizer.format_standerdization(
                    platform = 'BlueSky',
                    source = 'bsky.social',
                    post_id = post.get('cid', 'unknown'),
                    text = clean_text,
                    created_at = record.get('createdAt', STOP_DATE.isoformat()),
                    city = matched_city,
                    url = f"https://bsky.app/profile/{post['author']['handle']}/post/{post['uri'].split('/')[-1]}",
                    extra_counts={
                        "likes": post.get('favourites_count', 0),
                        "replies": post.get('replies_count', 0)
                        }
                    )
                    results.append(standardized_entry)
            except Exception as e:
                err_msg = f"Error searching BlueSky for {q}: {e}"
                logger.error(err_msg)
        
        logger.info(f"[BlueSky] Totally Fetched {len(results)} posts. ")
        return results, next_cursor

def main():
    harvester = BackfillHarvester()
    report = []
    
    mstd_unique_posts = set()
    bs_unique_posts = set()
    
    bs_token = harvester.get_bs_token()
    hit_limit_mstd = False
    hit_limit_bs = False
    max_id = None
    cursor = None
    bs_count = 0
    mstd_count = 0

    while True:
        # ========== Mastodon ==========
        try:
            if not hit_limit_mstd:
                logger.info("[Harvester] Start Fetching data from Mastodon...")
                mastodon_posts, max_id = harvester.fetch_mastodon(max_id)
                if mastodon_posts:
                    for post in mastodon_posts:
                        post_id = post.get('post_id')
                        if post_id not in mstd_unique_posts:
                            requests.post(INGEST_FUNCTION_PATH, json=post, timeout=30)
                            mstd_unique_posts.add(post_id)
                    logger.info("[Mastodon] Get request from ingest, continue")
                    mstd_count += len(mastodon_posts)
                else:
                    hit_limit_mstd = True
        except Exception as e:
            mstd_err = f"[Error]: Mastodon harvesting: {e}"
            logger.error(mstd_err)
            report.append(mstd_err)

        # ========== BlueSky ==========
        try:
            if not hit_limit_bs:
                logger.info("[Harvester] Start Fetching data from BlueSky...")
                bs_posts, cursor = harvester.fetch_bluesky(bs_token, cursor)
                if bs_posts:
                    for post in bs_posts:
                        post_id = post.get('post_id')
                        if post_id not in bs_unique_posts:
                            requests.post(INGEST_FUNCTION_PATH, json=post, timeout=30)
                            bs_unique_posts.add(post_id)
                    logger.info("[BlueSky] Get request from ingest, continue")
                    bs_count += len(bs_posts)
                else:
                    hit_limit_bs = True
        except Exception as e:
            bs_err = f"[Error]: BlueSky harvesting: {e}"
            logger.error(bs_err)
            report.append(bs_err)
        
        logger.info(f"[INFO] Get {bs_count + mstd_count} items, sleeping for 1s...")
        time.sleep(1)

        if hit_limit_mstd and hit_limit_bs:
            break
    report.append(f"[Mastodon]: Fetched {mstd_count} posts")
    report.append(f"[BlueSky]: Fetched {bs_count} posts")
    logger.info(f"Backfill Job Finished Summary: {', '.join(report)}")
    return "\n".join(report), 200

if __name__ == "__main__":
    main()
