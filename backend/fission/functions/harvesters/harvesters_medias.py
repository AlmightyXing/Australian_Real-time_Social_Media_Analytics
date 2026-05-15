"""
Team:COMP90024 Team 18
Student1:Xingyu Chen - 1690300
Student2:Junwei Huang - 1696246
Student3:Name - ID
Student4:Name - ID
Student5:Name - ID
"""

import logging
import requests
import json
import nltk
import os
import zipfile
import csv
import io
import re
from datetime import datetime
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
INGEST_FUNCTION_PATH = "http://router.fission.svc.cluster.local/ingest-data" # THIS SHOULD BE THE SAME AS THE URL IN YAML FILE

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
        keyword_dir = os.path.dirname(__file__)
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
    
class DataHarvester:
    def __init__(self):
        self.standerdizer = DataStanderdizer()

        # ========== Mastodon ==========
        # Get token from env
        MASTODON_INSTANCE = [
            "https://aus.social",
            "https://mastodon.au",
            "https://mstdn.au",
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
        # ========== GDELT ==========


    def fetch_mastodon(self):
        logger.info(f"[Mastodon] Fetching Data...")
        headers = {"Authorization": f"Bearer {self.mastodon_token}"}
        MASTODON_QUIRES = ["food", "restaurant", "eats", "dining", "BBQ", "cost of living"]

        results = []
        for instance in self.mastodon_instance:
            try:
                logger.info(f"[Mastodon] Start fetching data from {instance}")
                for q in TARGET_TAGS:
                    # Implementation for fetching Mastodon data would go here
                    params = {
                        "local": False,
                        "limit": 40,
                    }
                    response = requests.get(
                        f"{instance}/api/v1/timelines/tag/{q}",
                        headers=headers,
                        params=params,
                        timeout=40
                    )
                    response.raise_for_status()
                    posts = response.json()

                    for post in posts:
                        # 1. Clean the post into pure text
                        matched_city = "Australia"
                        soup = BeautifulSoup(post['content'], 'html.parser')
                        clean_text = soup.get_text()
                        for city in CITIES:
                            if city.lower() in clean_text.lower():
                                matched_city = city
                                break
                        # if matched_city == "Australia":
                        #     continue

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

        return results
        
    def fetch_bluesky(self):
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
        except Exception as e:
            logger.error(f" Bluesky Auth failed: {e}")
            return []
        
        # Start Fetching
        logger.info(f"[BlueSky] Authorization successful, now start fetching...")
        headers = {"Authorization": f"Bearer {token}"}
        search_url = "https://bsky.social/xrpc/app.bsky.feed.searchPosts"

        results = []

        for q in TARGET_TAGS:
            try:
                params = {"q":q, "limit": 20}
                res = requests.get(search_url, headers=headers, params=params, timeout=10)
                res.raise_for_status()
                posts = res.json().get("posts", []) 

                for post in posts:
                    # 1. Clean the post into pure text
                    record = post.get("record", {})
                    clean_text = record.get('text', '')

                    # 2. Match cities and topics
                    matched_city = "Australia"
                    for city in CITIES:
                        if city.lower() in clean_text.lower():
                            matched_city = city
                            break
                    if matched_city == "Australia":
                        continue
                    
                    # 3. Standardize the output
                    standardized_entry = self.standerdizer.format_standerdization(
                    platform = 'BlueSky',
                    source = 'bsky.social',
                    post_id = post.get('cid', 'unknown'),
                    text = clean_text,
                    created_at = record.get('createdAt', datetime.now().isoformat()),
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
        
        return results


    def fetch_gdelt(self):
        logger.info(f"[GDELT] Fetching Data...")
        url = "http://data.gdeltproject.org/gdeltv2/masterfilelist.txt"
        try:
            gkg_list = requests.get(url)
            gkg_list.raise_for_status()
            lines = gkg_list.text.strip().split('\n')
            latest_gkg_url = [l for l in lines if '.gkg.csv.zip' in l][-1].split()[-1]
            logger.info(f"[GDELT] Find Latest gkg Package: {latest_gkg_url}")
        except Exception as e:
            logger.error(f" Fail to fetch gsg package: {e}")
            return []
        
        results = []
        try:
            res = requests.get(latest_gkg_url, timeout=60)
            res.raise_for_status()
            with zipfile.ZipFile(io.BytesIO(res.content)) as zip:
                with zip.open(zip.namelist()[0]) as file:
                    content = io.TextIOWrapper(file, encoding='utf-8')
                    reader = csv.reader(content, delimiter='\t')
                    
                    for art in reader:
                        if len(art) < 15:
                            continue
                        matched_city = "Australia"
                        for city in CITIES:
                            if city.upper() in art[9].upper() or city.upper() in art[8].upper():
                                matched_city = city
                                break
                        # if matched_city == "Australia":
                        #     continue
                        
                        TARGET_THEMES = ["FOOD", "COST_OF_LIVING", "RESTAURANT", "EAT", "DRINK", "GROCERY", "AGRICULTURE"]
                        if '#AS#' in art[9] and any(theme in art[8] for theme in TARGET_THEMES):
                            article_url = art[4]
                            logger.info(f"[GDELT] Scrapping content from: {article_url}")
                            web_text = self._extract_article_text(article_url)
                            clean_text = web_text if web_text else f"Themes: {art[8]}"

                            standardized_entry = self.standerdizer.format_standerdization(
                                platform = 'GDELT',
                                source = 'gdelt_gkg',
                                post_id = str(art[4]),
                                text = clean_text,
                                created_at = str(art[1]),
                                city = matched_city,
                                url = latest_gkg_url,
                                extra_counts = {
                                    "likes": 0,
                                    "replies": 0
                                }
                            )
                            results.append(standardized_entry)
                        if len(results) >= 10:
                            break

        except Exception as e:
            err_msg = f"Error fetching GDELT data: {e}"
            logger.error(err_msg)
        
        return results
    
    def _extract_article_text(self, url):
        try:
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
            resp = requests.get(url, timeout=5, headers=headers)
            resp.raise_for_status()

            soup = BeautifulSoup(resp.content, 'html.parser')

            for script_or_style in soup(["script", "style", "nav", "footer", "header"]):
                script_or_style.decompose()
            
            text = soup.get_text(separator=' ', strip=True)
            logger.info(f"[GDELT] Successfully get text from {url}")
            return text[:2000]
        except Exception as e:
            logger.warning(f"[GDELT] Skip URL {url} due to error: {e}")
            return ""

def main():
    harvester = DataHarvester()
    report = []

    # ========== Mastodon ==========
    try:
        mstd_unique_posts = {}
        logger.info("[Harvester] Start Fetching data from Mastodon...")
        mastodon_posts = harvester.fetch_mastodon()

        for post in mastodon_posts:
            post_id = post.get('post_id')
            if post_id not in mstd_unique_posts:
                requests.post(INGEST_FUNCTION_PATH, json=post, timeout=30)
                mstd_unique_posts[post_id] = post
        report.append(f"[Mastodon]: Fetched {len(mastodon_posts)} posts")
    
    except Exception as e:
        mstd_err = f"[Error]: Mastodon harvesting: {e}"
        logger.error(mstd_err)
        report.append(mstd_err)

    # ========== BlueSky ==========
    try:
        bs_unique_posts = {}
        logger.info("[Harvester] Start Fetching data from BlueSky...")
        bs_posts = harvester.fetch_bluesky()

        for post in bs_posts:
            post_id = post.get('post_id')
            if post_id not in bs_unique_posts:
                requests.post(INGEST_FUNCTION_PATH, json=post, timeout=30)
                bs_unique_posts[post_id] = post
        report.append(f"[BlueSky]: Fetched {len(bs_posts)} posts")

    except Exception as e:
        bs_err = f"[Error]: BlueSky harvesting: {e}"
        logger.error(bs_err)
        report.append(bs_err)

    # ========== GDELT ==========
    try:
        gd_unique_posts = {}
        logger.info("[Harvester] Start Fetching data from GDELT...")
        gd_posts = harvester.fetch_gdelt()

        for post in gd_posts:
            post_id = post.get('post_id')
            if post_id not in gd_unique_posts:
                requests.post(INGEST_FUNCTION_PATH, json=post, timeout=30)
                gd_unique_posts[post_id] = post
        report.append(f"[GDELT]: Fetched {len(gd_posts)} posts")

    except Exception as e:
        gd_err = f"[Error]: GDELT harvesting: {e}"
        logger.error(gd_err)
        report.append(gd_err)

    logger.info(f"Job Finished Summary: {', '.join(report)}")
    return "\n".join(report), 200

if __name__ == "__main__":
    main()
