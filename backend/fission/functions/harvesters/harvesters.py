"""
Team:COMP90024 Team 18
Student1:Xingyu Chen - 1690300
Student2:Name - ID
Student3:Name - ID
Student4:Name - ID
Student5:Name - ID
"""

print(">>> [System] Harvester loading...")
import requests
import json
import nltk
import os
import zipfile
import csv
import io
from datetime import datetime
from textblob import TextBlob
from bs4 import BeautifulSoup

FISSION_ROUTER_URL = os.getenv("FISSION_ROUTER", "http://router.fission.svc.cluster.local")
INGEST_FUNCTION_PATH = "http://router.fission.svc.cluster.local/ingest-data" # THIS SHOULD BE THE SAME AS THE URL IN YAML FILE
TARGET_TAGS = ['AussieFood', 'MelbourneEats', 'SydneyFood', 'AustralianProduce', 'AussieBBQ']

FOOD_KEYWORD = ['meat', 'pie', 'vegemite', 'brunch', 'parma', 'seafood']
DRINK_KEYWORD = ['beer','wine', 'coffee', 'shiraz']

def read_secret(name, key):
    path = f"/secrets/default/{name}/{key}"
    if os.path.exists(path):
        with open(path, 'r') as f:
            return f.read().strip()
    return None

class DataStanderdizer:
    def __init__(self):
        try:
            nltk.data.find('tokenizers/punkt')
        except LookupError:
            nltk.download('punkt')
            nltk.download('brown')

    @staticmethod
    def analyze_sentiment(text):
        analysis = TextBlob(text)
        score = analysis.sentiment.polarity
        label = 'positive' if score > 0 else 'negative' if score < 0 else 'neutral'
        return score, label
    
    @staticmethod
    def extract_keywords(text):
        food_found = [word for word in FOOD_KEYWORD if word in text.lower()]
        drink_found = [word for word in DRINK_KEYWORD if word in text.lower()]
        return food_found, drink_found
    
    def format_standerdization(self, platform, source, post_id, text, created_at, location_hint, url="", extra_counts={}):
        sentiment_scr, sentiment_lab = self.analyze_sentiment(text) if platform != "BoM Weather" else (0.0, 'neutral')
        food_terms, drink_terms = self.extract_keywords(text) 

        return {
            "platform": platform,
            "source": source,
            "post_id": str(post_id),
            "text": text,
            "created_at": created_at,
            "location_hint": location_hint,

            "food_terms": food_terms,
            "drink_terms": drink_terms,
            "all_terms": food_terms + drink_terms,

            "sentiment_score": float(sentiment_scr),
            "sentiment_label": sentiment_lab,

            "like_count": extra_counts.get('likes', 0),
            "reply_count": extra_counts.get('replies', 0),

            "url": url
        }
    
