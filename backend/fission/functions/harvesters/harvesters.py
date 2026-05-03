"""
Team:COMP90024 Team 18
Student1:Xingyu Chen - 1690300
Student2:Name - ID
Student3:Name - ID
Student4:Name - ID
Student5:Name - ID
"""

import requests
import json
import os
from datetime import datetime
from textblob import TextBlob
from bs4 import BeautifulSoup

FISSION_ROUTER_URL = os.getenv("FISSION_ROUTER", "http://router.fission.svc.cluster.local")
INGEST_FUNCTION_PATH = "/ingest-data" # THIS SHOULD BE DEFINED AFTER RELATIVEP PATH IS LOCATED

FOOD_KEYWORD = ['meat', 'pie', 'vegemite', 'brunch', 'parma', 'seafood']
DRINK_KEYWORD = ['beer','wine', 'coffee', 'shiraz']

class DataStanderdizer:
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
        sentiment_scr, sentiment_lab = self.analyze_sentiment(text)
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
        self.mastodon_token = os.getenv("MASTODON_ACCESS_TOKEN")
        # Select local instance
        self.mastodon_instance = os.getenv("MASTODON_INSTANCE", "https://aus.social")

        # ========== BlueSky ==========

        # ========== GDELT ==========

        # ========== BoM Weather ==========
        self.bom_stations = {
            "Melbourne": "http://reg.bom.gov.au/fwo/IDV60901/IDV60901.95936.json",
            "Sydney": "http://reg.bom.gov.au/fwo/IDV60901/IDV60901.94768.json",
            "Brisbane": "http://reg.bom.gov.au/fwo/IDQ60901/IDQ60901.94576.json"
        }


    def fetch_mastodon(self):
        headers = {"Authorization": f"Bearer {self.mastodon_token}"}
        # Implementation for fetching Mastodon data would go here
        params = {
            "local": True,
            "limit": 20,
            "only_media": False
        }

        try:
            response = requests.get(
                f"{self.mastodon_instance}/api/v1/timelines/public",
                headers=headers,
                params=params,
                timeout=10
            )
            response.raise_for_status()
            posts = response.json()

            results = []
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
            return results
        except requests.RequestException as e:
            print(f"Error fetching Mastodon data: {e}")
            return []
        
    def fetch_bluesky(self):
        # Implementation for fetching BlueSky data would go here
        pass

    def fetch_gdelt(self):
        # Implementation for fetching GDELT data would go here
        pass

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
                    food_terms = [],
                    drink_terms = [],
                    all_terms = [],
                    sentiment_score = 0.0,
                    sentiment_label = 'neutral',
                    extra_data = {
                        "temp": latest_obs.get('air_temp'),
                        "humidity": latest_obs.get('rel_hum'),
                        "rain_trace": latest_obs.get('rain_trace')
                    }
                )
                weather.append(standerdized_weather)
                print(f"Successfully fetched weather data for {city}")
                
            except requests.RequestException as e:
                print(f"Error fetching weather data for {city}: {e}")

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
        print(f"[Error]: Mastodon harvesting: {e}")

    # ========== BlueSky ==========

    # ========== GDELT ==========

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
        print(f"[Error]: BoM Weather harvesting: {e}")

    return "\n".join(report)

if __name__ == "__main__":
    main()