class DataHarvester:
    def __init__(self):
        self.standerdizer = DataStanderdizer()

        # ========== Mastodon ==========
        # Get token from env
        self.mastodon_token = read_secret("mastodon-secrets", "token")
        if not self.mastodon_token:
            print("[Warning] Mastodon's Token doesn't exist.")
        # Select local instance
        self.mastodon_instance = os.getenv("MASTODON_INSTANCE", "https://aus.social")

        # ========== BlueSky ==========
        self.bsky_handle = read_secret("bsky-secrets", "handle")
        self.bsky_password = read_secret("bsky-secrets", "password")
        if not self.bsky_handle or not self.bsky_password:
            print("[Warning] BlueSky's Handle doesn't exist.")
        # ========== GDELT ==========

        # ========== BoM Weather ==========
        self.bom_stations = {
            "Melbourne": "http://reg.bom.gov.au/fwo/IDV60901/IDV60901.95936.json",
            "Sydney": "http://reg.bom.gov.au/fwo/IDN60901/IDN60901.94768.json",
            "Brisbane": "http://reg.bom.gov.au/fwo/IDQ60901/IDQ60901.94576.json"
        }


    def fetch_mastodon(self):
        print(f"[Mastodon] Fetching Data...")
        headers = {"Authorization": f"Bearer {self.mastodon_token}"}
        # Implementation for fetching Mastodon data would go here
        params = {
            "local": True,
            "any[]": TARGET_TAGS,
            "limit": 40,
            "only_media": False
        }

        results = []
        try:
            response = requests.get(
                f"{self.mastodon_instance}/api/v1/timelines/tag/food",
                headers=headers,
                params=params,
                timeout=10
            )
            response.raise_for_status()
            posts = response.json()
            print(f"[DEBUG] Mastodon Raws: -> {json.dumps(posts[0])}")

            for post in posts:
                # 1. Clean the post into pure text
                soup = BeautifulSoup(post['content'], 'html.parser')
                clean_text = soup.get_text()

                # 2. Standardize the output
                standardized_entry = self.standerdizer.format_standerdization(
                    platform = 'Mastodon',
                    source = self.mastodon_instance,
                    post_id = post['id'],
                    text = clean_text,
                    created_at = post['created_at'],
                    location_hint = 'Australia',
                    url = post['url'],
                    extra_counts={
                        "likes": post.get('favourites_count', 0),
                        "replies": post.get('replies_count', 0)
                    }
                )
                results.append(standardized_entry)
        except requests.RequestException as e:
            err_msg = f"Error fetching Mastodon data: {e}"
            print(err_msg)

        return results
        
    def fetch_bluesky(self):
        # Get handle from BlueSky
        print(f"[BlueSky] Authenticating for {self.bsky_handle}...")
        bs_quires = ["Melbourne food", "Australia cost of living"]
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
            print(f"[Error] Bluesky Auth failed: {e}")
            return []
        
        # Start Fetching
        print(f"[BlueSky] Authorization successful, now start fetching...")
        headers = {"Authorization": f"Bearer {token}"}
        search_url = "https://bsky.social/xrpc/app.bsky.feed.searchPosts"

        results = []
        for q in bs_quires:
            try:
                params = {"q":q, "limit": 20}
                res = requests.get(search_url, headers=headers, params=params, timeout=10)
                res.raise_for_status()
                posts = res.json().get("posts", []) 

                for post in posts:
                    # 1. Clean the post into pure text
                    record = post.get("record", {})
                    clean_text = record.get('text', '')

                    standardized_entry = self.standerdizer.format_standerdization(
                    platform = 'BlueSky',
                    source = 'bsky.social',
                    post_id = post.get('cid', 'unknown'),
                    text = clean_text,
                    created_at = record.get('createdAt', datetime.now().isoformat()),
                    location_hint = 'Australia',
                    url = f"https://bsky.app/profile/{post['author']['handle']}/post/{post['uri'].split('/')[-1]}",
                    extra_counts={
                        "likes": post.get('favourites_count', 0),
                        "replies": post.get('replies_count', 0)
                        }
                    )
                    results.append(standardized_entry)
            except Exception as e:
                err_msg = f"Error searching BlueSky for \"{q}\": {e}"
                print(err_msg)
        
        return results


    def fetch_gdelt(self):
        print(f"[GDELT] Fetching Data...")
        url = "http://data.gdeltproject.org/gdeltv2/masterfilelist.txt"
        try:
            gkg_list = requests.get(url)
            gkg_list.raise_for_status()
            lines = gkg_list.text.strip().split('\n')
            latest_gkg_url = [l for l in lines if '.gkg.csv.zip' in l][-1].split()[-1]
            print(f"[GDELT] Find Latest gkg Package: {latest_gkg_url}")
        except Exception as e:
            print(f"[Error] Fail to fetch gsg package: {e}")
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
                        TARGET_THEMES = "FOOD|COST_OF_LIVING|RESTAURANT"
                        if '#AS#' in art[9] and any(theme in art[8] for theme in TARGET_THEMES):
                            standardized_entry = self.standerdizer.format_standerdization(
                                platform = 'GDELT',
                                source = 'gdelt_gkg',
                                post_id = str(art[4]),
                                text = str(art[8]),
                                created_at = str(art[1]),
                                location_hint = 'Australia',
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
            print(err_msg)
        
        return results

    def fetch_bom_weather(self):
        weather = []
        for city, url in self.bom_stations.items():
            try:
                headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
                response = requests.get(url, headers=headers, timeout=10)
                response.raise_for_status()

                raw_data = response.json()

                latest_obs = raw_data['observations']['data'][0]

                standerdized_weather = self.standerdizer.format_standerdization(
                    platform = 'BoM Weather',
                    source = city,
                    post_id = f"weather_{city}_{latest_obs['local_date_time_full']}",
                    text = f"Current weather in{city}: {latest_obs['air_temp']}°C, {latest_obs['weather']}",
                    created_at = latest_obs['aest_stats_td'] if 'aest_stats_td' in latest_obs else datetime.now().isoformat(),
                    location_hint = city,
                    extra_counts = {
                        "temp": latest_obs.get('air_temp'),
                        "humidity": latest_obs.get('rel_hum'),
                        "rain_trace": latest_obs.get('rain_trace')
                    }
                )
                weather.append(standerdized_weather)
                print(f"Successfully fetched weather data for {city}")
                
            except Exception as e:
                err_msg = f"Error fetching weather data for {city}: {e}"
                print(err_msg)

        return weather
    
def main():
    harvester = DataHarvester()
    report = []

    # ========== Mastodon ==========
    try:
        print("[Harvester] Start Fetching data from Mastodon...")
        mastodon_posts = harvester.fetch_mastodon()

        for post in mastodon_posts:
            response = requests.post(INGEST_FUNCTION_PATH, json=post, timeout=5)
            if response.status_code == 201:
                print(f"[Success]: Mastodon post {post['post_id']} has been ingested.")
            else:
                print(f"[Error]: Failed to ingest Mastodon post {post['post_id']}: {response.text}")

        report.append(f"[Mastodon]: Fetched {len(mastodon_posts)} posts")
    
    except Exception as e:
        mstd_err = f"[Error]: Mastodon harvesting: {e}"
        print(mstd_err)
        report.append(mstd_err)

    # ========== BlueSky ==========
    try:
        print("[Harvester] Start Fetching data from BlueSky...")
        bs_posts = harvester.fetch_bluesky()

        for post in bs_posts:
            requests.post(INGEST_FUNCTION_PATH, json=post, timeout=5)
        report.append(f"[BlueSky]: Fetched {len(bs_posts)} posts")
    except Exception as e:
        bs_err = f"[Error]: BlueSky harvesting: {e}"
        print(bs_err)
        report.append(bs_err)

    # ========== GDELT ==========
    try:
        print("[Harvester] Start Fetching data from GDELT...")
        gd_posts = harvester.fetch_gdelt()

        for post in gd_posts:
            requests.post(INGEST_FUNCTION_PATH, json=post, timeout=5)
        report.append(f"[GDELT]: Fetched {len(gd_posts)} posts")
    except Exception as e:
        gd_err = f"[Error]: GDELT harvesting: {e}"
        print(gd_err)
        report.append(gd_err)
    # ========== BoM Weather ==========
    try:
        print("[Harvester] Start Fetching data from BoM Weather...")
        weather_posts = harvester.fetch_bom_weather()

        for weather in weather_posts:
            response = requests.post(INGEST_FUNCTION_PATH, json=weather, timeout=5)
            if response.status_code == 201:
                print(f"[Success]: Weather data for {weather['source']} has been ingested.")
            else:
                print(f"[Error]: Failed to ingest weather data for {weather['source']}: {response.text}")

        report.append(f"[BoM Weather]: Fetched weather data for {len(weather_posts)} cities")
    
    except Exception as e:
        bom_err = f"[Error]: BoM Weather harvesting: {e}"
        print(bom_err)
        report.append(bom_err)

    print(f"Job Finished Summary: {', '.join(report)}")
    return "\n".join(report), 200

if __name__ == "__main__":
    main()